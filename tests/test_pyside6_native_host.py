from __future__ import annotations

import logging
import os
import threading
from collections.abc import Callable
from dataclasses import dataclass, field

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6.QtCore")
pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton, QWidget

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze.runtime import ExternalStoreRef


SOURCE = """
#@pyrolyze
from PySide6.QtWidgets import QBoxLayout

from pyrolyze.api import pyrolyze, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt


@pyrolyze
def native_counter() -> None:
    count, set_count = use_state(0)

    with Qt.CQMainWindow(windowTitle="Native Counter"):
        with Qt.CQWidget(objectName="central_widget"):
            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                Qt.CQLabel(f"Count: {count}", objectName="count_label")
                with Qt.CQGroupBox("Controls"):
                    with Qt.CQBoxLayout(QBoxLayout.Direction.LeftToRight):
                        Qt.CQPushButton(
                            "Increment",
                            objectName="increment_button",
                            on_clicked=lambda: set_count(lambda current: current + 1),
                        )
"""


EXPLICIT_MOUNT_SOURCE = """
#@pyrolyze
from PySide6.QtCore import Qt as NativeQt
from PySide6.QtWidgets import QBoxLayout

from pyrolyze.api import mount, pyrolyze, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt


@pyrolyze
def mounted_window() -> None:
    count, set_count = use_state(0)

    with Qt.CQMainWindow(windowTitle="Explicit Mount"):
        with mount(Qt.mounts.menu_bar):
            with Qt.CQMenuBar(objectName="main_menu"):
                with mount(Qt.mounts.corner_widget(corner=NativeQt.Corner.TopLeftCorner)):
                    Qt.CQPushButton(
                        f"Corner {count}",
                        objectName="corner_button",
                    )
        with Qt.CQWidget(objectName="central_widget"):
            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                Qt.CQLabel(f"Count: {count}", objectName="count_label")
                Qt.CQPushButton(
                    "Increment",
                    objectName="increment_button",
                    on_clicked=lambda: set_count(lambda current: current + 1),
                )
"""


CONDITIONAL_LAYOUT_SOURCE = """
#@pyrolyze
from PySide6.QtWidgets import QBoxLayout

from pyrolyze.api import pyrolyze, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt


@pyrolyze
def conditional_layout_counter() -> None:
    count, set_count = use_state(0)

    with Qt.CQMainWindow(windowTitle="Conditional Layout Counter"):
        with Qt.CQWidget(objectName="central_widget"):
            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                if count % 2 == 0:
                    Qt.CQLabel(f"Time: {count}", objectName="top_label")
                else:
                    Qt.CQLabel("Count is odd - no time", objectName="top_label")
                with Qt.CQWidget(objectName="count_row_host"):
                    with Qt.CQBoxLayout(QBoxLayout.Direction.LeftToRight):
                        Qt.CQPushButton(
                            "-",
                            objectName="decrement_button",
                            on_clicked=lambda: set_count(lambda current: current - 1),
                        )
                        Qt.CQLabel(f"Count: {count}", objectName="count_label")
                        Qt.CQPushButton(
                            "+",
                            objectName="increment_button",
                            on_clicked=lambda: set_count(lambda current: current + 1),
                        )
                Qt.CQLabel("Description", objectName="bottom_label")
"""


CONDITIONAL_NESTED_LAYOUT_SOURCE = """
#@pyrolyze
from PySide6.QtWidgets import QBoxLayout

from pyrolyze.api import pyrolyze, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt


@pyrolyze
def conditional_nested_layout_counter() -> None:
    count, set_count = use_state(0)

    with Qt.CQMainWindow(windowTitle="Conditional Nested Layout Counter"):
        with Qt.CQWidget(objectName="central_widget"):
            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                if count % 2 == 0:
                    Qt.CQLabel(f"Time: {count}", objectName="top_label")
                else:
                    Qt.CQLabel("Count is odd - no time", objectName="top_label")
                Qt.CQLabel("Page size: 50", objectName="page_label")
                with Qt.CQHBoxLayout(objectName="count_row"):
                    Qt.CQPushButton(
                        "-",
                        objectName="decrement_button",
                        on_clicked=lambda: set_count(lambda current: current - 1),
                    )
                    Qt.CQLabel(f"Count: {count}", objectName="count_label")
                    Qt.CQPushButton(
                        "+",
                        objectName="increment_button",
                        on_clicked=lambda: set_count(lambda current: current + 1),
                    )
                Qt.CQLabel("Description", objectName="bottom_label")
"""


