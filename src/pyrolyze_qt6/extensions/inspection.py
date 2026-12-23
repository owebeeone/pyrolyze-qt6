#@pyrolyze
"""Declarative inspection surfaces for rendered images and checkable hierarchies.

The application owns immutable inputs, named actions and the renderer factory.
The provider owns paint events, hit testing, layout, native capture and cleanup.
"""
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from pyrolyze.api import pyrolyze
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Q
from PySide6.QtCore import Qt, QSignalBlocker, QSize, QPointF, QRectF
from PySide6.QtGui import QImage, QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QRegion
from PySide6.QtWidgets import (
    QAbstractItemView, QGridLayout, QComboBox, QFileDialog, QHBoxLayout, QHeaderView, QMenu, QMessageBox,
    QPushButton, QStyle, QStyledItemDelegate, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)


@dataclass(frozen=True)
class Action:
    label: str
    invoke: Callable | None  # None requests the native image save dialog.
    enabled: bool = True
    tooltip: str = ""


@dataclass(frozen=True)
class ImageView:
    """Renderer exposes render(state, width, height), pick(x, y) and close()."""
    name: str
    state: object
    renderer: Callable
    command: Callable
    actions: tuple[Action, ...]
    position: tuple[int, int, bool]
    on_position: Callable
    theme: object
    background: str
    title: str
    message: str
    filename: str
    toast: str = ""


@dataclass(frozen=True)
class Row:
    key: object
    parent: object | None
    label: str
    value: object
    checked: bool | None
    selected: bool
    swatch: str = ""
    tooltip: str = ""


@dataclass(frozen=True)
class Outline:
    name: str
    headings: tuple[str, str]
    modes: tuple[str, ...]
    mode: int
    on_mode: Callable
    extra: Action
    rows: tuple[Row, ...]
    on_select: Callable
    on_check: Callable
    item_actions: tuple[Action, ...]
    actions: tuple[Action, ...]


class SurfaceBinding:
    """One retained native peer per tab, including during tear-out and docking."""
    widget = None

    def attach(self, host):
        self.widget = (Viewport if isinstance(self.spec, ImageView) else CheckTree)(host, self.spec)
        layout = QVBoxLayout(host)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.widget)
        self.widget.present(self.spec)

    def detach(self, host):
        if self.widget is not None and self.widget.parentWidget() is host:
            self.widget.release()
            self.widget = None

    def update(self, spec):
        self.spec = spec
        if self.widget is not None:
            self.widget.present(spec)


@pyrolyze
def inspection(binding, spec):
    binding.update(spec)
    Q.CQWidget(on_mount=binding.attach, on_unmount=binding.detach)


def button(name, label, action):
    widget = QPushButton(label)
    widget.setObjectName(name + "." + label.lower().replace(" ", "-"))
    widget.clicked.connect(lambda checked=False: action())
    return widget


