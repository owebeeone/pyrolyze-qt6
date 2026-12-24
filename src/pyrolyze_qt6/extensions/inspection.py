#@pyrolyze
"""Declarative inspection surfaces for rendered images and checkable hierarchies.

The application owns immutable inputs, named actions and the renderer factory.
The provider owns paint events, hit testing, layout, native capture and cleanup.
"""
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from pyrolyze.api import pyrolyze
from pyrolyze_qt6.extensions._control_colors import CheckColumn, DesktopComboBox
from pyrolyze_qt6.extensions._inspection_cursor import drag_cursor, drag_mode
from pyrolyze_qt6.extensions.controls import ControlSpacing, DesktopButton, DesktopGroup, panel_colors
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Q
from PySide6.QtCore import Qt, QSignalBlocker, QSize, QPointF, QRectF
from PySide6.QtGui import QImage, QColor, QIcon, QPainter, QPainterPath, QPen, QPalette, QPixmap, QRegion
from PySide6.QtWidgets import (
    QAbstractItemView, QGridLayout, QFileDialog, QHBoxLayout, QHeaderView, QMenu, QMessageBox,
    QStyle, QStyleOptionButton, QStyledItemDelegate, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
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
    # Opt into (steps, u, v) for wheel and zoom. Coordinates are centered,
    # right/up positive, in units of the shorter canvas dimension.
    cursor_zoom: bool = False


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
    widget = DesktopButton(label, action)
    widget.setObjectName(name + "." + label.lower().replace(" ", "-"))
    return widget


class Canvas(QWidget):
    def __init__(self, parent, spec):
        super().__init__(parent)
        self.setObjectName(spec.name + ".canvas")
        self.setMinimumSize(220, 180)
        self.spec = spec
        self.command = spec.command
        self._drag_anchor = None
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

    def _anchor(self, point):
        width, height = self.width(), self.height()
        span = min(width, height)
        return (point.x() - width / 2) / span, (height / 2 - point.y()) / span

    def _zoom(self, command, steps, anchor):
        self.command(command, (steps, *anchor) if getattr(self.spec, "cursor_zoom", False) else steps)

    def _transition(self, event):
        mode = drag_mode(event.buttons())
        if mode != "zoom":
            self._drag_anchor = None
        elif self._drag_anchor is None:
            self._drag_anchor = self._anchor(event.position())
        # A button transition starts a new delta, never a new pick.
        self.press = (event.position(), event.buttons(), self.press is not None)
        self.setCursor(drag_cursor(mode, self.devicePixelRatioF()))

    def mousePressEvent(self, event):
        if event.button() in (Qt.LeftButton, Qt.MiddleButton, Qt.RightButton):
            self.setFocus()
            self.command("begin-drag")
            self._transition(event)

    def mouseMoveEvent(self, event):
        if self.press is None:
            return
        point, buttons, dragging = self.press
        delta = event.position() - point
        if not dragging and buttons == Qt.LeftButton and delta.manhattanLength() <= 3:
            return
        self.press = (event.position(), buttons, True)
        mode = drag_mode(buttons)
        if mode == "zoom":
            if delta.y():
                # One wheel step per 24 logical pixels, independent of event frequency.
                self._zoom("zoom", delta.y() / 24, self._drag_anchor)
        elif not delta.isNull():
            self.command("move", (delta.x(), delta.y(), min(self.width(), self.height()),
                                  mode == "pan"))

    def mouseReleaseEvent(self, event):
        if self.press is None:
            return
        point, buttons, dragging = self.press
        if event.buttons():
            self._transition(event)
            return
        self.press = self._drag_anchor = None
        self.command("end-drag")
        self.setCursor(Qt.OpenHandCursor)
        if (buttons == Qt.LeftButton and event.button() == Qt.LeftButton and not dragging
                and (event.position() - point).manhattanLength() <= 3 and self.renderer):
            self.command("select", self.renderer.pick(int(point.x()), int(point.y())))

    def wheelEvent(self, event):
        if self.press:
            self.press = (event.position(), self.press[1], True)
        self._zoom("wheel", event.angleDelta().y() / 120, self._anchor(event.position()))
        event.accept()


class Palette(DesktopGroup):
    """Only the drag offset is native pointer capture. The tab owns placement."""
    offset = None

    def __init__(self, parent, name, update):
        super().__init__(parent)
        self.change = update
        self.setAttribute(Qt.WA_NoMousePropagation)
        self.setCursor(Qt.SizeAllCursor)
        self.setToolTip("Drag to move tools")
        layout = QVBoxLayout(self)
        self.space = space = ControlSpacing()
        layout.setSpacing(space.header + space.button_clearance)
        self.toggle = button(name, "Tools", self.expand)
        layout.addWidget(self.toggle)
        self.body = QWidget()
        self.body.setCursor(Qt.ArrowCursor)
        layout.addWidget(self.body)
        self.grid = QGridLayout(self.body)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(space.button_gap)
        self.grid.setSizeConstraint(QGridLayout.SetNoConstraint)

    def apply_appearance(self, appearance):
        super().apply_appearance(appearance)
        self.space = ControlSpacing(appearance.zoom)
        self.layout().setSpacing(self.space.header + self.space.button_clearance)
        self.grid.setHorizontalSpacing(self.space.button_gap)
        # A styled ancestor can stop font inheritance at the grid's QWidget.
        # Explicitly resize both the header and every already-mounted action.
        for control in self.findChildren(DesktopButton):
            self.style_command(control, appearance)
        self.grid.invalidate()
        self.layout().invalidate()
        if hasattr(self, "position"):
            self.place(self.position)

    def style_command(self, control, appearance):
        control.theme = appearance.palette
        control.setFont(self.font())
        control.update()

    def resizeEvent(self, event):
        # Leave the area below the projecting grip available for picking and orbit.
        body = QRectF(self.rect()).adjusted(15.5, 1.5, -2.5, -3.5)
        self.outline = QPainterPath()
        self.outline.addRoundedRect(body, 8, 8)
        # Keep the projecting grip and its shadow inside the collapsed widget.
        self.grip = QRectF(1.5, 5.5, 22, min(24, body.height() - 8))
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
            # Tint the window surface toward the rail without tinting native buttons.
            panel = QColor(self.theme.panel)
            window = QColor(getattr(self.theme, "window", self.theme.panel))
            fill = QColor(*(round((3 * a + b) / 4) for a, b in
                            zip(window.getRgb()[:3], panel.getRgb()[:3])))
            painter.fillPath(self.outline.translated(0, 1.5), QColor(0, 0, 0, 36))
            painter.fillPath(self.outline, fill)
            painter.strokePath(self.outline, QPen(QColor(self.theme.muted), 1))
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

    def _frame_margins(self, expanded):
        # A nested grid keeps the last button's transparent bottom inset.
        # A direct layout child (the collapsed header) already excludes it.
        option = QStyleOptionButton()
        self.toggle.initStyleOption(option)
        option.rect.setSize(self.toggle.sizeHint())
        bezel = self.toggle.style().subElementRect(QStyle.SE_PushButtonLayoutItem, option, self.toggle)
        self.grid.setVerticalSpacing(self.space.grid_row(bezel.top()))
        bottom = max(0, option.rect.bottom() - bezel.bottom()) if bezel.isValid() else 0
        # Asymmetric native insets include room for the button's drop shadow.
        shadow = max(0, (bottom - bezel.top()) // 2)
        pad = self.space.margin + 1
        lower = pad + 2 + shadow - (bottom if expanded else 0)
        self.layout().setContentsMargins(14 + pad, pad, pad + 1, max(0, lower))

    def place(self, position):
        self.position = position
        x, y, expanded = position
        self.body.setVisible(expanded)
        self.toggle.setText("Tools  -" if expanded else "Tools  +")
        self._frame_margins(expanded)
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
                appearance = getattr(tools.window(), "_desktop_appearance", None)
                if appearance is not None:
                    tools.style_command(control, appearance)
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
                # Tint native arrows for the actual row background, including
                # selection. Draw the material swatch after tinting.
                size = QSize(10 if option.icon.isNull() else 22, 10)
                scale = tree.devicePixelRatioF()
                pixmap = QPixmap(size * scale)
                pixmap.setDevicePixelRatio(scale)
                pixmap.fill(Qt.transparent)
                with QPainter(pixmap) as painter:
                    tree.style().standardIcon(arrow).paint(painter, 0, 0, 10, 10)
                    role = QPalette.HighlightedText if option.state & QStyle.State_Selected else QPalette.Text
                    painter.setCompositionMode(QPainter.CompositionMode_SourceIn)
                    painter.fillRect(0, 0, 10, 10, option.palette.color(role))
                    painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
                    if not option.icon.isNull():
                        option.icon.paint(painter, 12, 0, 10, 10)
                option.icon = QIcon(pixmap)
                option.decorationSize = size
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


class CheckTree(DesktopGroup):
    def __init__(self, parent, spec):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        space = ControlSpacing()
        layout.setContentsMargins(*([space.margin] * 4))
        layout.setSpacing(space.header)
        self.normal_margins = layout.contentsMargins()
        self.mode = DesktopComboBox()
        self.mode.setObjectName(spec.name + ".group")
        self.mode.addItems(spec.modes)
        self.mode.activated.connect(lambda index: self.spec.on_mode(index))
        modes = QHBoxLayout()
        modes.setSpacing(space.button_gap)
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
        self.checks = CheckColumn(self.tree)
        self.tree.setItemDelegateForColumn(1, self.checks)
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

    def showEvent(self, event):
        super().showEvent(event)
        # The mount obtains its layout parent after attachment.
        host = self.parentWidget()
        if host is not None:
            self.watch_commands(host.parentWidget())

    def apply_appearance(self, appearance):
        super().apply_appearance(appearance)
        t = appearance.palette
        self.mode.theme = self.checks.theme = t
        base, alternate = panel_colors(appearance)
        palette = self.palette()
        for role, color in (
            (QPalette.Window, base), (QPalette.WindowText, t.text),
            (QPalette.Base, base), (QPalette.AlternateBase, alternate),
            (QPalette.Text, t.text), (QPalette.ButtonText, t.text),
            (QPalette.Highlight, t.accent), (QPalette.HighlightedText, t.on_accent),
        ):
            palette.setColor(role, QColor(color))
        for role in (QPalette.Text, QPalette.WindowText, QPalette.ButtonText):
            palette.setColor(QPalette.Disabled, role, QColor(t.muted))
        self.setPalette(palette)
        self.setAutoFillBackground(True)
        self.tree.setFont(self.font())
        self.mode.setFont(self.font())
        self.tree.header().setFont(self.font())
        self.tree.setPalette(palette)
        self.tree.setStyleSheet(
            f"QTreeWidget {{border:1px solid {t.border};color:{t.text};"
            f"background:{base};alternate-background-color:{alternate};"
            f"selection-background-color:{t.accent};selection-color:{t.on_accent};}}"
            f"QTreeWidget:disabled, QHeaderView::section:disabled {{color:{t.muted};}}"
            f"QTreeWidget::item {{padding:{ControlSpacing(appearance.zoom).gap}px 0;}}"
            f"QHeaderView::section {{background:{alternate};color:{t.text};"
            f"border:0;border-bottom:1px solid {t.border};padding:3px;}}"
        )
        self.tree.header().setPalette(palette)
        self._compact(self.width())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._compact(event.size().width())

    def _compact(self, width):
        compact = width < max(240, 13 * self.fontMetrics().height())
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