def _load_component():
    namespace = load_transformed_namespace(
        SOURCE,
        module_name="tests.native_counter",
        filename="/virtual/tests/native_counter.py",
    )
    return namespace["native_counter"]


def _load_explicit_mount_component():
    namespace = load_transformed_namespace(
        EXPLICIT_MOUNT_SOURCE,
        module_name="tests.native_explicit_mount",
        filename="/virtual/tests/native_explicit_mount.py",
    )
    return namespace["mounted_window"]


def _load_conditional_layout_component():
    namespace = load_transformed_namespace(
        CONDITIONAL_LAYOUT_SOURCE,
        module_name="tests.native_conditional_layout_counter",
        filename="/virtual/tests/native_conditional_layout_counter.py",
    )
    return namespace["conditional_layout_counter"]


def _load_conditional_nested_layout_component():
    namespace = load_transformed_namespace(
        CONDITIONAL_NESTED_LAYOUT_SOURCE,
        module_name="tests.native_conditional_nested_layout_counter",
        filename="/virtual/tests/native_conditional_nested_layout_counter.py",
    )
    return namespace["conditional_nested_layout_counter"]


def test_native_pyside6_host_mounts_and_rerenders_generated_component_tree() -> None:
    from pyrolyze_qt6.native_host import mount_root

    root = mount_root(_load_component())
    host = root.host

    assert isinstance(host.root_widget, QMainWindow)
    label = host.root_widget.findChild(QLabel, "count_label")
    button = host.root_widget.findChild(QPushButton, "increment_button")
    assert label is not None
    assert button is not None
    assert label.text() == "Count: 0"

    button.click()
    for _ in range(10):
        host.app.processEvents()

    label = host.root_widget.findChild(QLabel, "count_label")
    assert label is not None
    assert label.text() == "Count: 1"

    root.close()


def test_native_pyside6_host_mounts_explicit_selector_tree_end_to_end() -> None:
    from pyrolyze_qt6.native_host import mount_root

    root = mount_root(_load_explicit_mount_component())
    host = root.host

    assert isinstance(host.root_widget, QMainWindow)
    host.show()
    for _ in range(10):
        host.app.processEvents()
    menu_bar = host.root_widget.menuBar()
    assert menu_bar is not None
    assert menu_bar.objectName() == "main_menu"
    assert menu_bar.isVisible() is True
    assert menu_bar.height() > 0
    corner_button = menu_bar.cornerWidget(Qt.Corner.TopLeftCorner)
    assert isinstance(corner_button, QPushButton)
    assert corner_button.objectName() == "corner_button"
    assert corner_button.text() == "Corner 0"

    label = host.root_widget.findChild(QLabel, "count_label")
    button = host.root_widget.findChild(QPushButton, "increment_button")
    assert label is not None
    assert button is not None
    assert label.text() == "Count: 0"

    button.click()
    for _ in range(10):
        host.app.processEvents()

    label = host.root_widget.findChild(QLabel, "count_label")
    assert label is not None
    assert label.text() == "Count: 1"
    corner_button = host.root_widget.menuBar().cornerWidget(Qt.Corner.TopLeftCorner)
    assert isinstance(corner_button, QPushButton)
    assert corner_button.text() == "Corner 1"

    root.close()


