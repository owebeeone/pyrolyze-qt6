"""PySide6 adapter over the generic spec-driven mountable engine."""

from __future__ import annotations

from collections import ChainMap
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Callable, Mapping

import shiboken6
from PySide6.QtCore import QEvent, QObject, QTimer
from PySide6.QtWidgets import QApplication, QBoxLayout, QLayout, QTextEdit, QWidget

from pyrolyze.api import MISSING, UIElement
from pyrolyze.backends.model import (
    AccessorKind,
    MountState,
    UiEventSpec,
    UiMethodSpec,
    UiPropSpec,
    UiWidgetSpec,
)
from pyrolyze.backends.mountable_engine import MountableEngine, MountedMountableNode, MountableNodeKey

from pyrolyze.motion import MotionPolicy, _Binding
from . import motion
from .box_layout import reconcile_box_layout_children
from .windows import WINDOW_SPECS, QtWindow, is_window_set

if TYPE_CHECKING:
    from pyrolyze.backends.windows import WindowSet


@dataclass(frozen=True, slots=True)
class WidgetNodeKey:
    slot_id: Any | None
    call_site_id: int | str | None
    kind: str


@dataclass(slots=True)
class MountedWidgetNode:
    key: WidgetNodeKey
    element: UIElement
    spec: UiWidgetSpec
    widget: QWidget | WindowSet
    effective_props: dict[str, Any] = field(default_factory=dict)
    _mountable_node: MountedMountableNode | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class _WidgetPlacement:
    parent_widget: QWidget | None
    layout: QLayout | None
    index: int | None


class _PySide6MountableEngine(MountableEngine):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # Mountables the engine is currently writing, by id, with nesting depth.
        self._engine_writes: dict[int, int] = {}
        self.motion_policy = MotionPolicy()

    def _mountable_type_for(self, spec: UiWidgetSpec) -> type[object]:
        base = super()._mountable_type_for(spec)
        if "motion" in spec.props and issubclass(base, QLayout):
            return motion.layout_type(base)
        return base

    def _apply_mount_props(self, mountable: object, spec: UiWidgetSpec,
                           effective_props: Mapping[str, Any]) -> None:
        if "motion" in spec.props and "motion" not in effective_props and isinstance(mountable, QObject):
            motion.bind(mountable, self.motion_policy, MISSING)
        super()._apply_mount_props(mountable, spec, effective_props)

    @staticmethod
    def _motion_props(node: MountedMountableNode, props: Mapping[str, Any]) -> Mapping[str, Any]:
        # Ordinary sparse properties retain previous writes. Motion omission
        # instead restores inheritance, including after leaving a scope.
        if "motion" in node.effective_props and props.get("motion", MISSING) is MISSING:
            return {**props, "motion": _Binding(MISSING)}
        return props

    def direct_patch_props(self, node: MountedMountableNode, kind: str,
                           next_props: Mapping[str, Any]) -> bool:
        return super().direct_patch_props(node, kind, self._motion_props(node, next_props))

    def _update_node(self, node: MountedMountableNode, element: UIElement, *,
                     slot_id: Any | None, call_site_id: int | str | None) -> MountedMountableNode:
        if node.spec.kind == element.kind:
            props = self._motion_props(node, element.props)
            if props is not element.props:
                element = replace(element, props=dict(props))
        return super()._update_node(node, element, slot_id=slot_id, call_site_id=call_site_id)

    def is_engine_write(self, mountable: object) -> bool:
        """Whether a signal from ``mountable`` was caused by an engine-initiated set."""
        return id(mountable) in self._engine_writes

    @contextmanager
    def _engine_write(self, mountable: object) -> Iterator[None]:
        key = id(mountable)
        self._engine_writes[key] = self._engine_writes.get(key, 0) + 1
        try:
            yield
        finally:
            depth = self._engine_writes[key] - 1
            if depth:
                self._engine_writes[key] = depth
            else:
                del self._engine_writes[key]

    def _apply_props(self, mountable: object, pending: list[tuple[UiPropSpec, Any]]) -> None:
        if isinstance(mountable, QObject):
            for prop, value in pending:
                if prop.name == "motion":
                    motion.bind(mountable, self.motion_policy, value)
            controller = motion._state(mountable)
            if controller is not None:
                pending = [(p, v) for p, v in pending if p.name != "motion"
                           and not (p.name == "palette" and controller.palette(v))]
        # Writing a value the widget already shows is not a no-op in Qt:
        # ``QLineEdit.setText`` moves the cursor to the end and clears undo.
        pending = [
            (prop, value)
            for prop, value in pending
            if not _user_property_already_holds(mountable, prop, value)
        ]
        with self._engine_write(mountable):
            super()._apply_props(mountable, pending)

    def _apply_method(self, mountable: object, method: UiMethodSpec, args: tuple[Any, ...]) -> None:
        with self._engine_write(mountable):
            super()._apply_method(mountable, method, args)

    def _dispose_deferred(self, mountables: list[object]) -> None:
        _dispose_qt_batch(mountables)

    def _dispose_node_subtree(self, node: MountedMountableNode) -> None:
        if self._deferred_disposals:
            super()._dispose_node_subtree(node)
            return
        with self.direct_defer_disposals():
            super()._dispose_node_subtree(node)

    def _apply_child_mount_states(
        self,
        parent: object,
        child_nodes: list[MountedMountableNode],
        mount_states: Mapping[tuple[object, ...], MountState],
        old_mount_states: Mapping[tuple[object, ...], MountState] | None,
    ) -> None:
        if isinstance(parent, QWidget):
            mount_states, old_mount_states = _release_replaced_widget_layout(
                parent, mount_states, old_mount_states
            )
        if not isinstance(parent, QBoxLayout):
            super()._apply_child_mount_states(parent, child_nodes, mount_states, old_mount_states)
            return
        previous = old_mount_states or {}
        shared_keys = {
            key for key, state in (*previous.items(), *mount_states.items())
            if state.mount_point.place_method_name in ("insertWidget", "insertLayout")
        }
        if not shared_keys:
            super()._apply_child_mount_states(parent, child_nodes, mount_states, old_mount_states)
            return
        shared_states = {key: state for key, state in mount_states.items() if key in shared_keys}
        reconcile_box_layout_children(parent, child_nodes, shared_states)
        super()._apply_child_mount_states(
            parent,
            child_nodes,
            {key: state for key, state in mount_states.items() if key not in shared_keys},
            {key: state for key, state in previous.items() if key not in shared_keys},
        )