class Canvas(QWidget):
    def __init__(self, parent, spec):
        super().__init__(parent)
        self.setObjectName(spec.name + ".canvas")
        self.setMinimumSize(220, 180)
        self.command = spec.command
        self.renderer = None
        self.image = self.state = self.press = None
        self.setFocusPolicy(Qt.StrongFocus)
        self.setCursor(Qt.OpenHandCursor)

    def present(self, spec):
        self.spec = spec
        self.command = spec.command
        self.theme = spec.theme
        self.show_title = bool(spec.title)
        self.update()
        state, background = spec.state, spec.background
        if background != getattr(self, "background", None):
            self.background = background
            # Choose the higher contrast of black and white in linear sRGB.
            channels = QColor(background).getRgbF()[:3]
            linear = [v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4 for v in channels]
            luminance = sum(w*v for w, v in zip((0.2126, 0.7152, 0.0722), linear))
            self.ink = QColor("#000000" if luminance > 0.179 else "#ffffff")
            self.update()
        if state != self.state:
            self.image = None
            self.state = state

    def release(self):
        if self.renderer:
            self.renderer.close()
            self.renderer = None

    def draw(self, painter):
        painter.fillRect(self.rect(), QColor(self.background))
        if not self.renderer:
            self.renderer = self.spec.renderer()
        if self.image is None or self.image.size() != self.size():
            pixels, size = self.renderer.render(self.state, self.width(), self.height())
            image = QImage(pixels, *size, QImage.Format_RGBA8888).mirrored()
            if image.size() != self.size():
                image = image.scaled(self.size(), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            self.image = image
        painter.drawImage(0, 0, self.image)

    def paintEvent(self, event):
        with QPainter(self) as painter:
            try:
                self.draw(painter)
            except Exception as exc:
                painter.setPen(self.ink)
                painter.drawText(self.rect(), Qt.AlignCenter | Qt.TextWordWrap,
                                 f"Unable to render this view with OpenGL 3.3: {exc}")
                return
            painter.setPen(self.ink)
            if self.show_title:
                self.draw_title(painter, self.spec.title)
            if self.spec.message:
                painter.drawText(self.rect(), Qt.AlignCenter, self.spec.message)

            if self.spec.toast:
                self.draw_toast(painter, self.spec.toast)

    def draw_toast(self, painter, text):
        # Paint in logical pixels, outside the captured image and hit testing.
        flags = Qt.AlignCenter | Qt.TextWordWrap
        available = self.rect().adjusted(20, 0, -20, 0)
        if available.width() < 1:
            return
        box = painter.fontMetrics().boundingRect(available, flags, text)
        box.moveCenter(self.rect().center())
        box.moveBottom(self.height() - 24)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QColor(self.theme.accent))
        painter.setBrush(QColor(self.theme.panel))
        painter.drawRoundedRect(QRectF(box.adjusted(-12, -7, 12, 7)), 9, 9)
        painter.setPen(QColor(self.theme.text))
        painter.drawText(available.adjusted(0, box.top(), 0, box.bottom() - available.bottom()), flags, text)
        painter.restore()

    def draw_title(self, painter, text):
        metrics = painter.fontMetrics()
        label = metrics.elidedText(text, Qt.ElideMiddle, max(0, self.width() - 40))
        width = metrics.horizontalAdvance(label) + 20
        height = metrics.height() + 9
        # The top edge disappears under the tab strip. Only round the bottom corners.
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(self.theme.panel))
        painter.setPen(QColor(self.theme.border))
        painter.drawRoundedRect(QRectF(10.5, -8, width, height + 8), 7, 7)
        painter.setPen(QColor(self.theme.text))
        painter.drawText(QRectF(10, 0, width, height), Qt.AlignCenter, label)
        painter.restore()

    def save_png(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save current view",
                                              self.spec.filename, "PNG (*.png)")
        if path and self.renderer:
            image = QPixmap(self.size())
            with QPainter(image) as painter:
                self.draw(painter)
            if not image.save(path, "PNG"):
                QMessageBox.warning(self, "PNG", f"Could not save {path}")

    def mousePressEvent(self, event):
        if event.button() in (Qt.LeftButton, Qt.MiddleButton, Qt.RightButton):
            self.setFocus()
            self.command("begin-drag")
            # A button transition starts a new delta, never a new pick.
            self.press = (event.position(), event.buttons(), self.press is not None)
            self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, event):
        if self.press is None:
            return
        point, buttons, dragging = self.press
        delta = event.position() - point
        if not dragging and buttons == Qt.LeftButton and delta.manhattanLength() <= 3:
            return
        self.press = (event.position(), buttons, True)
        if buttons & Qt.MiddleButton or (buttons & Qt.LeftButton and buttons & Qt.RightButton):
            if delta.y():
                # One wheel step per 24 logical pixels, independent of event frequency.
                self.command("zoom", delta.y() / 24)
        elif not delta.isNull():
            self.command("move", (delta.x(), delta.y(), min(self.width(), self.height()),
                                  buttons == Qt.RightButton))

    def mouseReleaseEvent(self, event):
        if self.press is None:
            return
        point, buttons, dragging = self.press
        if event.buttons():
            self.press = (event.position(), event.buttons(), True)
            return
        self.press = None
        self.command("end-drag")
        self.setCursor(Qt.OpenHandCursor)
        if (buttons == Qt.LeftButton and event.button() == Qt.LeftButton and not dragging
                and (event.position() - point).manhattanLength() <= 3 and self.renderer):
            self.command("select", self.renderer.pick(int(point.x()), int(point.y())))

    def wheelEvent(self, event):
        if self.press:
            self.press = (event.position(), self.press[1], True)
        self.command("wheel", event.angleDelta().y()/120)
        event.accept()


