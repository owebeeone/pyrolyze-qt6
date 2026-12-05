"""Release-readiness regressions for the PySide6 widget engine (lane L13)."""

from __future__ import annotations

import gc
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
)

from pyrolyze.api import MountDirective, MountSelector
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


# QT-4: remounts inside grid and form layouts.


def _grid_page(items: list[str]) -> E:
    label = MountSelector.named("widget")(row=0, column=0, rowSpan=1, columnSpan=1)
    cell = MountSelector.named("widget")(row=0, column=1, rowSpan=1, columnSpan=1)
    return E(
        kind="QWidget",
        props={},
        children=(
            E(
                kind="QGridLayout",
                props={},
                call_site_id=2,
                children=(
                    MountDirective(
                        selectors=(label,),
                        children=(E(kind="QLabel", props={"text": "label"}, call_site_id=4),),
                    ),
                    MountDirective(
                        selectors=(cell,),
                        children=(E(kind="QComboBox", props={"items": items}, call_site_id=5),),
                    ),
                ),
            ),
        ),
    )


def _form_page(items: list[str]) -> E:
    field = MountSelector.named("widget")(row=0, role=QFormLayout.ItemRole.FieldRole)
    label = MountSelector.named("widget")(row=0, role=QFormLayout.ItemRole.LabelRole)
    return E(
        kind="QWidget",
        props={},
        children=(
            E(
                kind="QFormLayout",
                props={},
                call_site_id=2,
                children=(
                    MountDirective(
                        selectors=(label,),
                        children=(E(kind="QLabel", props={"text": "label"}, call_site_id=4),),
                    ),
                    MountDirective(
                        selectors=(field,),
                        children=(E(kind="QComboBox", props={"items": items}, call_site_id=5),),
                    ),
                ),
            ),
        ),
    )


def _combo_items(combo: QComboBox) -> list[str]:
    return [combo.itemText(index) for index in range(combo.count())]


def test_combo_items_remount_in_grid_cell(engine: PySide6WidgetEngine) -> None:
    node = engine.mount(_grid_page(["a", "b"]), slot_id="G", call_site_id=1)
    engine.update(node, _grid_page(["x", "y", "z"]))
    _flush()

    layout = node.widget.layout()
    assert isinstance(layout, QGridLayout)
    combo = layout.itemAtPosition(0, 1).widget()
    assert isinstance(combo, QComboBox)
    assert _combo_items(combo) == ["x", "y", "z"]
    assert len(node.widget.findChildren(QComboBox)) == 1


def test_combo_items_remount_in_form_cell(engine: PySide6WidgetEngine) -> None:
    node = engine.mount(_form_page(["a", "b"]), slot_id="F", call_site_id=1)
    engine.update(node, _form_page(["x", "y", "z"]))
    _flush()

    layout = node.widget.layout()
    assert isinstance(layout, QFormLayout)
    combo = layout.itemAt(0, QFormLayout.ItemRole.FieldRole).widget()
    assert isinstance(combo, QComboBox)
    assert _combo_items(combo) == ["x", "y", "z"]
    assert len(node.widget.findChildren(QComboBox)) == 1


def test_combo_items_remount_keeps_box_layout_position(engine: PySide6WidgetEngine) -> None:
    def page(items: list[str]) -> E:
        return E(
            kind="QWidget",
            props={},
            children=(
                E(
                    kind="QVBoxLayout",
                    props={},
                    call_site_id=2,
                    children=(
                        E(kind="QLabel", props={"text": "first"}, call_site_id=4),
                        E(kind="QComboBox", props={"items": items}, call_site_id=5),
                        E(kind="QLabel", props={"text": "last"}, call_site_id=6),
                    ),
                ),
            ),
        )

    node = engine.mount(page(["a"]), slot_id="B", call_site_id=1)
    engine.update(node, page(["x", "y"]))
    _flush()

    layout = node.widget.layout()
    combo = layout.itemAt(1).widget()
    assert isinstance(combo, QComboBox)
    assert _combo_items(combo) == ["x", "y"]
    expected = (QLabel, QComboBox, QLabel)
    assert all(isinstance(layout.itemAt(index).widget(), kind) for index, kind in enumerate(expected))


# ENG-7 (Qt half): engine-initiated sets do not re-enter author handlers.


def test_programmatic_text_update_does_not_fire_text_changed(
    engine: PySide6WidgetEngine,
) -> None:
    calls: list[str] = []

    def line_edit(text: str) -> E:
        return E(kind="QLineEdit", props={"text": text, "on_textChanged": calls.append})

    node = engine.mount(line_edit("a"), slot_id="L", call_site_id=1)
    engine.update(node, line_edit("b"))

    assert node.widget.text() == "b"
    assert calls == []

    # A change the engine did not make still reaches the handler.
    node.widget.setText("typed")
    assert calls == ["typed"]


def test_programmatic_combo_index_update_does_not_fire_current_text_changed(
    engine: PySide6WidgetEngine,
) -> None:
    calls: list[str] = []

    def combo(index: int) -> E:
        return E(
            kind="QComboBox",
            props={
                "items": ["a", "b", "c"],
                "currentIndex": index,
                "on_currentTextChanged": calls.append,
            },
        )

    node = engine.mount(combo(0), slot_id="C", call_site_id=1)
    engine.update(node, combo(2))

    assert node.widget.currentText() == "c"
    assert calls == []

    node.widget.setCurrentIndex(1)
    assert calls == ["b"]
