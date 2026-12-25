"""Native Qt behavior for the portable PyRolyze window declarations."""

from __future__ import annotations

import sys
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, TypeGuard

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent, QIcon, QPixmap, QWindow
from PySide6.QtWidgets import QMainWindow, QWidget

from pyrolyze.backends.model import UiWidgetSpec

if TYPE_CHECKING:
    from pyrolyze.backends.windows import WindowIconImages


class QtWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self._owned_windows: tuple[QtWindow, ...] = ()
        self._on_close_requested: Callable[[], None] | None = None
        self._center_on_show = False
        self._close_request_pending = False
        self._closing_from_runtime = False
        self._icon_node: WindowIconImages | None = None
        self._own_icon: QIcon | None = None
        self._inherited_icon = QIcon()

    if sys.platform == "win32":
        # Match the Qt window flags so floating and main windows share the
        # same behaviour, while native captions keep standard activation.
        def nativeEvent(self, event_type, message):
            if event_type == b"windows_generic_MSG" and hasattr(Qt, "ExpandedClientAreaHint"):
                import ctypes as c
                from ctypes import wintypes as wt

                msg = wt.MSG.from_address(int(message))
                if msg.message not in (0x0083, 0x0086) or not self.windowFlags() & Qt.ExpandedClientAreaHint:
                    return super().nativeEvent(event_type, message)
                if msg.message == 0x0086:  # WM_NCACTIVATE
                    # Accept activation/deactivation without letting DefWindowProc
                    # paint a second caption over Qt's expanded client area.
                    return True, 1
                if msg.message == 0x0083 and msg.wParam:  # WM_NCCALCSIZE
                    user = c.windll.user32
                    hwnd = wt.HWND(msg.hWnd)
                    if not user.IsZoomed(hwnd) and not self.isFullScreen():
                        dpi = user.GetDpiForWindow(hwnd)
                        if dpi:
                            metric = user.GetSystemMetricsForDpi
                            # Leave the invisible sizing margin outside the client.
                            # The visible seam is one physical pixel at any scale.
                            padding = metric(92, dpi)  # SM_CXPADDEDBORDER
                            dx = max(0, metric(32, dpi) + padding - 1)
                            dy = max(0, metric(33, dpi) + padding - 1)
                            rect = wt.RECT.from_address(msg.lParam)
                            rect.left += dx
                            rect.right -= dx
                            rect.bottom -= dy
                            return True, 0
            return super().nativeEvent(event_type, message)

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

    def sync_icon(self, icons: Sequence[WindowIconImages]) -> None:
        self._icon_node = icons[0] if icons else None
        self._own_icon = _load_icon(icons[0].images) if icons else None
        self._show_icon()

    def detach_icon(self, icon: WindowIconImages) -> None:
        if self._icon_node is icon:
            self.sync_icon(())

    def _inherit_icon(self, icon: QIcon) -> None:
        self._inherited_icon = icon
        self._show_icon()

    def _show_icon(self) -> None:
        icon = self._inherited_icon if self._own_icon is None else self._own_icon
        self.setWindowIcon(icon)
        # Owned windows are not Qt children, so Qt does not pass the icon on.
        for window in self._owned_windows:
            window._inherit_icon(icon)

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
                window._inherit_icon(self.windowIcon())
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


def _load_icon(images: Sequence[str]) -> QIcon:
    icon = QIcon()
    for path in images:
        pixmap = QPixmap(path)
        if pixmap.isNull():
            raise ValueError(f"window icon is not a readable image: {path}")
        icon.addPixmap(pixmap)
    return icon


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
