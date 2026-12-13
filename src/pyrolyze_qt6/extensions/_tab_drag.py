"""In-window tab dragging against the realized Qt panes."""

from dataclasses import dataclass

from PySide6.QtCore import QEasingCurve, QEvent, QObject, QPoint, QRect, QTimer, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QKeyEvent, QMouseEvent, QPaintEvent, QPainter, QPalette, QPen, QRegion
from PySide6.QtWidgets import QApplication, QLayout, QStyle, QTabBar, QTabWidget, QWidget

from pyrolyze.magic_tabs import Arrangement, Rejected, TabId, Workbench
from pyrolyze.magic_tabs.splitters import Splitters
from pyrolyze.magic_tabs.drag import DockDrag, DragFeedback, DropCue, PaneHit, TabHit


TAB_ID_PROPERTY = "pyrolyzeMagicTabId"


def tab_id_at(pane: QTabWidget, index: int) -> TabId | None:
    if 0 <= index < pane.count():
        tab_id = pane.widget(index).property(TAB_ID_PROPERTY)
        if isinstance(tab_id, int):
            return TabId(tab_id)
    return None


@dataclass(frozen=True, slots=True)
class _Press:
    drag: DockDrag
    pane: QTabWidget
    position: QPoint


class _Guides(QWidget):
    """Draw over the content without becoming the widget under the mouse."""

    def __init__(self, root: QWidget) -> None:
        super().__init__(root)
        self.setObjectName("magic-tabs-drag-guides")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.feedback: DragFeedback | None = None
        self.hide()

    def present(self, feedback: DragFeedback | None) -> None:
        self.feedback = feedback
        if feedback is None:
            self.hide()
            return
        self.setGeometry(self.parentWidget().rect())
        self.raise_()
        self.show()
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        feedback = self.feedback
        if feedback is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        font = self.font()
        font.setPixelSize(12)
        font.setBold(True)
        painter.setFont(font)
        for label in (*feedback.zones, feedback.badge):
            badge = label is feedback.badge
            active = label is feedback.active
            rect = QRect(*label.bounds).adjusted(1, 1, -1, -1)
            painter.setBrush(QColor("#142943" if badge else "#075fc6" if active else "#eef6ff"))
            painter.setPen(QPen(QColor("#ffffff" if badge or active else "#2471c9"), 2 if active else 1))
            painter.drawRoundedRect(rect, 6, 6)
            painter.setPen(QColor("#ffffff" if badge or active else "#123d73"))
            text = painter.fontMetrics().elidedText(label.text, Qt.TextElideMode.ElideRight, rect.width() - 6)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
        painter.end()


class _Marker(QWidget):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("magic-tabs-drop-marker")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.drop: DropCue | None = None
        self.painted = False
        self._alpha = 0.22
        self._fade = QVariantAnimation(self)
        self._fade.setDuration(120)
        self._fade.setStartValue(0.0)
        self._fade.setEndValue(self._alpha)
        self._fade.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._fade.valueChanged.connect(self._set_alpha)
        self.hide()

    def _set_alpha(self, value: float) -> None:
        self._alpha = value
        self.update()

    def present(self, drop: DropCue | None) -> None:
        if drop == self.drop:
            return
        self._fade.stop()
        self.drop = drop
        self.painted = False
        if drop is None:
            self.hide()
        else:
            self.setGeometry(*drop.marker)
            self._alpha = 0.22
            if drop.edge is not None and self.style().styleHint(QStyle.StyleHint.SH_Widget_Animation_Duration):
                self._alpha = 0.0
                self._fade.start()
            self.raise_()
            self.show()
            self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        if self.drop is None:
            return
        painter = QPainter(self)
        accent = self.palette().color(QPalette.ColorRole.Highlight)
        drop = self.drop
        if drop.existing is not None and drop.incoming is not None and drop.divider is not None:
            offset = -self.geometry().topLeft()
            existing = QRect(*drop.existing).translated(offset)
            incoming = QRect(*drop.incoming).translated(offset)
            fill = QColor(accent)
            fill.setAlphaF(self._alpha)
            painter.fillRect(incoming, fill)
            painter.setPen(QPen(accent, 1))
            painter.drawRect(existing.adjusted(0, 0, -1, -1))
            painter.fillRect(QRect(*drop.divider).translated(offset), accent)
            painter.setPen(QPen(accent, 2))
            painter.drawRect(incoming.adjusted(1, 1, -1, -1))
        elif drop.incoming is not None:
            painter.setPen(QPen(accent, 2))
            painter.drawRect(self.rect().adjusted(1, 1, -1, -1))
        else:
            painter.fillRect(self.rect(), accent)
        painter.end()
        # A newly queued proposal is ineligible until its cue reaches paint.
        if QRegion(self.rect()).subtracted(event.region()).isEmpty():
            self.painted = True


