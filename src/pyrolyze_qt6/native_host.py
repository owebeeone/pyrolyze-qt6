"""Native PySide6 host for generated PySide6 UI libraries."""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, ClassVar, Sequence, cast

from PySide6.QtCore import QObject, Qt, QThread, Signal, Slot
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget
from shiboken6 import isValid

from pyrolyze.api import ComponentMetadata, UIElement
from pyrolyze.backends.mountable_engine import MountedMountableNode
from pyrolyze.runtime import (
    AppContextStore,
    DirectRenderContext,
    RenderContext,
    dirtyof,
    is_direct_mode,
)
from pyrolyze_qt6.engine import MountedWidgetNode, PySide6WidgetEngine
from pyrolyze_qt6.generated_library import PySide6UiLibrary
from pyrolyze_qt6.windows import QtWindow, is_window_set


@dataclass(slots=True)
class NativePySide6Host:
    app: QApplication
    engine: PySide6WidgetEngine
    root_node: MountedWidgetNode | None = None
    root_widget: QWidget | None = None
    _shown: bool = False
    _root_is_empty: bool = False

    @property
    def windows(self) -> tuple[QWidget, ...]:
        if self.root_node is not None and is_window_set(self.root_node.widget):
            return cast(tuple[QWidget, ...], self.root_node.widget.windows)
        return (self.root_widget,) if self.root_widget is not None else ()

    def _sync_root_widget(self) -> None:
        assert self.root_node is not None
        self._root_is_empty = False
        previous_widget = self.root_widget
        mountable = self.root_node.widget
        self.root_widget = mountable if isinstance(mountable, QWidget) else None
        retained_window = isinstance(mountable, QtWindow) and mountable is previous_widget
        if self._shown and not retained_window:
            self.show()

    def _clear_application_root(self) -> None:
        self.root_node = None
        self.root_widget = None
        self._root_is_empty = True

    def show(self) -> None:
        if self._root_is_empty:
            self._shown = True
            return
        if self.root_node is not None and is_window_set(self.root_node.widget):
            self._shown = True
            self.root_node.widget.show()
            return
        widget = self.root_widget
        if widget is None:
            raise RuntimeError("native PySide6 host has no mounted root widget")
        self._shown = True
        if isinstance(widget, QtWindow):
            widget.present()
        else:
            widget.show()
        _show_attached_window_chrome(widget)

    def exec(self) -> int:
        self.show()
        return self.app.exec()

    def close(self) -> None:
        """Unmount the mounted tree, then close the root window if shown.

        ``on_unmount`` handlers run, parent first, while their widgets still
        exist. Handler errors are raised after the window is closed.
        """
        widget = self.root_widget
        root_node = self.root_node
        shown = self._shown
        self.root_node = None
        self.root_widget = None
        self._shown = False
        self._root_is_empty = False
        try:
            if root_node is not None:
                self.engine.unmount(root_node)
        finally:
            if shown and widget is not None and isValid(widget):
                if isinstance(widget, QtWindow):
                    widget.close_from_runtime()
                else:
                    widget.close()


def create_host() -> NativePySide6Host:
    app = QApplication.instance() or QApplication([])
    return NativePySide6Host(
        app=app,
        engine=PySide6WidgetEngine(PySide6UiLibrary.WIDGET_SPECS),
    )


def reconcile_window_content(
    host: NativePySide6Host,
    elements: Sequence[UIElement],
) -> MountedWidgetNode:
    if len(elements) != 1:
        raise ValueError(
            "pyrolyze_qt6.native_host requires exactly one root UIElement; "
            f"received {len(elements)}"
        )
    (element,) = elements
    if host.root_node is None:
        host.root_node = host.engine.mount(
            element,
            slot_id=element.slot_id,
            call_site_id=element.call_site_id,
        )
    else:
        host.engine.update(
            host.root_node,
            element,
            slot_id=element.slot_id,
            call_site_id=element.call_site_id,
        )
    host._sync_root_widget()
    return host.root_node


def _show_attached_window_chrome(widget: QWidget) -> None:
    if not isinstance(widget, QMainWindow):
        return
    menu_bar = widget.menuBar()
    if menu_bar is not None and not menu_bar.isNativeMenuBar():
        menu_bar.show()


_LOGGER = logging.getLogger(__name__)


