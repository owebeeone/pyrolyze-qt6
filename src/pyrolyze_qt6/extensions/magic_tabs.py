#@pyrolyze
"""Qt docked panes and owned windows for the Magic Tabs workbench."""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial

from PySide6.QtCore import QEvent, QMargins, QObject, QTimer, Qt
from PySide6.QtGui import QHoverEvent, QKeyEvent, QWheelEvent
from PySide6.QtWidgets import QTabWidget, QWidget
from shiboken6 import isValid

from pyrolyze.api import use_grip
from pyrolyze.api import advertise_mount, default, keyed, mount_key, pyrolyze, use_effect, use_memo
from pyrolyze.magic_tabs import Arrangement, Floating, Region, Rejected, Tab, TabId, Workbench
from pyrolyze.motion import Motion
from pyrolyze.windows import Window
from pyrolyze_qt6 import PySide6UiLibrary as Q

from ._tab_chooser import TabChooser
from ._tab_strip import paint_strip, style_strip
from ._tab_drag import TAB_ID_PROPERTY, TabDrag, close_rect, control_modifier, tab_id_at


def _identify(tab: Tab, widget: QWidget) -> None:
    widget.setProperty(TAB_ID_PROPERTY, tab.id)


@dataclass(slots=True)
class _Presentation:
    workbench: Workbench
    tab_id: TabId
    endings: dict[QWidget, Callable[[], None]] = field(default_factory=dict)

    def mount(self, marker: QWidget) -> None:
        self.endings[marker] = self.workbench.hold_presentation(self.tab_id)

    def unmount(self, marker: QWidget) -> None:
        self.endings.pop(marker)()


class _PaneSelection(QObject):
    def __init__(self, workbench: Workbench, region: Region, drag: TabDrag) -> None:
        super().__init__()
        self.workbench = workbench
        self.region_id = region.id
        self.drag = drag
        self.chooser = TabChooser(workbench, region)
        self.widget: QTabWidget | None = None
        self.pending: TabId | None = None

    def mount(self, widget: QTabWidget) -> None:
        self.widget = widget
        self.chooser.mount(widget)
        style_strip(widget.tabBar(), self.workbench.closable_tabs)
        self.drag.register(self.region_id, widget)
        widget.installEventFilter(self)
        widget.tabBar().installEventFilter(self)
        self.apply_after_attachment(self.pending)

    def unmount(self, widget: QTabWidget) -> None:
        if self.widget is widget:
            widget.removeEventFilter(self)
            widget.tabBar().removeEventFilter(self)
            self.drag.unregister(self.region_id, widget)
            self.chooser.unmount(widget)
            self.widget = None

    def pick(self, index: int) -> bool:
        widget = self.widget
        if widget is None:
            return False
        tab_id = tab_id_at(widget, index)
        if tab_id is None:
            return False
        return not isinstance(self.workbench.select(tab_id, from_region=self.region_id), Rejected)

    def eventFilter(self, receiver: QObject, event: QEvent) -> bool:
        widget = self.widget
        if widget is None:
            return False
        bar = widget.tabBar()
        if receiver is bar:
            if event.type() == QEvent.Type.Paint:
                paint_strip(bar)
                return True
            if isinstance(event, QHoverEvent):
                if self.workbench.closable_tabs:
                    point = event.position().toPoint()
                    index = bar.tabAt(point) if event.type() != QEvent.Type.HoverLeave else -1
                    on_close = (index >= 0 and bar.isTabEnabled(index)
                                and close_rect(bar.tabRect(index), bar).contains(point))
                    cursor = Qt.CursorShape.ArrowCursor if on_close else Qt.CursorShape.OpenHandCursor
                    if bar.cursor().shape() != cursor:
                        bar.setCursor(cursor)
                bar.update()
        if receiver is bar and isinstance(event, QWheelEvent):
            previous = widget.currentIndex()
            bar.wheelEvent(event)
            current = widget.currentIndex()
            if current != previous and not self.pick(current):
                widget.setCurrentIndex(previous)
            return True
        if not isinstance(event, QKeyEvent) or event.type() != QEvent.Type.KeyPress:
            return False
        step = self._navigation_step(widget, receiver, event)
        if step == 0 or widget.count() <= 1:
            return False
        self.drag.cycle_pane(self.region_id, widget, step)
        return True

    @staticmethod
    def _navigation_step(widget: QTabWidget, receiver: QObject, event: QKeyEvent) -> int:
        key = event.key()
        modifiers = event.modifiers()
        control = control_modifier()
        if modifiers in (control, control | Qt.KeyboardModifier.ShiftModifier):
            if key in (Qt.Key.Key_Tab, Qt.Key.Key_Backtab):
                backwards = key == Qt.Key.Key_Backtab or bool(modifiers & Qt.KeyboardModifier.ShiftModifier)
                return -1 if backwards else 1
        if receiver is widget.tabBar() and modifiers == Qt.KeyboardModifier.NoModifier:
            if key in (Qt.Key.Key_Left, Qt.Key.Key_Right):
                forwards = key == Qt.Key.Key_Right
                if widget.layoutDirection() == Qt.LayoutDirection.RightToLeft:
                    forwards = not forwards
                return 1 if forwards else -1
        return 0

    def apply_after_attachment(self, selected: TabId | None) -> None:
        self.pending = selected
        if self.widget is not None and selected is not None:
            QTimer.singleShot(0, partial(self._apply, self.widget, selected))

    def project(self, region: Region) -> None:
        self.chooser.update(region)
        self.apply_after_attachment(region.selected)

    def _apply(self, widget: QTabWidget, selected: TabId) -> None:
        if self.widget is not widget or self.pending != selected or not isValid(widget):
            return
        region = next((region for region in self.workbench.presentation.regions if region.id == self.region_id), None)
        if region is None or region.selected != selected:
            return
        for index in range(widget.count()):
            if tab_id_at(widget, index) == selected:
                widget.setCurrentIndex(index)
                return