class _Handle(QWidget):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("magic-tabs-splitter")
        self.setAccessibleName("Resize panes")
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        rect = self.rect()
        painter.fillRect(rect, self.palette().color(QPalette.ColorRole.Midlight))
        color = QPalette.ColorRole.Highlight if self.underMouse() else QPalette.ColorRole.Mid
        grip = QRect(0, 0, 4, 32) if rect.height() > rect.width() else QRect(0, 0, 32, 4)
        grip.moveCenter(rect.center())
        painter.fillRect(grip, self.palette().color(color))
        painter.end()


class TabDrag(QObject):
    """Own the native gesture and its preview for one mounted workbench."""

    def __init__(self, workbench: Workbench) -> None:
        super().__init__()
        self.workbench = workbench
        self._splitters = Splitters(workbench)
        self._handles: list[_Handle] = []
        self._panes: dict[str, QTabWidget] = {}
        self._root: QWidget | None = None
        self._marker: _Marker | None = None
        self._guides: _Guides | None = None
        self._hovered: PaneHit | None = None
        self._press: _Press | None = None
        self._dragging = False

    def mount(self, root: QWidget) -> None:
        self._root = root
        self._marker = _Marker(root)
        self._guides = _Guides(root)
        QApplication.instance().installEventFilter(self)
        self._schedule_layout()

    def mount_layout(self, layout: QLayout) -> None:
        # The engine still owns the pane children and their mounts. The shared
        # allocation keeps a replaced leaf's bounds identical to its preview.
        layout.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        layout.setEnabled(False)
        self._schedule_layout()

    def unmount(self, root: QWidget) -> None:
        if root is self._root:
            QApplication.instance().removeEventFilter(self)
            self._cancel()
            if self._marker is not None:
                self._marker.deleteLater()
            self._marker = None
            if self._guides is not None:
                self._guides.deleteLater()
            self._guides = None
            self._splitters.cancel()
            for handle in self._handles:
                handle.deleteLater()
            self._handles.clear()
            self._root = None

    def register(self, region: str, pane: QTabWidget) -> None:
        if region in self._panes:
            self._cancel()
        self._panes[region] = pane
        self._schedule_layout()

    def unregister(self, region: str, pane: QTabWidget) -> None:
        if self._panes.get(region) is pane:
            self._cancel()
            del self._panes[region]

    def arrangement_changed(self, arrangement: Arrangement) -> None:
        if self._press is not None and self._press.drag.arrangement is not arrangement:
            self._cancel()
        self._schedule_layout()

    def _schedule_layout(self) -> None:
        if self._root is not None:
            QTimer.singleShot(0, self._root, self._layout_panes)

    def _layout_panes(self) -> None:
        root = self._root
        if root is not None:
            self.workbench.report_extent(root.width(), root.height())
            bounds = self._splitters.layout(root.contentsRect().getRect())
            dividers = self._splitters.handles
            while len(self._handles) > len(dividers):
                old = self._handles.pop()
                old.hide()
                old.deleteLater()
            for index, divider in enumerate(dividers):
                if index == len(self._handles):
                    self._handles.append(_Handle(root))
                handle = self._handles[index]
                handle.setGeometry(*divider.bounds)
                handle.setCursor(Qt.CursorShape.SplitVCursor if divider.vertical else Qt.CursorShape.SplitHCursor)
                handle.show()
            for region, pane in self._panes.items():
                if region in bounds and pane.parentWidget() is root:
                    pane.setGeometry(*bounds[region])

    def _pause_strips(self, paused: bool) -> None:
        for pane in self._panes.values():
            pause = getattr(pane.tabBar(), "pause_motion", None)
            if pause is not None:
                pause(paused)

    def _cancel(self) -> None:
        if self._press is not None:
            self._pause_strips(False)
        self._press = None
        self._dragging = False
        if self._marker is not None:
            self._marker.present(None)
        if self._guides is not None:
            self._guides.present(None)
        self._hovered = None

    def eventFilter(self, receiver: QObject, event: QEvent) -> bool:
        kind = event.type()
        if self._splitters.active:
            escape = isinstance(event, QKeyEvent) and kind == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Escape
            if escape or (receiver is self._root and kind in (QEvent.Type.WindowDeactivate, QEvent.Type.Hide, QEvent.Type.Resize)):
                self._splitters.cancel()
                self._schedule_layout()
                if escape:
                    return True
        if isinstance(event, QMouseEvent) and isinstance(receiver, _Handle) and receiver in self._handles:
            point = event.globalPosition().toTuple()
            if kind == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
                self._cancel()
                self._splitters.begin(self._handles.index(receiver), point)
                return True
            if self._splitters.active and kind in (QEvent.Type.MouseMove, QEvent.Type.MouseButtonRelease):
                self._splitters.move(point)
                if kind == QEvent.Type.MouseButtonRelease:
                    self._splitters.release()
                self._layout_panes()
                return True
        if receiver is self._root and kind == QEvent.Type.Resize:
            self._schedule_layout()
        if isinstance(event, QMouseEvent):
            if kind in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonDblClick):
                if event.button() == Qt.MouseButton.LeftButton:
                    return self._begin(receiver, event)
            elif self._press is not None and receiver is self._press.pane.tabBar():
                return self._track(event)

        press = self._press
        if press is None:
            return False
        if isinstance(event, QKeyEvent) and kind == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Escape:
            self._cancel()
            return True
        if self._invalidates_geometry(press, receiver, kind):
            self._cancel()
        return False

    def _begin(self, receiver: QObject, event: QMouseEvent) -> bool:
        self._cancel()
        if not isinstance(receiver, QTabBar):
            return False
        for region, pane in self._panes.items():
            if receiver is pane.tabBar():
                index = receiver.tabAt(event.position().toPoint())
                tab_id = tab_id_at(pane, index)
                if tab_id is not None and pane.isTabEnabled(index) and pane.isTabVisible(index):
                    # Wait to select until release so a canceled drag cannot select its source.
                    self._press = _Press(DockDrag(self.workbench, region, tab_id), pane,
                                         event.globalPosition().toPoint())
                    self._pause_strips(True)
                    receiver.setFocus(Qt.FocusReason.MouseFocusReason)
                    return True
                # A gap between moving headers is not a native target.
                return bool(getattr(receiver, "moves", None))
        return False

    def _track(self, event: QMouseEvent) -> bool:
        press = self._press
        marker = self._marker
        if press is None or marker is None:
            return False
        if self.workbench.presentation is not press.drag.arrangement:
            self._cancel()
            return True
        point = event.globalPosition().toPoint()
        if event.type() == QEvent.Type.MouseMove:
            if not event.buttons() & Qt.MouseButton.LeftButton:
                self._cancel()
            elif self._dragging or (point - press.position).manhattanLength() >= QApplication.startDragDistance():
                self._dragging = True
                cue = self._resolve(press, point)
                marker.present(cue)
                if self._guides is not None and self._root is not None:
                    local = self._root.mapFromGlobal(point)
                    self._guides.present(press.drag.feedback(
                        self._hovered, (local.x(), local.y()), self._root.rect().getRect(), cue,
                    ))
            return True
        if event.type() != QEvent.Type.MouseButtonRelease or event.button() != Qt.MouseButton.LeftButton:
            return False
        if self._dragging:
            drop = marker.drop if marker.painted else None
            release = self._resolve(press, point) if drop is not None else None
            self._cancel()
            press.drag.release(drop, release)
        else:
            self._cancel()
            index = press.pane.tabBar().tabAt(event.position().toPoint())
            if tab_id_at(press.pane, index) == press.drag.tab_id and press.pane.isTabEnabled(index):
                if not isinstance(self.workbench.select(press.drag.tab_id, from_region=press.drag.source), Rejected):
                    press.pane.setCurrentIndex(index)
        return True

    def _invalidates_geometry(self, press: _Press, receiver: QObject, kind: QEvent.Type) -> bool:
        if kind == QEvent.Type.UngrabMouse:
            return receiver is press.pane.tabBar()
        root = self._root
        if root is None:
            return False
        window = root.window()
        if kind == QEvent.Type.WindowDeactivate:
            return receiver in (window, window.windowHandle())
        if kind in (
            QEvent.Type.Resize, QEvent.Type.Move, QEvent.Type.Hide, QEvent.Type.StyleChange,
            QEvent.Type.LayoutDirectionChange, QEvent.Type.Wheel,
        ):
            return receiver in (root, window) or any(
                receiver in (pane, pane.tabBar()) for pane in self._panes.values()
            )
        return False

    def _resolve(self, press: _Press, global_point: QPoint) -> DropCue | None:
        root = self._root
        self._hovered = None
        under_pointer = QApplication.widgetAt(global_point)
        if root is None or under_pointer is None:
            return None
        point = root.mapFromGlobal(global_point)
        for region, pane in self._panes.items():
            if pane is not under_pointer and not pane.isAncestorOf(under_pointer):
                continue
            bar = pane.tabBar()
            local = bar.mapFromGlobal(global_point)
            if bar.rect().contains(local) and bar.childAt(local) is not None:
                return None
            ids = tuple(tab_id_at(pane, index) for index in range(pane.count()))
            origin = bar.mapTo(root, QPoint())
            slots = tuple(TabHit(tab_id, bar.tabRect(index).translated(origin).getRect())
                          for index, tab_id in enumerate(ids) if tab_id is not None)
            strip = QRect(origin, bar.size()).getRect() if bar.isVisible() else None
            outer = QRect(pane.mapTo(root, QPoint()), pane.size()).getRect()
            rtl = bar.layoutDirection() == Qt.LayoutDirection.RightToLeft
            attached = None
            if getattr(bar, "moves", None) and bar.rect().contains(local):
                # While slots cross, native index order is not visual order.
                # Give DockDrag the topmost visible slot and its trailing edge
                # as the insertion boundary before the logical successor.
                index = bar.tabAt(local)
                if index < 0 or len(slots) != len(ids):
                    return None
                attached = tuple(slot.tab_id for slot in slots)
                visible = slots[index]
                slots = (visible,)
                if index + 1 < len(attached):
                    x, y, width, height = visible.bounds
                    edge = x - width if rtl else x + width
                    slots += (TabHit(attached[index + 1], (edge, y, width, height)),)
            hit = PaneHit(region, outer, slots, strip, rtl, attached_ids=attached)
            self._hovered = hit
            cue = press.drag.resolve(hit, (point.x(), point.y()))
            if cue is not None and cue.incoming is None:
                marker_x = cue.marker[0] + 1 - origin.x()
                edge = QPoint(min(max(marker_x, 0), bar.width() - 1), local.y())
                if bar.childAt(edge) is not None:
                    return None
            return cue
        return None