class PySide6WidgetEngine:
    def __init__(self, widget_specs: Mapping[str, UiWidgetSpec]):
        self._engine = _PySide6MountableEngine(
            ChainMap(widget_specs, WINDOW_SPECS),
            read_current_prop_value=self._read_current_prop_value,
            connect_event_signal=self._connect_event_signal,
            capture_placement=_capture_widget_placement,
            restore_placement=_restore_widget_placement,
            dispose_mountable=_dispose_widget,
            is_value_prop=_is_user_property,
            after_event_dispatch=self._schedule_reassert,
        )
        self._widget_types = self._engine._mountable_types

    def mount(
        self,
        element: UIElement,
        *,
        slot_id: Any | None = None,
        call_site_id: int | str | None = None,
    ) -> MountedWidgetNode:
        self._ensure_app()
        mounted = self._engine.mount(element, slot_id=slot_id, call_site_id=call_site_id)
        return self._to_widget_node(mounted)

    def update(
        self,
        node: MountedWidgetNode,
        element: UIElement,
        *,
        slot_id: Any | None = None,
        call_site_id: int | str | None = None,
    ) -> MountedWidgetNode:
        self._ensure_app()
        if node._mountable_node is None:
            raise ValueError("MountedWidgetNode is missing its underlying mountable node")
        mounted = self._engine.update(
            node._mountable_node,
            element,
            slot_id=slot_id,
            call_site_id=call_site_id,
        )
        self._sync_widget_node(node, mounted)
        return node

    def unmount(self, node: MountedWidgetNode) -> None:
        """Run the subtree's ``on_unmount`` handlers, then dispose its widgets."""
        if node._mountable_node is None:
            raise ValueError("MountedWidgetNode is missing its underlying mountable node")
        self._engine.unmount(node._mountable_node)

    def _ensure_app(self) -> QApplication:
        return QApplication.instance() or QApplication([])

    def _to_widget_node(self, mounted: MountedMountableNode) -> MountedWidgetNode:
        widget = mounted.mountable
        if not isinstance(widget, QWidget) and not is_window_set(widget):
            raise TypeError(f"{type(widget).__name__} is not a QWidget or window root")
        return MountedWidgetNode(
            key=WidgetNodeKey(
                slot_id=mounted.key.slot_id,
                call_site_id=mounted.key.call_site_id,
                kind=mounted.key.kind,
            ),
            element=mounted.element,
            spec=mounted.spec,
            widget=widget,
            effective_props=dict(mounted.effective_props),
            _mountable_node=mounted,
        )

    def _sync_widget_node(
        self,
        node: MountedWidgetNode,
        mounted: MountedMountableNode,
    ) -> None:
        widget = mounted.mountable
        if not isinstance(widget, QWidget) and not is_window_set(widget):
            raise TypeError(f"{type(widget).__name__} is not a QWidget or window root")
        node.key = WidgetNodeKey(
            slot_id=mounted.key.slot_id,
            call_site_id=mounted.key.call_site_id,
            kind=mounted.key.kind,
        )
        node.element = mounted.element
        node.spec = mounted.spec
        node.widget = widget
        node.effective_props = dict(mounted.effective_props)
        node._mountable_node = mounted

    def _read_current_prop_value(
        self,
        mountable: object,
        spec: UiWidgetSpec,
        prop_name: str,
    ) -> Any:
        if not isinstance(mountable, QWidget):
            return MISSING
        prop = spec.props.get(prop_name)
        if prop is None or prop.getter_kind is None:
            return MISSING
        if prop.getter_kind is AccessorKind.QT_PROPERTY:
            try:
                return mountable.property(prop.name)
            except (RuntimeError, TypeError):
                # Some Qt meta-properties expose enum/flag types that PySide6
                # cannot convert through QObject.property(...). Treat them as
                # unreadable for retained backfill purposes.
                return MISSING
        if prop.getter_kind is AccessorKind.PYTHON_PROPERTY:
            return getattr(mountable, prop.getter_name or prop.name, MISSING)
        if prop.getter_kind is AccessorKind.METHOD:
            if prop.getter_name is None:
                return MISSING
            return getattr(mountable, prop.getter_name)()
        return MISSING

    def _schedule_reassert(self, mountable: object) -> None:
        # Not inside the handler: writing ``text`` back mid-edit would move the
        # cursor. A flush the handler posted is already queued on the same
        # poster, runs first, and leaves nothing to reassert.
        from .native_host import QtUiPoster  # native_host imports this module

        engine = self._engine

        def reassert() -> None:
            if isinstance(mountable, QObject) and not shiboken6.isValid(mountable):
                return
            engine.reassert_value_props(mountable)

        QtUiPoster.instance().post(reassert)

    def _connect_event_signal(
        self,
        mountable: object,
        event_spec: UiEventSpec,
        callback: Callable[..., None],
    ) -> None:
        engine = self._engine

        def dispatch_unless_engine_write(*args: Any) -> None:
            # A programmatic set (``text`` on a QLineEdit, say) emits the same
            # signal as user input; only the latter reaches the author's handler.
            # Other listeners on the signal are unaffected, unlike blockSignals.
            if engine.is_engine_write(mountable):
                return
            callback(*args)

        if not event_spec.source_path:
            _connectable_signal(mountable, event_spec.signal_name).connect(dispatch_unless_engine_write)
            return
        if not isinstance(mountable, QWidget):
            raise TypeError(f"{type(mountable).__name__} is not a QWidget")
        _OwnedSignalWatcher.for_widget(mountable).bind(
            _OwnedSignalBinding(
                widget=mountable,
                source_path=event_spec.source_path,
                signal_name=event_spec.signal_name,
                dispatch=dispatch_unless_engine_write,
            )
        )