@pyrolyze
def _TabContents(workbench: Workbench, tab: Tab) -> None:
    presentation = use_memo(lambda: _Presentation(workbench, tab.id), deps=(workbench, tab.id))
    with Q.CQVBoxLayout(motion=Motion.OFF, contentsMargins=QMargins(0, 0, 0, 0)):
        with Q.CQWidget():
            with Q.CQVBoxLayout(motion=Motion.OFF, contentsMargins=QMargins(0, 0, 0, 0)):
                advertise_mount(tab.mount_name, target=default, expose=True)
        # Native unmount visits sibling subtrees in order. This marker runs
        # after the tab content's handlers, even once the Qt loop has stopped.
        Q.CQWidget(visible=False, on_mount=presentation.mount, on_unmount=presentation.unmount)


@pyrolyze
def _Pane(workbench: Workbench, region: Region, drag: TabDrag) -> None:
    selection = use_memo(lambda: _PaneSelection(workbench, region, drag), deps=(workbench, region.id, drag))
    use_effect(lambda: selection.project(region), deps=(selection, region))
    with Q.CQTabWidget(
        objectName=region.id,
        on_mount=selection.mount,
        on_unmount=selection.unmount,
    ):
        for tab in keyed(region.tabs, key=lambda tab: tab.id):
            with Q.CQWidget(windowTitle=tab.title, on_mount=partial(_identify, tab)):
                with _TabContents(workbench, tab):
                    advertise_mount(tab.mount_name, target=mount_key(tab.mount_name), expose=True)


@pyrolyze
def DockedTabs(workbench: Workbench, arrangement: Arrangement) -> None:
    """Compose the workbench's docked regions side by side."""
    drag = use_memo(lambda: TabDrag(workbench), deps=(workbench,))
    use_effect(lambda: drag.arrangement_changed(arrangement), deps=(drag, arrangement))
    with Q.CQWidget(on_mount=drag.mount, on_unmount=drag.unmount):
        with Q.CQHBoxLayout(on_mount=drag.mount_layout):
            for region in keyed(arrangement.regions, key=lambda region: region.id):
                with _Pane(workbench, region, drag):
                    for tab in keyed(region.tabs, key=lambda tab: tab.id):
                        advertise_mount(tab.mount_name, target=mount_key(tab.mount_name), expose=True)


def _request_close(workbench: Workbench, host: Floating) -> None:
    workbench.request_window_close(host)


@pyrolyze
def FloatingTab(workbench: Workbench, host: Floating) -> None:
    """Render a floating host alongside the app's FloatingOutlet registration.

    Key the outlet loop by the Floating object so a queued close belongs to
    this native window. The rendered content still uses the logical tab ID.
    """
    state = use_grip(workbench._presentation_ref())
    tab = state.current_tab(host)
    with Window(tab.title, on_close_requested=partial(_request_close, workbench, host)):
        with Q.CQWidget():
            with _TabContents(workbench, tab):
                advertise_mount(tab.mount_name, target=mount_key(tab.mount_name), expose=True)
