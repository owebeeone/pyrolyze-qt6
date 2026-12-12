#@pyrolyze
"""Qt docked panes and owned windows for the Magic Tabs workbench."""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial

from PySide6.QtCore import QEvent, QObject, QTimer, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent, QWheelEvent
from PySide6.QtWidgets import QStyle, QTabBar, QTabWidget, QWidget
from shiboken6 import isValid

from pyrolyze.api import advertise_mount, default, keyed, mount_key, pyrolyze, use_effect, use_memo
from pyrolyze.magic_tabs import Arrangement, Floating, Region, Rejected, Tab, TabId, Workbench
from pyrolyze.windows import Window
from pyrolyze_qt6 import PySide6UiLibrary as Q


_TAB_ID_PROPERTY = "pyrolyzeMagicTabId"


def _identify(tab: Tab, widget: QWidget) -> None:
    widget.setProperty(_TAB_ID_PROPERTY, tab.id)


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
    def __init__(self, workbench: Workbench, region_id: str) -> None:
        super().__init__()
        self.workbench = workbench
        self.region_id = region_id
        self.widget: QTabWidget | None = None
        self.pending: TabId | None = None
        self._pressed_page: QWidget | None = None

    def mount(self, widget: QTabWidget) -> None:
        self.widget = widget
        widget.installEventFilter(self)
        widget.tabBar().installEventFilter(self)
        self.apply_after_attachment(self.pending)

    def unmount(self, widget: QTabWidget) -> None:
        if self.widget is widget:
            widget.removeEventFilter(self)
            widget.tabBar().removeEventFilter(self)
            self.widget = None
            self._pressed_page = None

    def pick(self, index: int) -> bool:
        widget = self.widget
        if widget is None or not 0 <= index < widget.count():
            return False
        tab_id = widget.widget(index).property(_TAB_ID_PROPERTY)
        if not isinstance(tab_id, int):
            return False
        return not isinstance(self.workbench.select(TabId(tab_id), from_region=self.region_id), Rejected)

    def eventFilter(self, receiver: QObject, event: QEvent) -> bool:
        widget = self.widget
        if widget is None:
            return False
        bar = widget.tabBar()
        if event.type() in (QEvent.Type.Hide, QEvent.Type.UngrabMouse):
            self._pressed_page = None
        if receiver is bar and isinstance(event, (QMouseEvent, QWheelEvent)):
            return self._pointer_input(widget, bar, event)
        if not isinstance(event, QKeyEvent) or event.type() != QEvent.Type.KeyPress:
            return False
        step = self._navigation_step(widget, receiver, event)
        if step == 0 or widget.count() <= 1:
            return False
        for offset in range(1, widget.count()):
            index = (widget.currentIndex() + step * offset) % widget.count()
            if widget.isTabEnabled(index) and widget.isTabVisible(index):
                if self.pick(index):
                    widget.setCurrentIndex(index)
                break
        return True

    def _pointer_input(self, widget: QTabWidget, bar: QTabBar, event: QMouseEvent | QWheelEvent) -> bool:
        previous = widget.currentIndex()
        activated_page: QWidget | None = None
        if isinstance(event, QWheelEvent):
            bar.wheelEvent(event)
        else:
            kind = event.type()
            if (event.button() != Qt.MouseButton.LeftButton
                    or kind not in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease)):
                return False
            index = bar.tabAt(event.position().toPoint())
            page = widget.widget(index) if index >= 0 and bar.isTabEnabled(index) else None
            if kind == QEvent.Type.MouseButtonPress:
                self._pressed_page = page
                matching_press = True
            else:
                matching_press = page is self._pressed_page
                self._pressed_page = None
            activation = bar.style().styleHint(QStyle.StyleHint.SH_TabBar_SelectMouseType, None, bar)
            if kind.value != activation or page is None:
                return False
            if kind == QEvent.Type.MouseButtonPress:
                bar.mousePressEvent(event)
            else:
                bar.mouseReleaseEvent(event)
            if matching_press:
                activated_page = page

        current = widget.currentIndex()
        reactivated = activated_page is not None and widget.widget(current) is activated_page
        if (current != previous or reactivated) and not self.pick(current):
            widget.setCurrentIndex(previous)
        return True

    @staticmethod
    def _navigation_step(widget: QTabWidget, receiver: QObject, event: QKeyEvent) -> int:
        key = event.key()
        modifiers = event.modifiers()
        if modifiers in (Qt.KeyboardModifier.ControlModifier,
                         Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier):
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

    def _apply(self, widget: QTabWidget, selected: TabId) -> None:
        if self.widget is not widget or self.pending != selected or not isValid(widget):
            return
        region = next((region for region in self.workbench.snapshot.regions if region.id == self.region_id), None)
        if region is None or region.selected != selected:
            return
        for index in range(widget.count()):
            if widget.widget(index).property(_TAB_ID_PROPERTY) == selected:
                widget.setCurrentIndex(index)
                return


@pyrolyze
def _TabContents(workbench: Workbench, tab: Tab) -> None:
    presentation = use_memo(lambda: _Presentation(workbench, tab.id), deps=(workbench, tab.id))
    with Q.CQVBoxLayout():
        with Q.CQWidget():
            with Q.CQVBoxLayout():
                advertise_mount(tab.mount_name, target=default, expose=True)
        # Native unmount visits sibling subtrees in order. This marker runs
        # after the tab content's handlers, even once the Qt loop has stopped.
        Q.CQWidget(visible=False, on_mount=presentation.mount, on_unmount=presentation.unmount)


@pyrolyze
def _Pane(workbench: Workbench, region: Region) -> None:
    selection = use_memo(lambda: _PaneSelection(workbench, region.id), deps=(workbench, region.id))
    use_effect(lambda: selection.apply_after_attachment(region.selected), deps=(selection, region.tabs, region.selected))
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
    with Q.CQWidget():
        with Q.CQHBoxLayout():
            for region in keyed(arrangement.regions, key=lambda region: region.id):
                with _Pane(workbench, region):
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
    tab = host.tab
    with Window(tab.title, on_close_requested=partial(_request_close, workbench, host)):
        with Q.CQWidget():
            with _TabContents(workbench, tab):
                advertise_mount(tab.mount_name, target=mount_key(tab.mount_name), expose=True)
