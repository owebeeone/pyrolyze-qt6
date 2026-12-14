"""Keyboard-accessible tab selection and transient native page previews."""

from PySide6.QtCore import QEvent, QPoint, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QAction, QMouseEvent
from PySide6.QtWidgets import QApplication, QMenu, QTabWidget, QToolButton

from pyrolyze.magic_tabs import Region, Rejected, TabId, Workbench, tab_choice_labels

from ._tab_drag import tab_id_at


class _ChooserButton(QToolButton):
    def sizeHint(self) -> QSize:
        # QTabWidget reserves the corner's size hint even with a maximumWidth.
        size = super().sizeHint()
        size.setWidth(min(size.width(), max(108, self.fontMetrics().horizontalAdvance(self.text()) + 18)))
        return size


class _ChooserMenu(QMenu):
    pointer_left_entry = Signal()

    def leaveEvent(self, event: QEvent) -> None:
        super().leaveEvent(event)
        self.pointer_left_entry.emit()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        super().mouseMoveEvent(event)
        if self.actionAt(event.position().toPoint()) is None:
            self.pointer_left_entry.emit()


class TabChooser:
    def __init__(self, workbench: Workbench, region: Region) -> None:
        self._workbench = workbench
        self._region = region
        self._pane: QTabWidget | None = None
        self._button: QToolButton | None = None
        self._menu: QMenu | None = None

    def mount(self, pane: QTabWidget) -> None:
        self._pane = pane
        pane.setUsesScrollButtons(True)
        pane.setElideMode(Qt.TextElideMode.ElideMiddle)
        if not self._workbench.show_tab_chooser:
            self._refresh()
            return
        button = _ChooserButton(pane)
        button.setObjectName("magic-tabs-chooser")
        button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        button.clicked.connect(self._open)
        menu = _ChooserMenu(button)
        menu.setObjectName("magic-tabs-choices")
        menu.hovered.connect(self._peek)
        menu.triggered.connect(self._select)
        menu.aboutToHide.connect(self._restore)
        menu.pointer_left_entry.connect(self._restore)
        self._button, self._menu = button, menu
        pane.setCornerWidget(button)
        self._refresh()

    def unmount(self, pane: QTabWidget) -> None:
        if self._pane is pane:
            if self._menu is not None:
                self._menu.hide()
            self._pane = self._button = self._menu = None

    def update(self, region: Region) -> None:
        self._region = region
        if self._menu is not None:
            self._menu.hide()
        self._refresh()

    def _refresh(self) -> None:
        pane, button = self._pane, self._button
        if pane is None:
            return
        tabs = self._region.tabs
        labels = dict(zip((tab.id for tab in tabs), tab_choice_labels(tabs), strict=True))
        if button is not None:
            current = labels.get(self._region.selected, "")
            button.setText(f"Tabs ({len(tabs)}) ▾")
            button.setToolTip(f"Choose a tab · {current}")
            button.setAccessibleName(f"Choose from {len(tabs)} tabs. Current tab {current}")
            button.setVisible(len(tabs) > 1)

        # The engine may still be attaching pages. Resolve each tab by ID
        # after placement, including when a reordering retained the widget.
        def describe() -> None:
            if self._pane is pane:
                for index in range(pane.count()):
                    tab_id = tab_id_at(pane, index)
                    if tab_id is not None and tab_id in labels:
                        pane.setTabToolTip(index, labels[tab_id])
                        pane.tabBar().setAccessibleTabName(index, labels[tab_id])

        QTimer.singleShot(0, pane, describe)

    def _open(self) -> None:
        button, menu = self._button, self._menu
        if button is not None and menu is not None:
            menu.clear()
            menu.setToolTipsVisible(True)
            tabs = self._region.tabs
            for tab, label in zip(tabs, tab_choice_labels(tabs), strict=True):
                action = menu.addAction(label.replace("&", "&&"))
                action.setData(tab.id)
                action.setToolTip(label)
                action.setCheckable(True)
                if tab.id == self._region.selected:
                    action.setChecked(True)
            # Place the hidden menu first. On mixed-DPI desktops Qt can
            # otherwise clamp its height against the previous screen.
            anchor = button.mapToGlobal(QPoint(0, button.height()))
            menu.setScreen(QApplication.screenAt(anchor) or button.screen())
            menu.move(anchor)
            menu.popup(anchor)

    def _show_page(self, tab_id: TabId | None) -> None:
        pane = self._pane
        if pane is not None and tab_id is not None:
            for index in range(pane.count()):
                if tab_id_at(pane, index) == tab_id:
                    pane.setCurrentIndex(index)
                    return

    def _peek(self, action: QAction) -> None:
        self._show_page(TabId(action.data()))

    def _select(self, action: QAction) -> None:
        tab_id = TabId(action.data())
        if not isinstance(self._workbench.select(tab_id, from_region=self._region.id), Rejected):
            self._show_page(tab_id)

    def _restore(self) -> None:
        region = next((pane for pane in self._workbench.presentation.regions if pane.id == self._region.id), None)
        if region is not None:
            self._show_page(region.selected)
