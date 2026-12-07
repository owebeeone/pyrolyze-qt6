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
    try:
        node = engine.mount(element)
    except ImportError as exc:
        # An optional Qt module whose system libraries are absent, such as
        # QtMultimediaWidgets without libva on a headless Linux runner.
        if "shared object" not in str(exc) and "DLL load failed" not in str(exc):
            raise
        pytest.skip(f"{kind} needs a system library that is not installed: {exc}")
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


# QT-5: QtUx value ranges, combo order, tabs, toolbar and splitter children.


def test_int_and_float_fields_set_range_before_value(engine: PySide6WidgetEngine) -> None:
    ux = QtUx()
    assert engine.mount(ux.int_field(value=500, max_value=1000)).widget.value() == 500
    assert engine.mount(ux.float_field(value=150.0, max_value=200.0)).widget.value() == 150.0
    wide = engine.mount(ux.int_field(value=-70000))
    assert wide.widget.value() == -70000
    assert engine.mount(ux.float_field(value=1.0e6)).widget.value() == 1.0e6
    engine.update(wide, ux.int_field(value=5000, min_value=0, max_value=10000))
    assert (wide.widget.minimum(), wide.widget.maximum(), wide.widget.value()) == (0, 10000, 5000)


def test_slider_range_before_value(engine: PySide6WidgetEngine) -> None:
    node = engine.mount(QtUx().slider(value=150, max_value=200))
    assert node.widget.value() == 150
    engine.update(node, QtUx().slider(value=350, max_value=400))
    assert (node.widget.maximum(), node.widget.value()) == (400, 350)


def test_combo_box_applies_items_before_current_index(engine: PySide6WidgetEngine) -> None:
    ux = QtUx()
    node = engine.mount(ux.combo_box(items=("a", "b", "c"), current_index=2))
    assert node.widget.currentIndex() == 2
    engine.update(node, ux.combo_box(items=("a", "b", "c"), current_index=1))
    assert node.widget.currentIndex() == 1
    engine.update(node, ux.combo_box(items=("x", "y", "z", "w"), current_index=3))
    assert (node.widget.count(), node.widget.currentText()) == (4, "w")


def _page(title: str) -> E:
    return E(kind="QWidget", props={"windowTitle": title}, call_site_id=f"page-{title}")


def _button(text: str) -> E:
    return E(kind="QPushButton", props={"text": text}, call_site_id=f"button-{text}")


def test_tab_stack_children_mount_as_tabs(engine: PySide6WidgetEngine) -> None:
    def tabs(*titles: str) -> E:
        return E(kind="QTabWidget", props=QtUx().tab_stack().props, children=tuple(_page(t) for t in titles))

    node = engine.mount(tabs("A", "B", "C"))
    titles = lambda: [node.widget.tabText(i) for i in range(node.widget.count())]  # noqa: E731
    assert titles() == ["A", "B", "C"]
    assert node.widget.cornerWidget() is None
    engine.update(node, tabs("C", "A"))
    assert titles() == ["C", "A"]
    engine.update(node, E(kind="QTabWidget", props={}, children=(_page("C"), E(
        kind="QWidget", props={"windowTitle": "A2"}, call_site_id="page-A"))))
    assert titles() == ["C", "A2"]


def test_tab_widget_keeps_index_based_qt_api(app: QApplication) -> None:
    from PySide6.QtWidgets import QWidget

    from pyrolyze_qt6.mount_adapters import QTabWidgetMount

    tabs = QTabWidgetMount()
    first, second = QWidget(), QWidget()
    tabs.addTab(first, "one")
    tabs.insertTab(0, second, "zero")
    tabs.removeTab(0)
    assert [tabs.tabText(i) for i in range(tabs.count())] == ["one"]
    first.setWindowTitle("ignored")
    assert tabs.tabText(0) == "one"


def test_tool_bar_children_mount_and_reorder(engine: PySide6WidgetEngine) -> None:
    def toolbar(*texts: str) -> E:
        return E(kind="QToolBar", props=QtUx().tool_bar(title="t").props, children=tuple(_button(t) for t in texts))

    node = engine.mount(toolbar("a", "b", "c"))
    labels = lambda: [node.widget.widgetForAction(a).text() for a in node.widget.actions()]  # noqa: E731
    assert labels() == ["a", "b", "c"]
    engine.update(node, toolbar("c", "a"))
    assert labels() == ["c", "a"]
    assert all(not node.widget.widgetForAction(a).isHidden() for a in node.widget.actions())


