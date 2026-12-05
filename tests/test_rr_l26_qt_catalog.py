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
