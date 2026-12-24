"""In-window tab dragging against the realized Qt panes."""

from dataclasses import dataclass
from functools import partial
from time import perf_counter

from PySide6.QtCore import QCoreApplication, QEasingCurve, QEvent, QObject, QPoint, QRect, QTimer, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QGuiApplication, QKeyEvent, QKeySequence, QShortcut, QMouseEvent, QPaintEvent, QPainter, QPalette, QPen, QRegion
from PySide6.QtWidgets import QApplication, QLabel, QLayout, QStyle, QTabBar, QTabWidget, QWidget

from pyrolyze.magic_tabs import Arrangement, Floating, Rejected, TabId, Workbench
from pyrolyze.magic_tabs.splitters import Splitters
from pyrolyze.magic_tabs.drag import DockDrag, DragFeedback, DropCue, PaneHit, TabHit

from ._control_colors import blend
from .controls import DesktopGroup


TAB_ID_PROPERTY = "pyrolyzeMagicTabId"


def control_modifier() -> Qt.KeyboardModifier:
    # Cocoa normally maps physical Control to Qt's Meta modifier.
    if QGuiApplication.platformName() == "cocoa" and not QCoreApplication.testAttribute(
        Qt.ApplicationAttribute.AA_MacDontSwapCtrlAndMeta
    ):
        return Qt.KeyboardModifier.MetaModifier
    return Qt.KeyboardModifier.ControlModifier


def close_sequence() -> QKeySequence:
    # Explicitly use W even on platforms whose first Close binding is Ctrl-F4.
    modifier = Qt.KeyboardModifier.ControlModifier
    if QGuiApplication.platformName() == "cocoa" and QCoreApplication.testAttribute(
        Qt.ApplicationAttribute.AA_MacDontSwapCtrlAndMeta
    ):
        modifier = Qt.KeyboardModifier.MetaModifier
    return QKeySequence(modifier | Qt.Key.Key_W)


def tab_id_at(pane: QTabWidget, index: int) -> TabId | None:
    if 0 <= index < pane.count():
        tab_id = pane.widget(index).property(TAB_ID_PROPERTY)
        if isinstance(tab_id, int):
            return TabId(tab_id)
    return None


@dataclass(frozen=True, slots=True)
class _Press:
    drag: DockDrag
    pane: QTabWidget | None
    position: QPoint
    header: QWidget
    closing: bool = False


def close_rect(tab: QRect, bar: QTabBar | None = None) -> QRect:
    """Leave the sloped seam and the leading drag grip out of the close target."""
    scale = getattr(bar, "_magic_tabs_scale", 1.0)
    if tab.width() < round(46 * scale):
        return QRect()
    half = round(8 * scale)
    center = tab.right() - round(15 * scale)
    return QRect(center - half, tab.center().y() - half, 2 * half + 1, 2 * half + 1)


class _Guides(QWidget):
    """Draw over the content without becoming the widget under the mouse."""

    def __init__(self, root: QWidget) -> None:
        super().__init__(root)
        self.setObjectName("magic-tabs-drag-guides")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.feedback: DragFeedback | None = None
        flags = Qt.WindowType
        self.badge = QLabel(self, flags.ToolTip | flags.FramelessWindowHint
                           | flags.WindowDoesNotAcceptFocus | flags.WindowTransparentForInput)
        self.badge.setObjectName("magic-tabs-drag-badge")
        self.badge.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.badge.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.badge.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.badge.setTextFormat(Qt.TextFormat.PlainText)
        self.badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge.setStyleSheet("background: #142943; color: white; font: bold 12px;"
                                "border: 1px solid white; border-radius: 6px;")
        self.hide()

    def present(self, feedback: DragFeedback | None) -> None:
        self.feedback = feedback
        if feedback is None:
            self.badge.hide()
            self.hide()
            return
        self.setGeometry(self.parentWidget().rect())
        self.raise_()
        self.show()
        self.update()
        x, y, w, h = feedback.badge.bounds
        self.badge.setText(self.badge.fontMetrics().elidedText(
            feedback.badge.text, Qt.TextElideMode.ElideRight, w - 6,
        ))
        self.badge.resize(w, h)
        self.badge.move(self.mapToGlobal(QPoint(x, y)))
        self.badge.show()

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
        for label in feedback.zones:
            active = label is feedback.active
            rect = QRect(*label.bounds).adjusted(1, 1, -1, -1)
            painter.setBrush(QColor("#075fc6" if active else "#eef6ff"))
            painter.setPen(QPen(QColor("#ffffff" if active else "#2471c9"), 2 if active else 1))
            painter.drawRoundedRect(rect, 6, 6)
            painter.setPen(QColor("#ffffff" if active else "#123d73"))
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
        self._painted = QRegion()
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
        self._painted = QRegion()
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
        self._painted = self._painted.united(event.region())

    @property
    def painted(self) -> bool:
        if self.drop is None or not self.isVisible():
            return False
        required = QRegion(self.rect())
        if self.drop.incoming is not None and self.drop.edge is None:
            # An opaque drawer can cover part of the join outline. Only
            # exposed strokes reach paint. An empty interior is not feedback.
            outline = required.subtracted(QRegion(self.rect().adjusted(2, 2, -2, -2)))
            required = outline.intersected(self.visibleRegion())
        return not required.isEmpty() and required.subtracted(self._painted).isEmpty()