def test_native_pyside6_conditional_sibling_toggle_keeps_stable_row_order() -> None:
    from pyrolyze_qt6.native_host import mount_root

    root = mount_root(_load_conditional_layout_component())
    host = root.host

    assert isinstance(host.root_widget, QMainWindow)
    host.show()
    for _ in range(10):
        host.app.processEvents()

    central = host.root_widget.findChild(QWidget, "central_widget")
    count_row_host = host.root_widget.findChild(QWidget, "count_row_host")
    top_label = host.root_widget.findChild(QLabel, "top_label")
    bottom_label = host.root_widget.findChild(QLabel, "bottom_label")
    increment_button = host.root_widget.findChild(QPushButton, "increment_button")
    count_label = host.root_widget.findChild(QLabel, "count_label")

    assert central is not None
    assert count_row_host is not None
    assert top_label is not None
    assert bottom_label is not None
    assert increment_button is not None
    assert count_label is not None

    layout = central.layout()
    assert layout is not None
    assert layout.indexOf(top_label) == 0
    assert layout.indexOf(count_row_host) == 1
    assert layout.indexOf(bottom_label) == 2

    increment_button.click()
    for _ in range(10):
        host.app.processEvents()

    top_label = host.root_widget.findChild(QLabel, "top_label")
    count_row_host = host.root_widget.findChild(QWidget, "count_row_host")
    bottom_label = host.root_widget.findChild(QLabel, "bottom_label")
    count_label = host.root_widget.findChild(QLabel, "count_label")

    assert top_label is not None
    assert count_row_host is not None
    assert bottom_label is not None
    assert count_label is not None
    assert count_label.text() == "Count: 1"
    assert top_label.text() == "Count is odd - no time"
    assert layout.indexOf(top_label) == 0
    assert layout.indexOf(count_row_host) == 1
    assert layout.indexOf(bottom_label) == 2

    root.close()


def test_native_pyside6_conditional_nested_layout_toggle_keeps_row_above_trailing_label() -> None:
    from pyrolyze_qt6.native_host import mount_root

    root = mount_root(_load_conditional_nested_layout_component())
    host = root.host

    assert isinstance(host.root_widget, QMainWindow)
    host.show()
    for _ in range(10):
        host.app.processEvents()

    increment_button = host.root_widget.findChild(QPushButton, "increment_button")
    bottom_label = host.root_widget.findChild(QLabel, "bottom_label")
    count_label = host.root_widget.findChild(QLabel, "count_label")

    assert increment_button is not None
    assert bottom_label is not None
    assert count_label is not None

    increment_button.click()
    for _ in range(10):
        host.app.processEvents()

    increment_button = host.root_widget.findChild(QPushButton, "increment_button")
    bottom_label = host.root_widget.findChild(QLabel, "bottom_label")
    count_label = host.root_widget.findChild(QLabel, "count_label")

    assert increment_button is not None
    assert bottom_label is not None
    assert count_label is not None
    assert count_label.text() == "Count: 1"

    row_global_y = increment_button.mapTo(host.root_widget, increment_button.rect().topLeft()).y()
    bottom_global_y = bottom_label.mapTo(host.root_widget, bottom_label.rect().topLeft()).y()

    assert row_global_y < bottom_global_y

    root.close()
    import shiboken6
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QApplication

    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    assert not shiboken6.isValid(count_label)


STORE_LABEL_SOURCE = """
#@pyrolyze
from PySide6.QtWidgets import QBoxLayout

from pyrolyze.api import pyrolyze, use_grip
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt


@pyrolyze
def store_label(store) -> None:
    value = use_grip(store)

    with Qt.CQMainWindow(windowTitle="Store Label"):
        with Qt.CQWidget(objectName="central_widget"):
            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                Qt.CQLabel(f"Value: {value}", objectName="value_label")
"""


@dataclass(slots=True)
class _ThreadedStore:
    """An external store whose value can change on any thread."""

    value: int = 0
    get_threads: list[int] = field(default_factory=list)
    listeners: list[Callable[[], None]] = field(default_factory=list)

    def ref(self) -> ExternalStoreRef[int]:
        return ExternalStoreRef(identity=self, subscribe=self.subscribe, get=self.get)

    def get(self) -> int:
        self.get_threads.append(threading.get_ident())
        return self.value

    def subscribe(self, listener: Callable[[], None]) -> Callable[[], None]:
        self.listeners.append(listener)

        def unsubscribe() -> None:
            if listener in self.listeners:
                self.listeners.remove(listener)

        return unsubscribe

    def set(self, value: int) -> None:
        self.value = value
        for listener in list(self.listeners):
            listener()


