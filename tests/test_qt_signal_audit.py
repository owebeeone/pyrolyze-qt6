"""Every generated Qt event names a signal its widget class has.

This runs on the PySide6 floor leg of ``scripts/check_release.py`` too, so a
learning naming a signal newer than the floor fails here rather than at a
user's mount.
"""

from __future__ import annotations

import importlib
import os
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Signal
from shibokensupport.signature import get_signature

from pyrolyze.backends.model import UiEventSpec
from pyrolyze_qt6.generated_library import PySide6UiLibrary


def _import_type(qualified_name: str) -> type[Any]:
    module_name, _, type_name = qualified_name.rpartition(".")
    return getattr(importlib.import_module(module_name), type_name)


def _accessor_return_type(owner_type: type[Any], accessor_name: str) -> type[Any]:
    """The class a no-argument Qt accessor returns, read from its PySide6 signature."""
    signature = get_signature(getattr(owner_type, accessor_name))
    overloads = signature if isinstance(signature, list) else [signature]
    for overload in overloads:
        if len(overload.parameters) == 1 and isinstance(overload.return_annotation, type):
            return overload.return_annotation
    raise AssertionError(f"{owner_type.__name__}.{accessor_name} is not a no-argument accessor returning a class")


def _signal_owner_type(widget_type: type[Any], event: UiEventSpec) -> type[Any]:
    owner_type = widget_type
    for accessor_name in event.source_path:
        owner_type = _accessor_return_type(owner_type, accessor_name)
    return owner_type


_EVENTS: list[tuple[str, str, UiEventSpec]] = [
    (kind, spec.mounted_type_name, event)
    for kind, spec in PySide6UiLibrary.WIDGET_SPECS.items()
    for event in spec.events.values()
]


def test_catalog_has_events_on_owned_objects() -> None:
    assert any(event.source_path for _, _, event in _EVENTS)


@pytest.mark.parametrize(
    ("kind", "mounted_type_name", "event"),
    _EVENTS,
    ids=[f"{kind}.{event.name}" for kind, _, event in _EVENTS],
)
def test_event_names_a_signal_of_its_class(kind: str, mounted_type_name: str, event: UiEventSpec) -> None:
    owner_type = _signal_owner_type(_import_type(mounted_type_name), event)
    assert isinstance(getattr(owner_type, event.signal_name, None), Signal), (
        f"{kind}.{event.name}: {owner_type.__name__} has no signal {event.signal_name!r}"
    )