class Palette(QWidget):
    """Only the drag offset is native pointer capture. The tab owns placement."""
    offset = None

    def __init__(self, parent, name, update):
        super().__init__(parent)
        self.change = update
        self.setAttribute(Qt.WA_NoMousePropagation)
        self.setCursor(Qt.SizeAllCursor)
        self.setToolTip("Drag to move tools")
        layout = QVBoxLayout(self)
        self.toggle = button(name, "Tools", self.expand)
        layout.addWidget(self.toggle)
        self.toggle.setCursor(Qt.PointingHandCursor)
        layout.setContentsMargins(19, 5, 5, 5)
        self.body = QWidget()
        self.body.setCursor(Qt.ArrowCursor)
        layout.addWidget(self.body)
        self.grid = QGridLayout(self.body)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSizeConstraint(QGridLayout.SetNoConstraint)

    def resizeEvent(self, event):
        # Leave the area below the projecting grip available for picking and orbit.
        body = QRectF(self.rect()).adjusted(15, 1, -1, -1)
        self.outline = QPainterPath()
        self.outline.addRoundedRect(body, 8, 8)
        self.grip = QRectF(1, 7, 22, 24)
        tab = QPainterPath()
        tab.addRoundedRect(self.grip, 6, 6)
        self.outline = self.outline.united(tab)
        mask = QPainterPath()
        mask.addRoundedRect(body.adjusted(-2, -2, 2, 2), 10, 10)
        mask.addRoundedRect(self.grip.adjusted(-2, -2, 2, 2), 8, 8)
        mask.setFillRule(Qt.WindingFill)
        self.setMask(QRegion(mask.toFillPolygon().toPolygon(), Qt.WindingFill))

    def paintEvent(self, event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.fillPath(self.outline, QColor(self.theme.panel))
            # A fine keyline follows the canvas contrast even with a custom background.
            edge = QColor(self.parentWidget().canvas.ink)
            edge.setAlphaF(0.55)
            painter.strokePath(self.outline, QPen(edge, 1.5))
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(self.theme.muted))
            for x in (6, 11):
                for dy in (-5, 0, 5):
                    painter.drawEllipse(QPointF(x, self.grip.center().y() + dy), 1.25, 1.25)

    def expand(self):
        self.change((self.x(), self.y(), not self.position[2]))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.offset = event.position().toPoint()

    def mouseMoveEvent(self, event):
        if self.offset is not None:
            point = self.parentWidget().mapFromGlobal(event.globalPosition().toPoint()) - self.offset
            self.change((point.x(), point.y(), self.position[2]))

    def mouseReleaseEvent(self, event):
        self.offset = None

    def place(self, position):
        self.position = position
        x, y, expanded = position
        self.body.setVisible(expanded)
        self.toggle.setText("Tools  -" if expanded else "Tools  +")
        self.layout().activate()
        self.adjustSize()
        self.move(max(0, min(x, self.parentWidget().width()-self.width())),
                  max(0, min(y, self.parentWidget().height()-self.height())))