def on_ui_thread() -> bool:
    """Return True when called on the ``QApplication`` (GUI) thread."""
    app = QApplication.instance()
    return app is not None and QThread.currentThread() is app.thread()


class QtUiPoster(QObject):
    """Runs callbacks on the GUI thread, whichever thread posts them.

    There is one poster per application, reached with :meth:`instance`.
    :meth:`post` is safe to call from any thread. Callbacks run on the GUI
    thread in posting order. A callback that raises is logged and dropped, so
    one failing callback does not stop later ones or the event loop.
    """

    _requested = Signal(object)

    _shared: ClassVar[QtUiPoster | None] = None
    _shared_lock: ClassVar[threading.Lock] = threading.Lock()

    def __init__(self, app: QApplication) -> None:
        super().__init__()
        self._app = app
        self._requested.connect(self._deliver, Qt.ConnectionType.QueuedConnection)
        self.moveToThread(app.thread())

    @classmethod
    def instance(cls) -> QtUiPoster:
        """Return the application's poster, creating it on first use.

        Raises ``RuntimeError`` when no ``QApplication`` exists yet.
        """
        app = QApplication.instance()
        if app is None:
            raise RuntimeError("create the QApplication before using QtUiPoster")
        with cls._shared_lock:
            shared = cls._shared
            if shared is None or not isValid(shared) or shared._app is not app:
                shared = cls(app)
                cls._shared = shared
            return shared

    def post(self, callback: Callable[[], None]) -> None:
        """Queue ``callback`` to run on the GUI thread. Safe from any thread."""
        self._requested.emit(callback)

    @Slot(object)
    def _deliver(self, callback: Callable[[], None]) -> None:
        try:
            callback()
        except Exception:
            _LOGGER.exception("QtUiPoster callback %r raised; dropping it", callback)


@dataclass(slots=True, eq=False)
class QtRoot:
    """One mounted root component: its host, render context and flushes.

    Flushes are delivered through the shared :class:`QtUiPoster` and each is
    followed by a reconcile of the native widget tree. :meth:`close` stops this
    root's flushes only; other callers' posts keep running.
    """

    host: NativePySide6Host
    context: RenderContext | DirectRenderContext
    poster: QtUiPoster
    closed: bool = False
    _allow_empty_root: bool = field(default=False, init=False)
    _flush_depth: int = field(default=0, init=False, repr=False)

    @property
    def _is_direct(self) -> bool:
        return isinstance(self.context, DirectRenderContext)

    @property
    def widget(self) -> QWidget | None:
        return self.host.root_widget

    @property
    def windows(self) -> tuple[QWidget, ...]:
        """Top-level native Qt windows owned by this PyRolyze root."""
        return self.host.windows

    def reconcile(self) -> None:
        if self._is_direct:
            return
        assert isinstance(self.context, RenderContext)
        elements = self.context.committed_ui()
        if self._allow_empty_root and not elements:
            previous = self.host.root_node
            if previous is not None:
                self.host._clear_application_root()
                self.host.engine.unmount(previous)
            return
        reconcile_window_content(self.host, elements)

    def post_flush(self, flush: Callable[[], None]) -> None:
        def run() -> None:
            if self.closed:
                return
            # Flushes nest when an effect pumps the Qt loop (a modal dialog,
            # for example); only the outermost one may retire the root.
            self._flush_depth += 1
            try:
                flush()
            finally:
                self._flush_depth -= 1
                if self.closed and self._flush_depth == 0:
                    # close() was called from inside this flush.
                    self._retire()
            if not self.closed and not self._is_direct:
                self.reconcile()

        self.poster.post(run)

    def close(self) -> None:
        """Retire the mounted tree, close app contexts and close the host.

        Unmounting runs every effect cleanup and ``use_unmount`` callback and
        drops every subscription. A render cannot be unmounted while it runs, so
        a ``close()`` called from inside one of this root's flushes (from an
        effect, for example) marks the root closed at once and retires it as
        soon as the outermost flush returns (flushes nest when an effect runs a
        nested event loop), before any reconcile. Calling it again does nothing.
        """
        if self.closed:
            return
        self.closed = True
        if self._flush_depth:
            return
        self._retire()

    def _retire(self) -> None:
        try:
            self.context.unmount()
        finally:
            if self._is_direct:
                # DirectRenderContext.unmount() owns native teardown; clear
                # host.root_node so host.close() only closes the window chrome.
                self.host.root_node = None
            try:
                self.context.close_app_contexts()
            finally:
                self.host.close()