class _Handle(DesktopGroup):
    theme = None
    dragging = False

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("magic-tabs-splitter")
        self.setAccessibleName("Resize panes")
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)

    def apply_appearance(self, appearance):
        self.theme = appearance.palette
        self.update()

    def _colors(self):
        theme = self.theme
        if theme is None:
            palette = self.palette()
            base = palette.color(QPalette.Window)
            ink = palette.color(QPalette.WindowText)
            if self.dragging:
                return ink, base
            if self.underMouse():
                return palette.color(QPalette.Highlight), palette.color(QPalette.HighlightedText)
            return blend(base, ink, 0.58), ink
        if self.dragging:
            return QColor(theme.text), QColor(theme.window)
        if self.underMouse():
            return QColor(theme.accent), QColor(theme.on_accent)
        if theme.scheme == "dark":
            return blend(theme.window, theme.text, 0.58), QColor(Qt.white)
        return blend(theme.muted, theme.window, 0.14), QColor(Qt.black)

    def paintEvent(self, event: QPaintEvent) -> None:
        line, mark = self._colors()
        rect = self.rect()
        grip = QRect(0, 0, 4, 32) if rect.height() > rect.width() else QRect(0, 0, 32, 4)
        grip.moveCenter(rect.center())
        with QPainter(self) as painter:
            painter.fillRect(rect, line)
            painter.fillRect(grip, mark)


def set_strip_colors(bar: QTabBar, colors: dict[str, str]) -> None:
    """Set optional per-strip colors without changing tab geometry or input."""
    bar._magic_tabs_colors = dict(colors)
    bar.update()


