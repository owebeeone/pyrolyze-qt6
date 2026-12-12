#@pyrolyze
"""Qt docked panes and owned windows for the Magic Tabs workbench."""

from dataclasses import dataclass
from functools import partial

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QTabWidget, QWidget
from shiboken6 import isValid

from pyrolyze.api import advertise_mount, default, keyed, mount_key, pyrolyze, use_effect, use_memo
from pyrolyze.magic_tabs import Arrangement, Floating, Region, Tab, TabId, Workbench
from pyrolyze.windows import Window
from pyrolyze_qt6 import PySide6UiLibrary as Q


_TAB_ID_PROPERTY = "pyrolyzeMagicTabId"


def _attach_content(workbench: Workbench, tab: Tab, widget: QWidget) -> None:
    widget.setProperty(_TAB_ID_PROPERTY, tab.id)
    end = workbench.hold_presentation(tab.id)
    # Native unmount notifications run before descendants have unmounted.
    # Qt destroys the container only after the subtree has left the layout.
    widget.destroyed.connect(lambda _object=None: end())


@dataclass(slots=True)
class _PaneSelection:
    workbench: Workbench
    widget: QTabWidget | None = None
    pending: TabId | None = None

    def mount(self, widget: QTabWidget) -> None:
        self.widget = widget
        self.apply_after_attachment(self.pending)

    def unmount(self, widget: QTabWidget) -> None:
        if self.widget is widget:
            self.widget = None

    def pick(self, index: int) -> None:
        widget = self.widget
        if widget is None or not 0 <= index < widget.count():
            return
        tab_id = widget.widget(index).property(_TAB_ID_PROPERTY)
        if isinstance(tab_id, int):
            self.workbench.select(TabId(tab_id))

    def apply_after_attachment(self, selected: TabId | None) -> None:
        self.pending = selected
        if self.widget is not None and selected is not None:
            QTimer.singleShot(0, partial(self._apply, self.widget, selected))

    def _apply(self, widget: QTabWidget, selected: TabId) -> None:
        if self.widget is not widget or self.pending != selected or not isValid(widget):
            return
        for index in range(widget.count()):
            if widget.widget(index).property(_TAB_ID_PROPERTY) == selected:
                widget.setCurrentIndex(index)
                return


@pyrolyze
def _Pane(workbench: Workbench, region: Region) -> None:
    selection = use_memo(lambda: _PaneSelection(workbench), deps=(workbench,))
    use_effect(lambda: selection.apply_after_attachment(region.selected), deps=(selection, region.selected))
    with Q.CQTabWidget(
        objectName=region.id,
        on_mount=selection.mount,
        on_unmount=selection.unmount,
        on_tabBarClicked=selection.pick,
    ):
        for tab in keyed(region.tabs, key=lambda tab: tab.id):
            with Q.CQWidget(windowTitle=tab.title, on_mount=partial(_attach_content, workbench, tab)):
                with Q.CQVBoxLayout():
                    advertise_mount(tab.mount_name, target=default, expose=True)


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
    """Render one current floating host at the app's child-window outlet."""
    tab = host.tab
    with Window(tab.title, on_close_requested=partial(_request_close, workbench, host)):
        with Q.CQWidget(on_mount=partial(_attach_content, workbench, tab)):
            with Q.CQVBoxLayout():
                advertise_mount(tab.mount_name, target=default, expose=True)