def test_splitter_children_mount_and_reorder(engine: PySide6WidgetEngine) -> None:
    def splitter(*texts: str) -> E:
        return E(kind="QSplitter", props={}, children=tuple(_button(t) for t in texts))

    node = engine.mount(splitter("1", "2", "3"))
    texts = lambda: [  # noqa: E731
        node.widget.widget(i).text() for i in range(node.widget.count()) if node.widget.widget(i).parent() is node.widget
    ]
    assert texts() == ["1", "2", "3"]
    engine.update(node, splitter("3", "1"))
    assert texts() == ["3", "1"]
    assert all(not node.widget.widget(i).isHidden() for i in range(node.widget.count()))


SPLITTER_STRETCH_SOURCE = """
#@pyrolyze
from pyrolyze.api import keyed, mount, pyrolyze, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as UI


@pyrolyze
def weighted_splitter() -> None:
    first_stretch, set_first_stretch = use_state(1)
    reordered, set_reordered = use_state(False)
    names = ("second", "first") if reordered else ("first", "second")

    with UI.CQSplitter():
        UI.CQWidget(objectName="gutter")
        for name in keyed(names, key=lambda name: name):
            with mount(UI.mounts.widget(stretch=first_stretch if name == "first" else 2)):
                if name == "first":
                    UI.CQPushButton(
                        "Reset stretch",
                        objectName=name,
                        on_clicked=lambda: set_first_stretch(0),
                    )
                else:
                    UI.CQPushButton(
                        "Reorder",
                        objectName=name,
                        on_clicked=lambda: set_reordered(True),
                    )
"""


def test_splitter_stretch_updates_and_follows_retained_children(app: QApplication) -> None:
    from PySide6.QtWidgets import QPushButton, QSplitter, QWidget

    from pyrolyze.compiler import load_transformed_namespace
    from pyrolyze_qt6.native_host import mount_root

    component = load_transformed_namespace(
        SPLITTER_STRETCH_SOURCE,
        module_name="tests.splitter_stretch",
        filename="tests/splitter_stretch.py",
    )["weighted_splitter"]
    root = mount_root(component)
    try:
        splitter = root.widget
        assert isinstance(splitter, QSplitter)

        def assert_children(*children: QWidget) -> None:
            assert splitter.count() == len(children)
            for index, child in enumerate(children):
                assert splitter.widget(index) is child

        def stretch(widget: QWidget) -> tuple[int, int]:
            policy = widget.sizePolicy()
            return policy.horizontalStretch(), policy.verticalStretch()

        assert splitter.count() == 3
        gutter, first, second = (splitter.widget(index) for index in range(3))
        assert [child.objectName() for child in (gutter, first, second)] == [
            "gutter", "first", "second",
        ]
        assert isinstance(first, QPushButton)
        assert isinstance(second, QPushButton)
        assert (stretch(gutter), stretch(first), stretch(second)) == ((0, 0), (1, 1), (2, 2))

        gutter_policy = gutter.sizePolicy()
        gutter_policy.setHorizontalStretch(5)
        gutter_policy.setVerticalStretch(6)
        gutter.setSizePolicy(gutter_policy)

        first.click()
        _turn_event_loop(app)
        assert_children(gutter, first, second)
        assert (stretch(gutter), stretch(first), stretch(second)) == ((5, 6), (0, 0), (2, 2))

        second.click()
        _turn_event_loop(app)
        assert_children(gutter, second, first)
        assert (stretch(gutter), stretch(second), stretch(first)) == ((5, 6), (2, 2), (0, 0))
    finally:
        root.close()


def test_box_layout_children_keep_their_own_stretch(engine: PySide6WidgetEngine) -> None:
    from pyrolyze.api import MountDirective, MountSelector

    def placed(text: str, stretch: int) -> MountDirective:
        return MountDirective(
            selectors=(MountSelector.named("widget")(stretch=stretch),),
            children=(_button(text),),
        )

    node = engine.mount(E(kind="QWidget", props={}, children=(
        E(kind="QVBoxLayout", props={}, call_site_id="box", children=(placed("a", 1), placed("b", 3))),
    )))
    layout = node.widget.layout()
    assert [layout.stretch(i) for i in range(layout.count())] == [1, 3]


# Slice 5: every generated widget accepts on_mount and on_unmount.


def test_every_generated_widget_accepts_lifecycle_handlers() -> None:
    missing = [kind for kind, spec in PySide6UiLibrary.WIDGET_SPECS.items() if spec.lifecycle is None]
    assert missing == []