_USER_PROPERTY_NAMES: dict[type, str | None] = {}

# Classes whose USER property getter does not return what the setter was given.
# ``QTextEdit.html`` reads back as a whole normalised document, so it would
# always look changed and every update would rewrite the document, resetting
# the cursor, undo history and scroll position.
_USER_PROPERTY_NOT_ROUND_TRIPPED: tuple[type, ...] = (QTextEdit,)


def _user_property_name(cls: type) -> str | None:
    """The name of ``cls``'s controlled Qt USER property, or None; cached per class."""
    try:
        return _USER_PROPERTY_NAMES[cls]
    except KeyError:
        pass
    meta_object = getattr(cls, "staticMetaObject", None)
    name: str | None = None
    if meta_object is not None and not issubclass(cls, _USER_PROPERTY_NOT_ROUND_TRIPPED):
        user_property = meta_object.userProperty()
        if user_property.isValid():
            name = user_property.name()
    _USER_PROPERTY_NAMES[cls] = name
    return name


def _is_user_property(mountable: object, _spec: UiWidgetSpec, prop: UiPropSpec) -> bool:
    """Only the class's Qt USER property (``checked``, ``text``, ``value``) is controlled."""
    return prop.name == _user_property_name(type(mountable))


def _user_property_already_holds(mountable: object, prop: UiPropSpec, value: Any) -> bool:
    if prop.getter_kind is not AccessorKind.QT_PROPERTY or not isinstance(mountable, QObject):
        return False
    if prop.name != _user_property_name(type(mountable)):
        return False
    try:
        live = mountable.property(prop.name)
    except (RuntimeError, TypeError):
        return False
    try:
        return type(live) is type(value) and bool(live == value)
    except Exception:
        return False


