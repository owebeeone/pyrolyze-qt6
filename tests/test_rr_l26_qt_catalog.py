"""Release-readiness regressions for the PySide6 catalog and ``QtUx`` (lane L26)."""

from __future__ import annotations

from collections.abc import Callable
import os
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from pyrolyze.api import UIElement as E
from pyrolyze_qt6.engine import PySide6WidgetEngine
from pyrolyze_qt6.generated_library import PySide6UiLibrary
from pyrolyze_qt6.unified import QtUx


@pytest.fixture(scope="module")
def app() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture
def engine(app: QApplication) -> PySide6WidgetEngine:
    return PySide6WidgetEngine(PySide6UiLibrary.WIDGET_SPECS)


# QT-1: method-backed props are declared and applied, one per catalog family.

_ALL_ABSTRACT_FAMILIES = {"PySide6.QtDesigner"}
_NON_WIDGET_KINDS = {"QVBoxLayout", "QGridLayout", "QAction"}


def _fixed_size(kind: str) -> tuple[str, dict[str, Any], Callable[[Any], Any], Any]:
    return (
        kind,
        {"fixed_size_width": 81, "fixed_size_height": 33},
        lambda widget: (widget.width(), widget.height(), widget.minimumSize().toTuple(), widget.maximumSize().toTuple()),
        (81, 33, (81, 33), (81, 33)),
    )


_METHOD_PROP_CASES: list[tuple[str, dict[str, Any], Callable[[Any], Any], Any]] = [
    (
        "QVBoxLayout",
        {"contents_margins_left": 1, "contents_margins_top": 2, "contents_margins_right": 3, "contents_margins_bottom": 4},
        lambda host: host.layout().getContentsMargins(),
        (1, 2, 3, 4),
    ),
    (
        "QGridLayout",
        {"column_stretch_column": 1, "column_stretch_stretch": 3},
        lambda host: host.layout().columnStretch(1),
        3,
    ),
    _fixed_size("QPushButton"),
    (
        "QPushButton",
        {"geometry_x": 5, "geometry_y": 6, "geometry_width": 70, "geometry_height": 20},
        lambda widget: widget.geometry().getRect(),
        (5, 6, 70, 20),
    ),
    ("QAction", {"separator": True}, lambda host: host.actions()[0].isSeparator(), True),
    _fixed_size("QChartView"),
    _fixed_size("QHelpSearchQueryWidget"),
    _fixed_size("QVideoWidget"),
    _fixed_size("QOpenGLWidget"),
    _fixed_size("QPdfView"),
    _fixed_size("QPrintPreviewWidget"),
    _fixed_size("QQuickWidget"),
    _fixed_size("QSvgWidget"),
    _fixed_size("QWebEngineView"),
]


def test_method_prop_cases_cover_every_instantiable_family() -> None:
    from pyrolyze_qt6._generated import index

    families = {entry.family for entry in index.ENTRIES.values()}
    covered = {index.ENTRIES[kind].family for kind, *_ in _METHOD_PROP_CASES}
    assert covered == families - _ALL_ABSTRACT_FAMILIES


def test_every_method_source_prop_has_a_spec() -> None:
    missing = [
        f"{kind}.{method_name}.{prop}"
        for kind, spec in PySide6UiLibrary.WIDGET_SPECS.items()
        for method_name, method in spec.methods.items()
        for prop in method.source_props
        if prop not in spec.props and prop not in spec.constructor_params
    ]
    assert missing == []


@pytest.mark.parametrize(
    ("kind", "props", "observe", "expected"),
    _METHOD_PROP_CASES,
    ids=[f"{case[0]}-{next(iter(case[1]))}" for case in _METHOD_PROP_CASES],
)
def test_method_backed_prop_applies(
    engine: PySide6WidgetEngine,
    kind: str,
    props: dict[str, Any],
    observe: Callable[[Any], Any],
    expected: Any,
) -> None:
    element = E(kind=kind, props=props)
    if kind in _NON_WIDGET_KINDS:
        # Layouts and actions mount under a host widget, which ``observe`` receives.
        element = E(kind="QWidget", props={}, children=(element,))
    node = engine.mount(element)
    assert observe(node.widget) == expected