def test_lifecycle_handlers_receive_the_mounted_widget(engine: PySide6WidgetEngine) -> None:
    calls: list[tuple[str, Any]] = []

    def host(*children: E) -> E:
        return E(kind="QSplitter", props={}, children=children)

    button = E(
        kind="QPushButton",
        props={
            "text": "b",
            "on_mount": lambda widget: calls.append(("mount", widget)),
            "on_unmount": lambda widget: calls.append(("unmount", widget)),
        },
        call_site_id="button",
    )
    node = engine.mount(host(button))
    assert len(calls) == 1
    phase, widget = calls[0]
    assert phase == "mount" and widget.text() == "b" and widget.parentWidget() is node.widget
    engine.update(node, host(button))
    assert len(calls) == 1
    engine.update(node, host())
    assert calls == [("mount", widget), ("unmount", widget)]


# Slice 1d: events on a view's selection model, reached through ``source_path``.


def _table_model(rows: int) -> Any:
    from PySide6.QtGui import QStandardItemModel

    return QStandardItemModel(rows, 2)


def _cell(index: Any) -> tuple[int, int]:
    return (index.row(), index.column())


def test_item_view_selection_model_events_have_a_source_path() -> None:
    spec = PySide6UiLibrary.WIDGET_SPECS["QTableView"]
    for name in ("on_currentRowChanged", "on_selectionChanged"):
        assert spec.events[name].source_path == ("selectionModel",)


def test_current_row_changed_reports_current_and_previous(
    engine: PySide6WidgetEngine, app: QApplication
) -> None:
    calls: list[tuple[tuple[int, int], ...]] = []
    node = engine.mount(
        E(kind="QTableView", props={"on_currentRowChanged": lambda *args: calls.append(tuple(map(_cell, args)))})
    )
    view = node.widget
    model = _table_model(3)
    view.setModel(model)
    app.processEvents()
    view.setCurrentIndex(model.index(1, 0))
    view.setCurrentIndex(model.index(2, 1))
    assert calls == [((1, 0), (-1, -1)), ((2, 1), (1, 0))]


def test_selection_changed_reports_selected_and_deselected(
    engine: PySide6WidgetEngine, app: QApplication
) -> None:
    calls: list[tuple[list[tuple[int, int]], ...]] = []

    def record(*selections: Any) -> None:
        calls.append(tuple(sorted(map(_cell, selection.indexes())) for selection in selections))

    node = engine.mount(E(kind="QTableView", props={"on_selectionChanged": record}))
    view = node.widget
    view.setModel(_table_model(3))
    app.processEvents()
    view.selectRow(1)
    view.selectRow(2)
    assert calls == [([(1, 0), (1, 1)], []), ([(2, 0), (2, 1)], [(1, 0), (1, 1)])]


def test_selection_model_events_follow_a_replaced_model(
    engine: PySide6WidgetEngine, app: QApplication
) -> None:
    calls: list[tuple[tuple[int, int], ...]] = []
    node = engine.mount(
        E(kind="QTableView", props={"on_currentRowChanged": lambda *args: calls.append(tuple(map(_cell, args)))})
    )
    view = node.widget
    first = _table_model(3)
    view.setModel(first)
    app.processEvents()
    old_selection = view.selectionModel()
    second = _table_model(4)
    view.setModel(second)
    app.processEvents()
    assert view.selectionModel() is not old_selection
    old_selection.setCurrentIndex(first.index(1, 0), old_selection.SelectionFlag.NoUpdate)
    assert calls == []
    view.setCurrentIndex(second.index(3, 0))
    assert calls == [((3, 0), (-1, -1))]


# Slice 1e: item view index events, inherited from QAbstractItemView.


def test_table_view_double_click_reports_the_index(engine: PySide6WidgetEngine, app: QApplication) -> None:
    from PySide6.QtCore import Qt as QtCore
    from PySide6.QtTest import QTest

    calls: list[tuple[tuple[int, int], ...]] = []
    node = engine.mount(
        E(kind="QTableView", props={"on_doubleClicked": lambda *args: calls.append(tuple(map(_cell, args)))})
    )
    view = node.widget
    model = _table_model(3)
    view.setModel(model)
    view.resize(400, 300)
    view.show()
    app.processEvents()
    target = view.visualRect(model.index(2, 1)).center()
    # A user double-click arrives as press, release, then the double-click press.
    QTest.mouseClick(view.viewport(), QtCore.MouseButton.LeftButton, pos=target)
    QTest.mouseDClick(view.viewport(), QtCore.MouseButton.LeftButton, pos=target)
    assert calls == [((2, 1),)]
    view.hide()


# Slice 3: the Qt USER property is controlled; a handler that changes no state
# is followed, on the next event-loop turn, by a write back of declared values.