LIFECYCLE_LABEL_SOURCE = """
#@pyrolyze
from PySide6.QtWidgets import QBoxLayout

from pyrolyze.api import pyrolyze, use_effect, use_grip, use_unmount
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt


@pyrolyze
def lifecycle_label(store, log, on_value) -> None:
    value = use_grip(store)

    def setup():
        log.append("setup")
        return lambda: log.append("cleanup")

    use_effect(setup, deps=())
    use_unmount(lambda: log.append("unmount"))
    use_effect(lambda: on_value(value), deps=(value,))

    with Qt.CQMainWindow(windowTitle="Lifecycle Label"):
        with Qt.CQWidget(objectName="central_widget"):
            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                Qt.CQLabel(f"Value: {value}", objectName="value_label")
"""


def _load_lifecycle_label_component():
    namespace = load_transformed_namespace(
        LIFECYCLE_LABEL_SOURCE,
        module_name="tests.native_lifecycle_label",
        filename="/virtual/tests/native_lifecycle_label.py",
    )
    return namespace["lifecycle_label"]


def _load_store_label_component():
    namespace = load_transformed_namespace(
        STORE_LABEL_SOURCE,
        module_name="tests.native_store_label",
        filename="/virtual/tests/native_store_label.py",
    )
    return namespace["store_label"]


def _run_on_worker(target: Callable[[], None]) -> None:
    worker = threading.Thread(target=target)
    worker.start()
    worker.join()


def _pump_events(steps: int = 20) -> None:
    app = QApplication.instance()
    assert app is not None
    for _ in range(steps):
        app.processEvents()


def _value_label_text(root) -> str:
    label = root.widget.findChild(QLabel, "value_label")
    assert label is not None
    return label.text()


def test_mount_root_rerenders_on_gui_thread_when_store_notifies_from_worker() -> None:
    from pyrolyze_qt6.native_host import mount_root

    store = _ThreadedStore()
    root = mount_root(_load_store_label_component(), store.ref())
    try:
        assert isinstance(root.widget, QMainWindow)
        assert _value_label_text(root) == "Value: 0"

        _run_on_worker(lambda: store.set(7))
        _pump_events()

        assert _value_label_text(root) == "Value: 7"
        assert set(store.get_threads) == {threading.get_ident()}
    finally:
        root.close()


def test_mount_root_close_stops_delivery() -> None:
    from pyrolyze_qt6.native_host import mount_root

    store = _ThreadedStore()
    root = mount_root(_load_store_label_component(), store.ref())
    root.close()
    reads_at_close = len(store.get_threads)

    _run_on_worker(lambda: store.set(3))
    _pump_events()

    assert len(store.get_threads) == reads_at_close
    assert store.listeners == []


def test_mount_root_close_retires_the_mounted_tree() -> None:
    from pyrolyze_qt6.native_host import mount_root

    store = _ThreadedStore()
    log: list[str] = []
    root = mount_root(_load_lifecycle_label_component(), store.ref(), log, lambda _value: None)
    assert log == ["setup"]
    assert len(store.listeners) == 1

    root.close()

    assert sorted(log) == ["cleanup", "setup", "unmount"]
    assert store.listeners == []
    assert root.widget is None


def test_mount_root_close_from_inside_a_flush_retires_after_the_flush() -> None:
    from pyrolyze_qt6.native_host import mount_root

    store = _ThreadedStore()
    log: list[str] = []
    roots: list = []

    def on_value(value: int) -> None:
        if value == 5:
            log.append("close")
            roots[0].close()

    root = mount_root(_load_lifecycle_label_component(), store.ref(), log, on_value)
    roots.append(root)

    _run_on_worker(lambda: store.set(5))
    _pump_events()

    assert root.closed is True
    assert sorted(log) == ["cleanup", "close", "setup", "unmount"]
    assert store.listeners == []
    assert root.widget is None