def test_method_backed_prop_updates(engine: PySide6WidgetEngine) -> None:
    node = engine.mount(E(kind="QPushButton", props={"fixed_size_width": 80, "fixed_size_height": 30}))
    engine.update(node, E(kind="QPushButton", props={"fixed_size_width": 90, "fixed_size_height": 40}))
    assert (node.widget.width(), node.widget.height()) == (90, 40)


# QT-2: the value widgets behind QtUx deliver their events.

_EVENT_CASES: list[tuple[Callable[[], E], str, Callable[[Any], None], tuple[Any, ...]]] = [
    (lambda: QtUx().toggle(text="t"), "on_toggled", lambda w: w.click(), (True,)),
    (lambda: QtUx().toggle(text="t"), "on_clicked", lambda w: w.click(), ()),
    (lambda: QtUx().radio_button(text="r"), "on_toggled", lambda w: w.click(), (True,)),
    (lambda: QtUx().int_field(value=1), "on_valueChanged", lambda w: w.setValue(7), (7,)),
    (lambda: QtUx().float_field(value=1.0), "on_valueChanged", lambda w: w.setValue(2.5), (2.5,)),
    (lambda: QtUx().slider(value=1), "on_valueChanged", lambda w: w.setValue(30), (30,)),
    (lambda: QtUx().text_area(text="a"), "on_textChanged", lambda w: w.setPlainText("b"), ()),
    (lambda: QtUx().text_field(text="a"), "on_returnPressed", lambda w: w.returnPressed.emit(), ()),
    (
        lambda: QtUx().combo_box(items=("a", "b")),
        "on_currentIndexChanged",
        lambda w: w.setCurrentIndex(1),
        (1,),
    ),
    (lambda: QtUx().push_button(text="p"), "on_clicked", lambda w: w.click(), ()),
    (lambda: E(kind="QDial", props={}), "on_valueChanged", lambda w: w.setValue(5), (5,)),
    (lambda: E(kind="QGroupBox", props={"checkable": True}), "on_toggled", lambda w: w.setChecked(False), (False,)),
    (lambda: E(kind="QListWidget", props={}), "on_currentRowChanged", lambda w: (w.addItems(["x"]), w.setCurrentRow(0)), (0,)),
]


@pytest.mark.parametrize(
    ("build", "event", "trigger", "payload"),
    _EVENT_CASES,
    ids=[f"{index}-{case[1]}" for index, case in enumerate(_EVENT_CASES)],
)
def test_value_widget_events_fire(
    engine: PySide6WidgetEngine,
    build: Callable[[], E],
    event: str,
    trigger: Callable[[Any], None],
    payload: tuple[Any, ...],
) -> None:
    calls: list[tuple[Any, ...]] = []
    element = build()
    element = E(kind=element.kind, props={**element.props, event: lambda *args: calls.append(args)})
    node = engine.mount(element)
    trigger(node.widget)
    assert calls == [payload]


def test_tab_stack_current_changed_fires(engine: PySide6WidgetEngine) -> None:
    calls: list[tuple[Any, ...]] = []
    node = engine.mount(E(kind="QTabWidget", props={"on_currentChanged": lambda *args: calls.append(args)}))
    from PySide6.QtWidgets import QWidget

    node.widget.addTab(QWidget(), "a")
    node.widget.addTab(QWidget(), "b")
    node.widget.setCurrentIndex(1)
    assert calls[-1] == (1,)


def test_engine_value_writes_do_not_fire_value_events(engine: PySide6WidgetEngine) -> None:
    calls: list[tuple[Any, ...]] = []

    def toggle(checked: bool) -> E:
        return E(kind="QCheckBox", props={"checked": checked, "on_toggled": lambda *args: calls.append(args)})

    node = engine.mount(toggle(False))
    engine.update(node, toggle(True))
    assert node.widget.isChecked() and calls == []
    node.widget.click()
    assert calls == [(False,)]