class TabDrag(QObject):
    """Own the native gesture and its preview for one mounted workbench."""

    def __init__(self, workbench: Workbench) -> None:
        super().__init__()
        self.workbench = workbench
        self._tab_colors: dict[str, str] | None = None
        self._tab_scale: tuple[float, float] | None = None
        self._splitters = Splitters(workbench)
        self._handles: list[_Handle] = []
        self._panes: dict[str, QTabWidget] = {}
        self._shortcuts: list[QShortcut] = []
        self._root: QWidget | None = None
        self._marker: _Marker | None = None
        self._guides: _Guides | None = None
        self._hovered: PaneHit | None = None
        self._press: _Press | None = None
        self._transparent: tuple[QWidget, float] | None = None
        self._dragging = False

    def set_tab_scale(self, zoom: float, font_scale: float) -> None:
        from ._tab_strip import scale_strip

        self._tab_scale = zoom, font_scale
        for pane in self._panes.values():
            scale_strip(pane, *self._tab_scale)
        self._schedule_layout()

    def set_tab_colors(self, colors: dict[str, str]) -> None:
        """Apply a palette to current and future tab strips on this workbench."""
        self._tab_colors = dict(colors)
        for pane in self._panes.values():
            set_strip_colors(pane.tabBar(), self._tab_colors)

    def mount(self, root: QWidget) -> None:
        self._root = root
        self._marker = _Marker(root)
        self._guides = _Guides(root)
        # Cocoa can consume Control-Tab before a widget sees KeyPress.
        # Register once per workbench and resolve the pane at activation time.
        control = control_modifier()
        for mods, step in ((control, 1), (control | Qt.KeyboardModifier.ShiftModifier, -1)):
            shortcut = QShortcut(QKeySequence(mods | Qt.Key.Key_Tab), root)
            shortcut.activated.connect(partial(self._cycle, step))
            self._shortcuts.append(shortcut)
        if self.workbench.closable_tabs:
            close = QShortcut(close_sequence(), root)
            close.activated.connect(self._close_selected)
            self._shortcuts.append(close)
        QApplication.instance().installEventFilter(self)
        self._schedule_layout()

    def _focused_pane(self) -> QTabWidget | None:
        focus = QApplication.focusWidget()
        while focus is not None and not isinstance(focus, QTabWidget) and not focus.isWindow():
            focus = focus.parentWidget()
        return focus if isinstance(focus, QTabWidget) else None

    def _close_selected(self) -> None:
        if self._press or self._splitters.active or QApplication.activePopupWidget():
            return
        focus = self._focused_pane()
        if focus is None:
            self.workbench.close_selected()
        else:
            for region, pane in self._panes.items():
                if pane is focus:
                    self.workbench.close_selected(region)
                    return

    def _cycle(self, step: int) -> None:
        if self._press or self._splitters.active or QApplication.activePopupWidget():
            return
        focus = self._focused_pane()
        if focus is not None:
            region = next((key for key, widget in self._panes.items() if widget is focus), None)
        else:
            region = self.workbench.tab_cycle_region()
        if region is not None and region in self._panes:
            self.cycle_pane(region, self._panes[region], step)

    def cycle_pane(self, region: str, pane: QTabWidget, step: int) -> None:
        for offset in range(1, pane.count()):
            index = (pane.currentIndex() + step * offset) % pane.count()
            if pane.isTabEnabled(index) and pane.isTabVisible(index):
                tab_id = tab_id_at(pane, index)
                if tab_id is not None and not isinstance(self.workbench.select(tab_id, from_region=region), Rejected):
                    pane.setCurrentIndex(index)
                    pane.tabBar().setFocus()
                break

    def mount_layout(self, layout: QLayout) -> None:
        # The engine still owns the pane children and their mounts. The shared
        # allocation keeps a replaced leaf's bounds identical to its preview.
        layout.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        layout.setEnabled(False)
        self._schedule_layout()

    def unmount(self, root: QWidget) -> None:
        if root is self._root:
            for shortcut in self._shortcuts:
                shortcut.setEnabled(False)
                shortcut.deleteLater()
            self._shortcuts.clear()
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
        if self._tab_scale is not None:
            from ._tab_strip import scale_strip

            scale_strip(pane, *self._tab_scale)
        if self._tab_colors is not None:
            set_strip_colors(pane.tabBar(), self._tab_colors)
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
                if handle.dragging and not self._splitters.active:
                    handle.dragging = False
                    handle.update()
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

    def _expose_destination(self, window: QWidget) -> None:
        import ctypes as c

        capture = c.windll.user32.GetCapture
        capture.restype = c.c_void_p
        original = capture()
        hidden = self._transparent = window, window.windowOpacity()

        def check_capture() -> None:
            # Win32 can transfer capture without sending Qt an UngrabMouse.
            if self._transparent is hidden:
                if capture() != original:
                    self._cancel()
                else:
                    QTimer.singleShot(32, self, check_capture)

        window.setWindowOpacity(0)
        if original:
            check_capture()

    def _cancel(self) -> None:
        hidden, self._transparent = self._transparent, None
        if hidden is not None:
            window, opacity = hidden
            window.setWindowOpacity(opacity)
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
                receiver.dragging = self._splitters.active
                receiver.update()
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
            elif self._press is not None and receiver is self._press.header:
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

    def bind_floating(self, header: QWidget, host: Floating) -> None:
        header._magic_tabs_float = host
        header.setToolTip("Drag to dock elsewhere or double-click to return to the last pane.")
        if self.workbench.closable_tabs:
            close = QShortcut(close_sequence(), header)
            close.activated.connect(partial(self.workbench.request_window_close, host))

    def _begin(self, receiver: QObject, event: QMouseEvent) -> bool:
        self._cancel()
        host = getattr(receiver, "_magic_tabs_float", None)
        if isinstance(receiver, QWidget) and host in self.workbench.presentation.floating:
            if event.type() == QEvent.Type.MouseButtonDblClick:
                receiver._last_dock_click = None
                self.workbench.dock(host)
                return True
            self._press = _Press(DockDrag(self.workbench, host, host.tab.id), None,
                                 event.globalPosition().toPoint(), receiver)
            self._pause_strips(True)
            receiver.setFocus(Qt.FocusReason.MouseFocusReason)
            return True
        if not isinstance(receiver, QTabBar):
            return False
        for region, pane in self._panes.items():
            if receiver is pane.tabBar():
                index = receiver.tabAt(event.position().toPoint())
                tab_id = tab_id_at(pane, index)
                if tab_id is not None and pane.isTabEnabled(index) and pane.isTabVisible(index):
                    # Wait to select until release so a canceled drag cannot select its source.
                    closing = self.workbench.closable_tabs and close_rect(receiver.tabRect(index), receiver).contains(
                        event.position().toPoint()
                    )
                    self._press = _Press(DockDrag(self.workbench, region, tab_id), pane,
                                         event.globalPosition().toPoint(), receiver, closing)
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
        if press.closing and press.pane is not None:
            if event.type() == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton:
                self._cancel()
                bar = press.pane.tabBar()
                pos = event.position().toPoint()
                index = bar.tabAt(pos)
                if (tab_id_at(press.pane, index) == press.drag.tab_id and press.pane.isTabEnabled(index)
                        and close_rect(bar.tabRect(index), bar).contains(pos)):
                    self.workbench.close(press.drag.tab_id)
            return True
        if event.type() == QEvent.Type.MouseMove:
            if not event.buttons() & Qt.MouseButton.LeftButton:
                self._cancel()
            elif self._dragging or (point - press.position).manhattanLength() >= QApplication.startDragDistance():
                if not self._dragging and isinstance(press.drag.source, Floating):
                    press.header._last_dock_click = None
                if (not self._dragging and isinstance(press.drag.source, Floating)
                        and QApplication.platformName() == "windows"):
                    # Retain the mouse grab and Escape while exposing the destination.
                    self._expose_destination(press.header.window())
                self._dragging = True
                cue = self._resolve(press, point)
                marker.present(cue)
                if self._guides is not None and self._root is not None:
                    local = self._root.mapFromGlobal(point)
                    # Keep targets in workbench coordinates but constrain the badge to the display.
                    screen = QApplication.screenAt(point)
                    viewport = (screen.availableGeometry().translated(-self._root.mapToGlobal(QPoint()))
                                if screen else QRect(local.x() - 512, local.y() - 512, 1024, 1024))
                    self._guides.present(press.drag.feedback(
                        self._hovered, (local.x(), local.y()), viewport.getRect(), cue,
                    ))
            return True
        if event.type() != QEvent.Type.MouseButtonRelease or event.button() != Qt.MouseButton.LeftButton:
            return False
        if self._dragging:
            drop = marker.drop if marker.painted else None
            release = self._resolve(press, point) if drop is not None else None
            hidden, self._transparent = self._transparent, None
            self._cancel()
            try:
                press.drag.release(drop, release)
            finally:
                # A committed move retires the floating window. Restoring
                # it between the drop and unmount would flash its old frame.
                if hidden is not None and press.drag.source in self.workbench.presentation.floating:
                    hidden[0].setWindowOpacity(hidden[1])
        else:
            self._cancel()
            if press.pane is None and isinstance(press.drag.source, Floating):
                # Expanded Windows captions can deliver two ordinary click
                # sequences across native surfaces without a Qt double click.
                # Count only completed clicks on this handle, never a drag.
                header = press.header
                previous = getattr(header, "_last_dock_click", None)
                now = perf_counter()
                hints = QApplication.styleHints()
                if (previous is not None
                        and 0 < (now - previous[0]) * 1000 <= hints.mouseDoubleClickInterval()
                        and (point - previous[1]).manhattanLength() <= hints.mouseDoubleClickDistance()):
                    header._last_dock_click = None
                    self.workbench.dock(press.drag.source)
                else:
                    header._last_dock_click = now, point
                return True
            if press.pane is None or not isinstance(press.drag.source, str):
                return True
            index = press.pane.tabBar().tabAt(event.position().toPoint())
            if tab_id_at(press.pane, index) == press.drag.tab_id and press.pane.isTabEnabled(index):
                if not isinstance(self.workbench.select(press.drag.tab_id, from_region=press.drag.source), Rejected):
                    press.pane.setCurrentIndex(index)
        return True

    def _invalidates_geometry(self, press: _Press, receiver: QObject, kind: QEvent.Type) -> bool:
        if kind == QEvent.Type.UngrabMouse:
            return receiver is press.header
        root = self._root
        if root is None:
            return False
        window = press.header.window()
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
        if self._transparent is not None and under_pointer.window() is self._transparent[0]:
            # widgetAt still reports a fully transparent top-level under
            # Windows capture. Verify what is actually exposed before looking
            # inside the destination, including on scaled displays.
            import ctypes as c
            from ctypes import wintypes

            window = root.window()
            hwnd = int(window.winId())
            local = window.mapFromGlobal(global_point)
            physical = local * window.devicePixelRatioF()
            pt = wintypes.POINT(physical.x(), physical.y())
            user = c.windll.user32
            user.WindowFromPoint.restype = user.GetAncestor.restype = wintypes.HWND
            if not user.ClientToScreen(wintypes.HWND(hwnd), c.byref(pt)):
                return None
            hit = user.WindowFromPoint(pt)
            if not hit or user.GetAncestor(wintypes.HWND(hit), 2) != hwnd:
                return None
            under_pointer = window.childAt(local)
            if under_pointer is None:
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