def _configure_authored_mounts(store: AppContextStore, engine: Any) -> None:
    try:
        from pyrolyze.runtime.authored_mounts import AUTHORED_MOUNT_ENGINE, AUTHORED_MOUNT_ROOT_LIMIT
    except ModuleNotFoundError as error:
        if error.name != "pyrolyze.runtime.authored_mounts":
            raise
        return
    store.provide(AUTHORED_MOUNT_ENGINE, engine)
    store.provide(AUTHORED_MOUNT_ROOT_LIMIT, 1)


def mount_root(
    component: Any,
    *args: Any,
    configure_store: Callable[[AppContextStore], None] | None = None,
    host: NativePySide6Host | None = None,
    allow_empty_root: bool = False,
) -> QtRoot:
    """Mount ``component(*args)`` as a root in a native Qt host.

    The returned :class:`QtRoot` exposes the root ``widget`` and ``close()``.
    ``configure_store`` (if provided) is called on the ``AppContextStore``
    before the initial mount so callers can install sessions (such as GRIP).
    Set ``allow_empty_root=True`` to permit an empty render after the initial
    mount, so a later update can mount a new window. The QApplication's
    quit-on-last-window policy still applies.
    """
    meta = getattr(component, "_pyrolyze_meta", None)
    if not isinstance(meta, ComponentMetadata) or meta._func is None:
        raise RuntimeError(
            f"component {getattr(component, '__name__', repr(component))} "
            "was not compiled by PyRolyze"
        )
    # Resolve (and validate) the runtime mode before allocating a host.
    direct = is_direct_mode()
    empty_root_key = None
    if allow_empty_root:
        try:
            from pyrolyze.runtime.authored_mounts import ON_APPLICATION_ROOT_EMPTIED as empty_root_key
        except ImportError as error:
            raise RuntimeError("allow_empty_root requires a Pyrolyze runtime with empty root support") from error
    target_host = host if host is not None else create_host()
    store = AppContextStore(host_app=target_host.app)
    _configure_authored_mounts(store, target_host.engine._engine)
    if configure_store is not None:
        configure_store(store)
    from pyrolyze.motion import MOTION_POLICY, _validate_policy
    target_host.engine._engine.motion_policy = _validate_policy(store.get(MOTION_POLICY))
    if direct:
        def on_root_replaced(replaced: MountedMountableNode) -> None:
            if target_host.root_node is None:
                target_host.root_node = target_host.engine._to_widget_node(replaced)
            else:
                target_host.engine._sync_widget_node(target_host.root_node, replaced)
            target_host._sync_root_widget()

        context = DirectRenderContext(
            engine=target_host.engine._engine,
            app_context_store=store,
            on_root_replaced=on_root_replaced,
        )
        root = QtRoot(host=target_host, context=context, poster=QtUiPoster.instance())
        context.set_flush_poster(root.post_flush)
        # A native fault retires the context; close the root with it.
        context.set_on_retired(root.close)
        try:
            mounted = context.mount(component, *args)
            target_host.root_node = target_host.engine._to_widget_node(mounted)
            target_host._sync_root_widget()
            if empty_root_key is not None:
                store.provide(empty_root_key, target_host._clear_application_root)
        except BaseException:
            root.close()
            raise
        return root

    context_tx = RenderContext(app_context_store=store)
    root = QtRoot(host=target_host, context=context_tx, poster=QtUiPoster.instance())
    context_tx.set_flush_poster(root.post_flush)
    try:
        # The root's arguments never change after mounting. Mark them clean so a
        # re-render skips children whose inputs come only from those arguments;
        # an empty dirty state would treat every argument as changed.
        root_dirty_state = dirtyof(**{name: False for name in meta.param_names})
        context_tx.mount(lambda: meta._func(context_tx, root_dirty_state, *args))
        root.reconcile()
        if empty_root_key is not None:
            store.provide(empty_root_key, target_host._clear_application_root)
            root._allow_empty_root = True
    except BaseException:
        root.close()
        raise
    return root


__all__ = [
    "NativePySide6Host",
    "QtRoot",
    "QtUiPoster",
    "create_host",
    "mount_root",
    "on_ui_thread",
    "reconcile_window_content",
]