class Viewport(QWidget):
    def __init__(self, parent, spec):
        super().__init__(parent)
        self.canvas = Canvas(self, spec)
        self.palette_widget = Palette(self, spec.name, spec.on_position)
        self.buttons = {}

    def resizeEvent(self, event):
        self.canvas.setGeometry(self.rect())
        self.palette_widget.place(self.palette_widget.position)

    def invoke(self, index):
        (self.spec.actions[index].invoke or self.canvas.save_png)()

    def present(self, spec):
        self.spec = spec
        self.canvas.present(spec)
        tools = self.palette_widget
        tools.theme = spec.theme
        tools.change = spec.on_position
        if tuple(self.buttons) != tuple(action.label for action in spec.actions):
            for control in self.buttons.values():
                tools.grid.removeWidget(control)
                control.deleteLater()
            self.buttons.clear()
            for index, action in enumerate(spec.actions):
                control = button(spec.name, action.label, partial(self.invoke, index))
                span = 2 if index == len(spec.actions) - 1 and index % 2 == 0 else 1
                tools.grid.addWidget(control, index//2, index%2, 1, span)
                self.buttons[action.label] = control
        for action in spec.actions:
            self.buttons[action.label].setToolTip(action.tooltip)
            self.buttons[action.label].setEnabled(action.enabled)
        tools.place(spec.position)
        tools.update()

    def release(self):
        self.canvas.release()


class RowLabel(QStyledItemDelegate):
    """Keep full row data for tooltips and accessibility while the header is hidden."""

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        tree = self.parent()
        if tree.compact:
            option.text = option.text.replace("  ·  ", " ")
            if index.model().hasChildren(index):
                arrow = QStyle.SP_ArrowDown if tree.isExpanded(index) else QStyle.SP_ArrowRight
                icon = tree.style().standardIcon(arrow)
                if not option.icon.isNull():
                    # Material groups retain their swatch beside the disclosure arrow.
                    pixmap = QPixmap(22, 10)
                    pixmap.fill(Qt.transparent)
                    with QPainter(pixmap) as painter:
                        icon.paint(painter, 0, 0, 10, 10)
                        option.icon.paint(painter, 12, 0, 10, 10)
                    icon = QIcon(pixmap)
                    option.decorationSize = pixmap.size()
                option.icon = icon
                option.features |= option.ViewItemFeature.HasDecoration


class OutlineTree(QTreeWidget):
    """Keep the same rows and check states as the pane changes width."""
    compact = False

    def mousePressEvent(self, event):
        point = event.position().toPoint()
        if (self.compact and event.button() == Qt.LeftButton
                and 0 <= point.x() - self.columnViewportPosition(0) < 14):
            row = self.itemAt(point)
            if row and row.childCount():
                row.setExpanded(not row.isExpanded())
                return
        super().mousePressEvent(event)

    def set_compact(self, compact):
        if compact == self.compact:
            return
        self.compact = compact
        header = self.header()
        self.setHeaderHidden(compact)
        self.setTreePosition(0)
        header.moveSection(header.visualIndex(1), 0 if compact else 1)
        if compact:
            header.setMinimumSectionSize(0)
            header.setSectionResizeMode(1, QHeaderView.Fixed)
            self.setColumnWidth(1, self.style().pixelMetric(QStyle.PM_IndicatorWidth) + 6)
            self.setIndentation(0)
        else:
            header.setMinimumSectionSize(-1)
            header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
            self.resetIndentation()
        self.setIconSize(QSize(10, 10) if compact else QSize())
        self.setTextElideMode(Qt.ElideMiddle if compact else Qt.ElideRight)


class CheckTree(QWidget):
    def __init__(self, parent, spec):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        self.normal_margins = layout.contentsMargins()
        self.mode = QComboBox()
        self.mode.setObjectName(spec.name + ".group")
        self.mode.addItems(spec.modes)
        self.mode.activated.connect(lambda index: self.spec.on_mode(index))
        modes = QHBoxLayout()
        layout.addLayout(modes)
        modes.addWidget(self.mode, 1)
        extra = button(spec.name, spec.extra.label, lambda: self.spec.extra.invoke())
        modes.addWidget(extra)
        extra.setObjectName(spec.name + ".extra")
        extra.setFixedWidth(26)
        extra.setToolTip(spec.extra.tooltip)
        self.tree = OutlineTree()
        self.tree.setObjectName(spec.name + ".tree")
        self.tree.setItemDelegateForColumn(0, RowLabel(self.tree))
        self.tree.setHeaderLabels(spec.headings)
        self.tree.setStyleSheet("QTreeWidget::item {padding: 4px 0;}")
        header = self.tree.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.tree.setSelectionMode(QAbstractItemView.NoSelection)
        self.tree.setAlternatingRowColors(True)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)

        def choose(row, col):
            if col == 0:
                self.spec.on_select(row.data(0, Qt.UserRole))

        def toggle(row, col):
            if col == 1:
                self.spec.on_check(row.data(0, Qt.UserRole), row.checkState(1) == Qt.Checked)

        def context_menu(point):
            row = self.tree.itemAt(point)
            menu = QMenu(self.tree)
            menu.setAttribute(Qt.WA_DeleteOnClose)
            if row is not None:
                targets = row.data(0, Qt.UserRole)
                for action in self.spec.item_actions:
                    menu.addAction(action.label, partial(action.invoke, targets)).setEnabled(action.enabled)
            for action in self.spec.actions:
                menu.addAction(action.label, action.invoke).setEnabled(action.enabled)
            menu.popup(self.tree.viewport().mapToGlobal(point))

        self.tree.itemClicked.connect(choose)
        self.tree.itemActivated.connect(choose)
        self.tree.itemChanged.connect(toggle)
        self.tree.customContextMenuRequested.connect(context_menu)
        layout.addWidget(self.tree)
        self.rows = {}
        self.grouping = None
        self.displayed = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        compact = event.size().width() < max(240, 13 * self.fontMetrics().height())
        if self.tree.compact == compact:
            return
        if compact:
            self.layout().setContentsMargins(2, 4, 2, 2)
        else:
            self.layout().setContentsMargins(self.normal_margins)
        self.tree.set_compact(compact)

    def present(self, spec):
        self.spec = spec
        structure = tuple((r.key, r.parent, r.label, r.swatch, r.tooltip) for r in spec.rows)
        with QSignalBlocker(self.tree):
            if self.grouping != spec.mode or self.displayed != structure:
                self.tree.clear()
                self.rows.clear()
                self.grouping = spec.mode
                self.displayed = structure
                self.mode.setCurrentIndex(spec.mode)
                for item in spec.rows:
                    parent = self.rows.get(item.parent, self.tree.invisibleRootItem())
                    row = self.rows[item.key] = QTreeWidgetItem(parent, [item.label])
                    row.setToolTip(0, item.tooltip or item.label)
                    row.setToolTip(1, spec.headings[1] + " · " + item.label)
                    if item.swatch:
                        swatch = QPixmap(12, 12)
                        swatch.fill(QColor(item.swatch))
                        row.setIcon(0, QIcon(swatch))
                self.tree.expandAll()
            for item in spec.rows:
                row = self.rows[item.key]
                row.setData(0, Qt.UserRole, item.value)
                row.setCheckState(1, Qt.PartiallyChecked if item.checked is None else
                                  Qt.Checked if item.checked else Qt.Unchecked)
                row.setSelected(item.selected)
                if item.selected and not row.childCount():
                    self.tree.scrollToItem(row)

    def release(self):
        pass