def test_mount_root_close_in_nested_loop_after_second_flush_retires_after_outer_flush(
    caplog: pytest.LogCaptureFixture,
) -> None:
    from PySide6.QtCore import QEventLoop

    from pyrolyze_qt6.native_host import mount_root

    store = _ThreadedStore()
    log: list[str] = []
    roots: list = []

    def close_root() -> None:
        log.append("close")
        roots[0].close()

    def on_value(value: int) -> None:
        if value == 5:
            # An effect that pumps the host loop, as a modal dialog would.
            loop = QEventLoop()
            _run_on_worker(lambda: store.set(6))
            roots[0].poster.post(close_root)
            roots[0].poster.post(loop.quit)
            loop.exec()
            log.append("nested-done")

    root = mount_root(_load_lifecycle_label_component(), store.ref(), log, on_value)
    roots.append(root)

    with caplog.at_level(logging.ERROR):
        _run_on_worker(lambda: store.set(5))
        _pump_events()

    assert caplog.records == []
    assert root.closed is True
    assert sorted(log) == ["cleanup", "close", "nested-done", "setup", "unmount"]
    assert store.listeners == []
    assert root.widget is None


WIDGET_LIFECYCLE_SOURCE = """
#@pyrolyze
from PySide6.QtWidgets import QBoxLayout

from pyrolyze.api import pyrolyze, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

_set_shown = None


@pyrolyze
def widget_lifecycle(log) -> None:
    shown, set_shown = use_state(False)
    global _set_shown
    _set_shown = set_shown

    # Fresh closures each render, so the handlers are slot-wrapped and the
    # widgets always hold the latest one.
    def record(name):
        return lambda widget: log.append((name, widget.objectName(), shown))

    with Qt.CQMainWindow(
        windowTitle="Widget Lifecycle",
        objectName="window",
        on_mount=record("mount"),
        on_unmount=record("unmount"),
    ):
        with Qt.CQWidget(objectName="central_widget"):
            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                if shown:
                    Qt.CQLabel(
                        "child",
                        objectName="child_label",
                        on_mount=record("mount"),
                        on_unmount=record("unmount"),
                    )
"""


def _load_widget_lifecycle_component():
    namespace = load_transformed_namespace(
        WIDGET_LIFECYCLE_SOURCE,
        module_name="tests.native_widget_lifecycle",
        filename="/virtual/tests/native_widget_lifecycle.py",
    )
    return namespace["widget_lifecycle"], namespace


def test_mount_root_calls_on_mount_and_on_unmount_of_an_added_then_removed_child() -> None:
    from pyrolyze_qt6.native_host import mount_root

    component, namespace = _load_widget_lifecycle_component()
    log: list[tuple[str, str, bool]] = []
    root = mount_root(component, log)
    try:
        assert log == [("mount", "window", False)]

        namespace["_set_shown"](True)
        _pump_events()
        assert log[1:] == [("mount", "child_label", True)]

        namespace["_set_shown"](False)
        _pump_events()
        # The removing render committed before the engine disposed the label;
        # its latest on_unmount (from the render that showed it) still runs.
        assert log[2:] == [("unmount", "child_label", True)]
    finally:
        root.close()


def test_mount_root_close_calls_on_unmount_parent_first_with_live_widgets() -> None:
    from pyrolyze_qt6.native_host import mount_root

    component, namespace = _load_widget_lifecycle_component()
    log: list[tuple[str, str, bool]] = []
    root = mount_root(component, log)
    namespace["_set_shown"](True)
    _pump_events()
    del log[:]

    # The recorder reads objectName(), which raises on a deleted widget.
    root.close()

    assert log == [("unmount", "window", True), ("unmount", "child_label", True)]
    assert root.widget is None


def test_mount_root_close_raises_an_on_unmount_error_after_closing_the_host() -> None:
    from pyrolyze_qt6.native_host import mount_root

    class _FailingUnmountLog(list):
        def append(self, item) -> None:
            if item[0] == "unmount":
                raise RuntimeError("unmount failed")
            super().append(item)

    component, _namespace = _load_widget_lifecycle_component()
    root = mount_root(component, _FailingUnmountLog())

    with pytest.raises(RuntimeError, match="unmount failed"):
        root.close()

    assert root.closed is True
    assert root.widget is None
    assert root.host.root_node is None