def _connectable_signal(owner: object, signal_name: str) -> Any:
    signal = getattr(owner, signal_name, None)
    if signal is None or not hasattr(signal, "connect"):
        raise AttributeError(f"{type(owner).__name__} has no connectable signal {signal_name!r}")
    return signal


def _walk_source_path(widget: QWidget, source_path: tuple[str, ...]) -> QObject | None:
    """Call each no-argument accessor in turn; ``None`` when one of them returns ``None``."""
    owner: object = widget
    for accessor_name in source_path:
        accessor = getattr(owner, accessor_name, None)
        if not callable(accessor):
            raise AttributeError(f"{type(owner).__name__} has no accessor {accessor_name!r}")
        owner = accessor()
        if owner is None:
            return None
    if not isinstance(owner, QObject):
        raise TypeError(f"{'.'.join(source_path)} returned {type(owner).__name__}, not a QObject")
    return owner


def _same_qobject(left: QObject | None, right: QObject | None) -> bool:
    if left is None or right is None:
        return left is right
    if not shiboken6.isValid(left) or not shiboken6.isValid(right):
        return False
    return shiboken6.getCppPointer(left)[0] == shiboken6.getCppPointer(right)[0]


@dataclass(slots=True, eq=False)
class _OwnedSignalBinding:
    """An event whose signal lives on an object the widget owns, such as its selection model.

    ``source`` is the object the dispatcher is connected to, ``None`` while the
    path resolves to nothing (a view without a model has no selection model).
    """

    widget: QWidget
    source_path: tuple[str, ...]
    signal_name: str
    dispatch: Callable[..., None]
    source: QObject | None = None

    def refresh(self) -> None:
        """Move the connection to whatever ``source_path`` resolves to now."""
        if not shiboken6.isValid(self.widget):
            return
        source = _walk_source_path(self.widget, self.source_path)
        if _same_qobject(source, self.source):
            return
        previous = self.source
        if previous is not None and shiboken6.isValid(previous):
            _connectable_signal(previous, self.signal_name).disconnect(self.dispatch)
        if source is not None:
            _connectable_signal(source, self.signal_name).connect(self.dispatch)
        self.source = source


class _OwnedSignalWatcher(QObject):
    """Keeps a widget's ``source_path`` events connected to the object the path names now.

    Qt has no signal for an owned object being replaced. A view replaces its
    selection model whenever its model is set, and creates the new one as its
    own child, so a child added to the widget schedules a refresh of its
    bindings for the next event-loop turn (at the child-added event the new
    object is not yet constructed nor installed). Signals the replaced owner
    emits before that turn are not delivered, and an owner installed without
    adding a child to the widget, such as ``setSelectionModel`` with a
    selection model parented elsewhere, is not followed.

    The watcher is a child of the widget, so it is deleted with it.
    """

    def __init__(self, widget: QWidget) -> None:
        super().__init__(widget)
        self._bindings: list[_OwnedSignalBinding] = []
        self._refresh_pending = False
        widget.installEventFilter(self)

    @classmethod
    def for_widget(cls, widget: QWidget) -> _OwnedSignalWatcher:
        for child in widget.children():
            if isinstance(child, cls):
                return child
        return cls(widget)

    def bind(self, binding: _OwnedSignalBinding) -> None:
        self._bindings.append(binding)
        binding.refresh()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802 (Qt API)
        if event.type() == QEvent.Type.ChildAdded and not self._refresh_pending:
            self._refresh_pending = True
            QTimer.singleShot(0, self, self._refresh)
        return False

    def _refresh(self) -> None:
        self._refresh_pending = False
        for binding in self._bindings:
            binding.refresh()


def _capture_widget_placement(widget: object) -> _WidgetPlacement:
    if not isinstance(widget, QWidget):
        return _WidgetPlacement(parent_widget=None, layout=None, index=None)
    parent_widget = widget.parentWidget()
    if parent_widget is None:
        return _WidgetPlacement(parent_widget=None, layout=None, index=None)
    layout = parent_widget.layout()
    if layout is None:
        return _WidgetPlacement(parent_widget=parent_widget, layout=None, index=None)
    for index in range(layout.count()):
        item = layout.itemAt(index)
        if item is not None and item.widget() is widget:
            return _WidgetPlacement(parent_widget=parent_widget, layout=layout, index=index)
    return _WidgetPlacement(parent_widget=parent_widget, layout=None, index=None)


