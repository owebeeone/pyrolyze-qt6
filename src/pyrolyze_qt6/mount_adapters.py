"""Mounted-type adapters that give Qt containers child-based mount operations.

The mount engine places ordered children with ``append(child)``,
``place(index, child)`` and ``detach(child)``. ``QTabWidget`` needs a label to
add a page and removes pages by index, and ``QToolBar`` and ``QSplitter`` have
no ``removeWidget``. ``QComboBox`` gets its options from a method, which the
engine applies after ``currentIndex``. The learnings name these subclasses as the mounted type
(``mounted_type_name``) so the generated catalog can declare tab, toolbar and
splitter child mounts. Each adapter keeps the Qt overloads working, so code
holding the widget can still call the toolkit API directly.
"""

from __future__ import annotations

from typing import Any

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QComboBox, QSplitter, QTabWidget, QToolBar, QWidget


class QTabWidgetMount(QTabWidget):
    """``QTabWidget`` whose pages can be added, inserted and removed by widget.

    A page added without a label takes its tab text from the page's
    ``windowTitle`` and follows later title changes.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._titled_pages: dict[int, QWidget] = {}

    def addTab(self, widget: QWidget, label: Any = None, *rest: Any) -> int:  # noqa: N802 (Qt API)
        return self.insertTab(-1, widget, label, *rest)

    def insertTab(self, index: int, widget: QWidget, label: Any = None, *rest: Any) -> int:  # noqa: N802 (Qt API)
        if label is None and not rest:
            index = super().insertTab(index, widget, widget.windowTitle())
            self._follow_title(widget)
            return index
        return super().insertTab(index, widget, label, *rest)

    def removeTab(self, page: QWidget | int) -> None:  # noqa: N802 (Qt API)
        if isinstance(page, QWidget):
            index = self.indexOf(page)
            if index < 0:
                return
            self._unfollow_title(page)
            super().removeTab(index)
            return
        widget = self.widget(page)
        if widget is not None:
            self._unfollow_title(widget)
        super().removeTab(page)

    def _follow_title(self, widget: QWidget) -> None:
        if id(widget) in self._titled_pages:
            return
        self._titled_pages[id(widget)] = widget
        widget.windowTitleChanged.connect(self._page_title_changed)

    def _unfollow_title(self, widget: QWidget) -> None:
        if self._titled_pages.pop(id(widget), None) is not None:
            widget.windowTitleChanged.disconnect(self._page_title_changed)

    def _page_title_changed(self, title: str) -> None:
        sender = self.sender()
        if isinstance(sender, QWidget):
            index = self.indexOf(sender)
            if index >= 0:
                self.setTabText(index, title)


class QToolBarMount(QToolBar):
    """``QToolBar`` that can remove a widget it was given by ``addWidget``.

    Removing a widget's action hides the widget explicitly, so a widget the
    engine moves (removed, then added again) is shown again when re-added.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._removed_widgets: dict[int, QWidget] = {}

    def addWidget(self, widget: QWidget) -> Any:  # noqa: N802 (Qt API)
        action = super().addWidget(widget)
        if self._removed_widgets.pop(id(widget), None) is not None:
            widget.show()
        return action

    def insertWidget(self, before: QAction, widget: QWidget) -> Any:  # noqa: N802 (Qt API)
        action = super().insertWidget(before, widget)
        if self._removed_widgets.pop(id(widget), None) is not None:
            widget.show()
        return action

    def removeWidget(self, widget: QWidget) -> None:  # noqa: N802 (Qt API naming)
        for action in self.actions():
            if self.widgetForAction(action) is widget:
                self.removeAction(action)
                # The widget stays alive for the engine, which owns its disposal.
                widget.setParent(None)
                self._removed_widgets[id(widget)] = widget
                return


class QSplitterMount(QSplitter):
    """``QSplitter`` with per-child stretch settings and removal by widget."""

    def addWidget(self, widget: QWidget, *, stretch: int | None = None) -> None:  # noqa: N802 (Qt API)
        super().addWidget(widget)
        if stretch is not None:
            self.setStretchFactor(self.indexOf(widget), stretch)

    def insertWidget(  # noqa: N802 (Qt API)
        self, index: int, widget: QWidget, *, stretch: int | None = None,
    ) -> None:
        super().insertWidget(index, widget)
        if stretch is not None:
            self.setStretchFactor(self.indexOf(widget), stretch)

    def removeWidget(self, widget: QWidget) -> None:  # noqa: N802 (Qt API naming)
        if self.indexOf(widget) < 0:
            return
        # Reparenting hides the widget without an explicit hide, so a later
        # insertWidget shows it again.
        widget.setParent(None)


class QComboBoxMount(QComboBox):
    """``QComboBox`` that keeps a ``currentIndex`` set before its options exist.

    The engine applies props before methods, so ``currentIndex`` reaches an
    empty combo box ahead of ``addItems``. The index is held and applied once
    the options are added.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pending = kwargs.pop("currentIndex", None)
        super().__init__(*args, **kwargs)
        self._pending_index: int | None = None
        if pending is not None:
            self.setProperty("currentIndex", pending)

    def setProperty(self, name: Any, value: Any) -> bool:  # noqa: N802 (Qt API)
        if name == "currentIndex":
            if isinstance(value, int) and value >= self.count():
                self._pending_index = value
                return True
            self._pending_index = None
        return super().setProperty(name, value)

    def addItems(self, texts: Any) -> None:  # noqa: N802 (Qt API)
        super().addItems(texts)
        pending = self._pending_index
        if pending is not None and pending < self.count():
            self._pending_index = None
            self.setCurrentIndex(pending)


__all__ = ["QComboBoxMount", "QSplitterMount", "QTabWidgetMount", "QToolBarMount"]