def test_ui_poster_runs_worker_posts_on_gui_thread_in_posting_order() -> None:
    from pyrolyze_qt6.native_host import QtUiPoster

    delivered: list[tuple[int, int]] = []

    def post_all() -> None:
        poster = QtUiPoster.instance()
        for index in range(50):
            poster.post(lambda index=index: delivered.append((index, threading.get_ident())))

    _run_on_worker(post_all)
    _pump_events()

    assert [index for index, _thread in delivered] == list(range(50))
    assert {thread for _index, thread in delivered} == {threading.get_ident()}


def test_ui_poster_logs_and_drops_a_raising_callback(caplog: pytest.LogCaptureFixture) -> None:
    from pyrolyze_qt6.native_host import QtUiPoster

    delivered: list[str] = []

    def fail() -> None:
        raise RuntimeError("callback failed")

    poster = QtUiPoster.instance()
    with caplog.at_level(logging.ERROR):
        poster.post(fail)
        poster.post(lambda: delivered.append("after"))
        _pump_events()

    assert delivered == ["after"]
    assert any(record.exc_info and "callback failed" in str(record.exc_info[1]) for record in caplog.records)


def test_ui_poster_instance_is_shared() -> None:
    from pyrolyze_qt6.native_host import QtUiPoster

    assert QtUiPoster.instance() is QtUiPoster.instance()


def test_ui_poster_instance_raises_without_qapplication(monkeypatch: pytest.MonkeyPatch) -> None:
    from pyrolyze_qt6 import native_host

    class _NoApplication:
        @staticmethod
        def instance() -> None:
            return None

    monkeypatch.setattr(native_host, "QApplication", _NoApplication)
    monkeypatch.setattr(native_host.QtUiPoster, "_shared", None)

    with pytest.raises(RuntimeError):
        native_host.QtUiPoster.instance()


def test_on_ui_thread_is_true_on_gui_thread_and_false_on_worker() -> None:
    from pyrolyze_qt6.native_host import on_ui_thread

    seen_on_worker: list[bool] = []

    assert on_ui_thread() is True
    _run_on_worker(lambda: seen_on_worker.append(on_ui_thread()))
    assert seen_on_worker == [False]


def test_closing_one_root_does_not_stop_other_posts() -> None:
    from pyrolyze_qt6.native_host import QtUiPoster, mount_root

    store = _ThreadedStore()
    root = mount_root(_load_store_label_component(), store.ref())
    root.close()
    delivered: list[str] = []

    _run_on_worker(lambda: QtUiPoster.instance().post(lambda: delivered.append("posted")))
    _pump_events()

    assert delivered == ["posted"]


ROOT_ARGUMENT_SOURCE = """
#@pyrolyze
from pyrolyze.api import pyrolyze, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt


@pyrolyze
def uses_model(model) -> None:
    model.append("uses_model")
    Qt.CQLabel("model")


@pyrolyze
def uses_callback(read_model) -> None:
    read_model().append("uses_callback")
    Qt.CQLabel("callback")


@pyrolyze
def root_with_argument(model) -> None:
    count, set_count = use_state(0)
    model.append("root")
    with Qt.CQMainWindow(windowTitle="Root argument"):
        with Qt.CQWidget():
            with Qt.CQVBoxLayout():
                uses_model(model)
                uses_callback(lambda: model)
                Qt.CQPushButton(
                    f"Clicked {count}",
                    objectName="increment_button",
                    on_clicked=lambda: set_count(lambda n: n + 1),
                )
"""


def test_mount_root_rerender_skips_children_given_unchanged_root_arguments() -> None:
    from pyrolyze_qt6.native_host import mount_root

    namespace = load_transformed_namespace(
        ROOT_ARGUMENT_SOURCE,
        module_name="tests.native_root_argument",
        filename="/virtual/tests/native_root_argument.py",
    )
    log: list[str] = []
    root = mount_root(namespace["root_with_argument"], log)
    host = root.host
    try:
        assert log == ["root", "uses_model", "uses_callback"]
        log.clear()

        button = host.root_widget.findChild(QPushButton, "increment_button")
        assert button is not None
        button.click()
        for _ in range(10):
            host.app.processEvents()

        button = host.root_widget.findChild(QPushButton, "increment_button")
        assert button is not None
        assert button.text() == "Clicked 1"
        assert log == ["root"]
    finally:
        root.close()