def _turn_event_loop(app: QApplication) -> None:
    for _ in range(5):
        app.processEvents()


def test_checkable_button_reverts_after_a_handler_that_changes_nothing(
    engine: PySide6WidgetEngine, app: QApplication
) -> None:
    calls: list[tuple[Any, ...]] = []
    node = engine.mount(
        E(
            kind="QPushButton",
            props={"checkable": True, "checked": False, "on_clicked": lambda *args: calls.append(args)},
        )
    )
    button = node.widget
    button.click()
    assert calls == [()]
    assert button.isChecked()
    _turn_event_loop(app)
    assert not button.isChecked()
    assert calls == [()]


def test_line_edit_whose_handler_accepts_the_edit_keeps_text_and_cursor(
    engine: PySide6WidgetEngine, app: QApplication
) -> None:
    from PySide6.QtTest import QTest
    from pyrolyze_qt6.native_host import QtUiPoster

    state = ["ad"]

    def line(text: str) -> E:
        return E(kind="QLineEdit", props={"text": text, "on_textEdited": accept})

    def accept(text: str) -> None:
        # Like a state setter: the handler stores the value and posts a flush,
        # which renders whatever the state holds when it runs.
        state[0] = text
        QtUiPoster.instance().post(lambda: engine.update(node, line(state[0])))

    node = engine.mount(line(state[0]))
    edit = node.widget
    edit.setCursorPosition(1)
    QTest.keyClicks(edit, "bc")
    _turn_event_loop(app)
    assert edit.text() == "abcd"
    assert edit.cursorPosition() == 3
    assert node.effective_props["text"] == "abcd"


@pytest.mark.parametrize("kind", ["QTextEdit", "QTextBrowser"])
def test_rich_text_html_is_not_controlled_because_qt_normalises_it(
    engine: PySide6WidgetEngine, app: QApplication, kind: str
) -> None:
    # toHtml() returns a whole normalised document, never the declared string,
    # so treating html as controlled would rewrite the document on every update.
    def text_edit() -> E:
        return E(kind=kind, props={"html": "<b>hello world</b>", "on_textChanged": lambda: None})

    node = engine.mount(text_edit())
    editor = node.widget
    cursor = editor.textCursor()
    cursor.setPosition(3)
    editor.setTextCursor(cursor)
    editor.insertPlainText("X")
    _turn_event_loop(app)
    # A read-only QTextBrowser keeps no undo history; neither may lose it.
    undo_available = editor.document().isUndoAvailable()
    engine.update(node, text_edit())
    assert editor.toPlainText() == "helXlo world"
    assert editor.textCursor().position() == 4
    assert editor.document().isUndoAvailable() == undo_available


CONTROLLED_LINE_EDIT_SOURCE = """
#@pyrolyze
from pyrolyze.api import pyrolyze, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt


@pyrolyze
def controlled_line_edit() -> None:
    draft, set_draft = use_state("")

    with Qt.CQWidget(objectName="central_widget"):
        with Qt.CQVBoxLayout():
            Qt.CQLineEdit(text=draft, objectName="draft_edit", on_textEdited=set_draft)
            Qt.CQLabel(f"Draft: {draft}", objectName="draft_label")
"""


def test_controlled_line_edit_keeps_cursor_and_undo_while_typing(app: QApplication) -> None:
    from PySide6.QtCore import Qt as QtCore
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QLabel, QLineEdit

    from pyrolyze.compiler import load_transformed_namespace
    from pyrolyze_qt6.native_host import mount_root

    namespace = load_transformed_namespace(
        CONTROLLED_LINE_EDIT_SOURCE,
        module_name="tests.controlled_line_edit",
        filename="/virtual/tests/controlled_line_edit.py",
    )
    root = mount_root(namespace["controlled_line_edit"])
    try:
        edit = root.widget.findChild(QLineEdit, "draft_edit")
        label = root.widget.findChild(QLabel, "draft_label")
        assert edit is not None and label is not None
        QTest.keyClicks(edit, "held")
        _turn_event_loop(app)
        assert edit.text() == "held"
        QTest.keyClick(edit, QtCore.Key.Key_Left)
        QTest.keyClick(edit, QtCore.Key.Key_Left)
        QTest.keyClicks(edit, "xy")
        _turn_event_loop(app)
        assert edit.text() == "hexyld"
        assert edit.cursorPosition() == 4
        assert label.text() == "Draft: hexyld"
        assert edit.isUndoAvailable()
        edit.undo()
        _turn_event_loop(app)
        assert edit.text() == "held"
        assert label.text() == "Draft: held"
    finally:
        root.close()
