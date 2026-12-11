"""Native Qt behavior for the portable PyRolyze window declarations."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import TypeGuard

from PySide6.QtGui import QCloseEvent, QWindow
from PySide6.QtWidgets import QMainWindow, QWidget

from pyrolyze.backends.model import UiWidgetSpec


class QtWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self._owned_windows: tuple[QtWindow, ...] = ()
        self._on_close_requested: Callable[[], None] | None = None
        self._center_on_show = False
        self._close_request_pending = False
        self._closing_from_runtime = False

    def present(self) -> None:
        if self._center_on_show:
            self._center_on_screen()
            self._center_on_show = False
        self.show()
        for window in self._owned_windows:
            window.present()

    def set_title(self, title: str) -> None:
        self.setWindowTitle(title)

    def set_width(self, width: int) -> None:
        self.resize(width, self.height())

    def set_height(self, height: int) -> None:
        self.resize(self.width(), height)

    def set_min_width(self, width: int) -> None:
        self.setMinimumWidth(width)

    def set_min_height(self, height: int) -> None:
        self.setMinimumHeight(height)

    def set_center(self, center: bool) -> None:
        if center and self.isVisible():
            self._center_on_screen()
        else:
            self._center_on_show = center

    def _center_on_screen(self) -> None:
        # Resolve the content minimum before using the frame dimensions.
        self.ensurePolished()
        layout = self.layout()
        if layout is not None:
            layout.activate()
        handle = self._native_window()
        screen = handle.screen()
        if screen is not None:
            frame = self.frameGeometry()
            frame.moveCenter(screen.availableGeometry().center())
            self.move(frame.topLeft())

    def set_on_close_requested(self, callback: Callable[[], None] | None) -> None:
        self._on_close_requested = callback

    def sync_content(self, children: Sequence[QWidget]) -> None:
        child = children[0] if children else None
        previous = self.centralWidget()
        if previous is child:
            return
        if previous is not None:
            self.detach_content(previous)
        if child is not None:
            self.setCentralWidget(child)

    def detach_content(self, child: QWidget) -> None:
        if self.centralWidget() is child:
            self.takeCentralWidget()
            child.hide()

    def sync_windows(self, windows: Sequence["QtWindow"]) -> None:
        previous = self._owned_windows
        self._owned_windows = tuple(windows)
        for window in previous:
            if window not in self._owned_windows:
                handle = window.windowHandle()
                if handle is not None and handle.transientParent() is self.windowHandle():
                    handle.setTransientParent(None)
        for window in self._owned_windows:
            if window not in previous:
                window._native_window().setTransientParent(self._native_window())
                if self.isVisible():
                    window.present()

    def _native_window(self) -> QWindow:
        self.winId()
        handle = self.windowHandle()
        assert handle is not None
        return handle

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._closing_from_runtime or self._on_close_requested is None:
            super().closeEvent(event)
            if event.isAccepted():
                for window in self._owned_windows:
                    window.close_from_runtime()
            return

        event.ignore()
        if not self._close_request_pending:
            from .native_host import QtUiPoster

            self._close_request_pending = True
            QtUiPoster.instance().post(self._deliver_close_request)

    def _deliver_close_request(self) -> None:
        if self._close_request_pending:
            self._close_request_pending = False
            callback = self._on_close_requested
            if callback is not None:
                callback()

    def close_from_runtime(self) -> None:
        self._close_request_pending = False
        self._closing_from_runtime = True
        try:
            self.close()
        finally:
            self._closing_from_runtime = False


try:
    from pyrolyze.backends.windows import WindowSet, make_window_specs
except ModuleNotFoundError as error:
    if error.name != "pyrolyze.backends.windows":
        raise
    # Older supported Pyrolyze releases still provide the single-window host.
    WINDOW_SPECS: dict[str, UiWidgetSpec] = {}
    _WINDOW_SET_TYPES: tuple[type[WindowSet], ...] = ()
else:
    WINDOW_SPECS = make_window_specs(QtWindow, QWidget)
    _WINDOW_SET_TYPES = (WindowSet,)


def is_window_set(mountable: object) -> TypeGuard[WindowSet]:
    return isinstance(mountable, _WINDOW_SET_TYPES)
