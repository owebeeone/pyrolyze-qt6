"""Release-readiness regressions for the PySide6 widget engine (lane L13)."""

from __future__ import annotations

import gc
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QVBoxLayout

from pyrolyze.api import UIElement as E
from pyrolyze_qt6.engine import PySide6WidgetEngine
from pyrolyze_qt6.generated_library import PySide6UiLibrary


@pytest.fixture(scope="module")
def app() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture
def engine(app: QApplication) -> PySide6WidgetEngine:
    return PySide6WidgetEngine(PySide6UiLibrary.WIDGET_SPECS)


def _flush() -> None:
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    gc.collect()


# QT-3: non-QWidget mountables are disposed.


def _page(layout_kind: str, call_site_id: int, text: str) -> E:
    return E(
        kind="QWidget",
        props={},
        children=(
            E(
                kind=layout_kind,
                props={},
                call_site_id=call_site_id,
                children=(E(kind="QLabel", props={"text": text}, call_site_id=9),),
            ),
        ),
    )


@pytest.mark.parametrize("same_call_site", [False, True])
def test_layout_kind_swap_installs_the_new_layout(
    engine: PySide6WidgetEngine, same_call_site: bool
) -> None:
    node = engine.mount(_page("QVBoxLayout", 2, "one"), slot_id="C", call_site_id=1)
    old_layout = node.widget.layout()
    assert isinstance(old_layout, QVBoxLayout)

    engine.update(node, _page("QHBoxLayout", 2 if same_call_site else 3, "two"))
    _flush()

    layout = node.widget.layout()
    assert isinstance(layout, QHBoxLayout)
    assert layout.count() == 1
    assert [label.text() for label in node.widget.findChildren(QLabel)] == ["two"]
    assert not shiboken6.isValid(old_layout)


def test_removed_layout_child_is_uninstalled(engine: PySide6WidgetEngine) -> None:
    node = engine.mount(_page("QVBoxLayout", 2, "one"), slot_id="C", call_site_id=1)
    engine.update(node, E(kind="QWidget", props={}, children=()))
    _flush()

    assert node.widget.layout() is None
    assert node.widget.findChildren(QLabel) == []


def _menu(action_count: int) -> E:
    return E(
        kind="QMenu",
        props={},
        children=tuple(
            E(kind="QAction", props={"text": f"action {index}"}, call_site_id=10 + index)
            for index in range(action_count)
        ),
    )


def test_dynamic_menu_actions_do_not_leak(engine: PySide6WidgetEngine) -> None:
    node = engine.mount(_menu(0), slot_id="M", call_site_id=1)
    created = []
    for _ in range(50):
        engine.update(node, _menu(3))
        created.extend(node.widget.actions())
        engine.update(node, _menu(0))
    _flush()

    assert len(created) == 150
    assert sum(shiboken6.isValid(action) for action in created) == 0
    assert node.widget.actions() == []