def _restore_widget_placement(widget: object, placement: object | None) -> None:
    if not isinstance(widget, QWidget):
        return
    if not isinstance(placement, _WidgetPlacement):
        return
    if widget.parentWidget() is not None:
        return
    if placement.layout is not None:
        # Only box layouts can insert at an index. Grid, form and other layouts
        # place by cell, which the parent's mount-state pass restores.
        if isinstance(placement.layout, QBoxLayout) and placement.index is not None:
            placement.layout.insertWidget(placement.index, widget)
        return
    if placement.parent_widget is not None:
        widget.setParent(placement.parent_widget)


def _is_set_layout_state(state: MountState) -> bool:
    return state.mount_point.apply_method_name == "setLayout"


def _release_replaced_widget_layout(
    parent: QWidget,
    mount_states: Mapping[tuple[object, ...], MountState],
    old_mount_states: Mapping[tuple[object, ...], MountState] | None,
) -> tuple[
    Mapping[tuple[object, ...], MountState],
    Mapping[tuple[object, ...], MountState] | None,
]:
    """Uninstall an engine-installed layout that the next mount pass replaces or drops.

    ``QWidget.setLayout`` refuses a new layout while another one is installed and
    has no detach operation, so the previous layout is deleted immediately (its
    widgets stay parented to ``parent`` until their own nodes are disposed).
    Empty ``setLayout`` states are dropped because ``setLayout(None)`` is a no-op.
    """
    old_layouts = {
        id(reference.value)
        for state in (old_mount_states or {}).values()
        if _is_set_layout_state(state)
        for reference in state.objects
    }
    if not old_layouts:
        return mount_states, old_mount_states
    wanted = {
        id(reference.value)
        for state in mount_states.values()
        if _is_set_layout_state(state)
        for reference in state.objects
    }
    current = parent.layout()
    if current is not None and id(current) in old_layouts and id(current) not in wanted:
        motion.dispose(current)
        shiboken6.delete(current)
    return (
        {
            key: state
            for key, state in mount_states.items()
            if state.objects or not _is_set_layout_state(state)
        },
        {
            key: state
            for key, state in (old_mount_states or {}).items()
            if key in mount_states or not _is_set_layout_state(state)
        },
    )


def _dispose_qt_batch(mountables: Sequence[object]) -> None:
    """Dispose a batch of Qt objects in O(N) without O(N^2) per-child setParent(None)."""
    disposing_ids = {id(m) for m in mountables if isinstance(m, QObject) and shiboken6.isValid(m)}
    if not disposing_ids:
        return

    def _has_disposing_ancestor(obj: QObject) -> bool:
        parent = obj.parent()
        while parent is not None and shiboken6.isValid(parent):
            if id(parent) in disposing_ids:
                return True
            parent = parent.parent()
        if isinstance(obj, QLayout):
            pw = obj.parentWidget()
            while pw is not None and shiboken6.isValid(pw):
                if id(pw) in disposing_ids:
                    return True
                pw = pw.parent()
        return False

    for mountable in mountables:
        if not isinstance(mountable, QObject) or not shiboken6.isValid(mountable):
            continue
        motion.dispose(mountable)
        if _has_disposing_ancestor(mountable):
            continue
        _dispose_widget(mountable)


def _dispose_widget(mountable: object) -> None:
    if not isinstance(mountable, QObject) or not shiboken6.isValid(mountable):
        return
    motion.dispose(mountable)
    if isinstance(mountable, QtWindow):
        mountable.close_from_runtime()
    if isinstance(mountable, QWidget):
        mountable.hide()
        mountable.setParent(None)
    elif isinstance(mountable, QLayout):
        # A layout does not own the widgets it arranges (their parent is the
        # host widget). Children of a remounted layout node are not disposed
        # node by node, so release whatever the layout still holds.
        while mountable.count():
            item = mountable.takeAt(mountable.count() - 1)
            if item is None:
                break
            child = item.widget() or item.layout()
            if child is not None:
                _dispose_widget(child)
    mountable.deleteLater()


__all__ = ["MountedWidgetNode", "PySide6WidgetEngine", "WidgetNodeKey"]
