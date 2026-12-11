"""Authored ``@pyrolyze`` containers whose root comes from a nested component call.

``with Panel(...):`` attaches the with-body to the single native root the helper
produces, after the children the helper put inside that root. Each scenario runs
in both runtime modes, each in its own offscreen Qt subprocess.
"""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap

import pytest

_MODES = ("transactional", "direct")


def _run_qt(script: str, mode: str) -> None:
    env = dict(os.environ)
    env["QT_QPA_PLATFORM"] = "offscreen"
    env["PYROLYZE_RUNTIME_MODE"] = mode
    result = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(script)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    if result.returncode != 0:
        raise AssertionError(
            f"Qt {mode} subprocess failed (rc={result.returncode}):\n"
            f"--- stdout ---\n{result.stdout}\n"
            f"--- stderr ---\n{result.stderr}"
        )


@pytest.mark.parametrize("mode", _MODES)
def test_qt_authored_container_attaches_body_to_nested_root(mode: str) -> None:
    _run_qt(
        """
        import textwrap
        from PySide6.QtWidgets import QGroupBox, QLabel, QVBoxLayout

        from pyrolyze.compiler import load_transformed_namespace
        from pyrolyze_qt6.native_host import mount_root

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from pyrolyze.api import keyed, pyrolyze, use_state
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            @pyrolyze
            def GroupPanel(title):
                Qt.CQGroupBox(title=title, objectName="group")

            @pyrolyze
            def Section(title):
                GroupPanel(title)

            @pyrolyze
            def Column(header, ctrl):
                n, set_n = use_state(0)
                ctrl["set_column_n"] = set_n
                with Qt.CQVBoxLayout(objectName="column"):
                    Qt.CQLabel(f"{header}:{n}", objectName="header")

            @pyrolyze
            def app(ctrl):
                title, set_title = use_state("About")
                body, set_body = use_state("b0")
                extra, set_extra = use_state(False)
                items, set_items = use_state(("x", "y"))
                show, set_show = use_state(True)
                ctrl.update(
                    set_title=set_title,
                    set_body=set_body,
                    set_extra=set_extra,
                    set_items=set_items,
                    set_show=set_show,
                )
                with Qt.CQWidget(objectName="host"):
                    with Qt.CQVBoxLayout(objectName="host_layout"):
                        if show:
                            with Section(title):
                                with Column("hdr", ctrl):
                                    Qt.CQLabel(body, objectName="body")
                                    if extra:
                                        Qt.CQLabel("extra", objectName="extra")
                                    for it in keyed(items, lambda x: x):
                                        Qt.CQLabel(f"item:{it}", objectName="item_" + it)
                        Qt.CQLabel("tail", objectName="tail")
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_authored_container_mod")
        ctrl = {}
        root = mount_root(ns["app"], ctrl)

        def pump():
            for _ in range(5):
                root.host.app.processEvents()

        def column_texts(group):
            layout = group.layout()
            assert isinstance(layout, QVBoxLayout), layout
            assert layout.objectName() == "column"
            out = []
            for i in range(layout.count()):
                w = layout.itemAt(i).widget()
                assert w is not None and w.parentWidget() is group
                out.append(w.text())
            return out

        try:
            host_w = root.widget
            group = host_w.findChild(QGroupBox, "group")
            assert group is not None and group.parentWidget() is host_w
            assert group.title() == "About"
            assert column_texts(group) == ["hdr:0", "b0", "item:x", "item:y"]
            body = group.findChild(QLabel, "body")
            header = group.findChild(QLabel, "header")

            ctrl["set_title"]("Settings")
            pump()
            assert host_w.findChild(QGroupBox, "group") is group
            assert group.title() == "Settings"
            assert group.findChild(QLabel, "body") is body
            assert column_texts(group) == ["hdr:0", "b0", "item:x", "item:y"]

            ctrl["set_body"]("b1")
            pump()
            assert group.findChild(QLabel, "body") is body
            assert column_texts(group) == ["hdr:0", "b1", "item:x", "item:y"]

            ctrl["set_extra"](True)
            ctrl["set_items"](("y", "z", "x"))
            pump()
            assert column_texts(group) == ["hdr:0", "b1", "extra", "item:y", "item:z", "item:x"]

            ctrl["set_column_n"](2)
            pump()
            assert group.findChild(QLabel, "header") is header
            assert group.findChild(QLabel, "body") is body
            assert column_texts(group) == ["hdr:2", "b1", "extra", "item:y", "item:z", "item:x"]

            ctrl["set_extra"](False)
            pump()
            assert column_texts(group) == ["hdr:2", "b1", "item:y", "item:z", "item:x"]

            ctrl["set_show"](False)
            pump()
            assert host_w.findChild(QGroupBox, "group") is None
            ctrl["set_show"](True)
            pump()
            group = host_w.findChild(QGroupBox, "group")
            assert group is not None and group.title() == "Settings"
            assert column_texts(group)[0] == "hdr:0"
            assert column_texts(group)[1:] == ["b1", "item:y", "item:z", "item:x"]
            host_layout = host_w.layout()
            assert host_layout.itemAt(0).widget() is group
            assert host_layout.itemAt(1).widget().objectName() == "tail"
        finally:
            root.close()
        """,
        mode,
    )


@pytest.mark.parametrize("mode", _MODES)
def test_qt_authored_container_root_switch_keeps_body(mode: str) -> None:
    _run_qt(
        """
        import textwrap
        from PySide6.QtWidgets import QFrame, QGroupBox, QLabel, QVBoxLayout

        from pyrolyze.compiler import load_transformed_namespace
        from pyrolyze_qt6.native_host import mount_root

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from pyrolyze.api import pyrolyze, use_effect, use_state
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            @pyrolyze
            def Panel(framed):
                if framed:
                    Qt.CQFrame(objectName="frame")
                else:
                    Qt.CQGroupBox(title="g", objectName="group")

            @pyrolyze
            def Counter(ctrl):
                n, set_n = use_state(0)
                ctrl["set_counter"] = set_n

                def eff():
                    ctrl["log"].append("mount")
                    return lambda: ctrl["log"].append("unmount")

                use_effect(eff, deps=())
                Qt.CQLabel(f"count:{n}", objectName="count")

            @pyrolyze
            def app(ctrl):
                framed, set_framed = use_state(False)
                body, set_body = use_state("b0")
                ctrl.update(set_framed=set_framed, set_body=set_body)
                with Qt.CQWidget(objectName="host"):
                    with Qt.CQVBoxLayout(objectName="host_layout"):
                        with Panel(framed):
                            with Qt.CQVBoxLayout(objectName="column"):
                                Counter(ctrl)
                                Qt.CQLabel(body, objectName="body")
                        Qt.CQLabel("tail", objectName="tail")
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_authored_container_switch_mod")
        ctrl = {"log": []}
        root = mount_root(ns["app"], ctrl)

        def pump():
            for _ in range(5):
                root.host.app.processEvents()

        def container(cls, name):
            host_w = root.widget
            found = [w for w in host_w.findChildren(cls, name) if w.objectName() == name]
            assert len(found) <= 1, found
            return found[0] if found else None

        def column_texts(panel):
            layout = panel.layout()
            assert isinstance(layout, QVBoxLayout), layout
            assert layout.objectName() == "column"
            out = []
            for i in range(layout.count()):
                w = layout.itemAt(i).widget()
                assert w is not None and w.parentWidget() is panel
                out.append(w.text())
            return out

        def host_order():
            layout = root.widget.layout()
            return [layout.itemAt(i).widget().objectName() for i in range(layout.count())]

        try:
            group = container(QGroupBox, "group")
            assert group is not None
            assert column_texts(group) == ["count:0", "b0"]
            ctrl["set_counter"](2)
            pump()
            assert column_texts(group) == ["count:2", "b0"]

            ctrl["set_framed"](True)
            pump()
            frame = container(QFrame, "frame")
            assert frame is not None and not isinstance(frame, QGroupBox)
            assert container(QGroupBox, "group") is None
            assert frame.parentWidget() is root.widget
            assert column_texts(frame) == ["count:2", "b0"]
            assert host_order() == ["frame", "tail"]

            ctrl["set_counter"](3)
            pump()
            assert column_texts(frame) == ["count:3", "b0"]
            count = frame.findChild(QLabel, "count")
            ctrl["set_body"]("b1")
            pump()
            assert frame.findChild(QLabel, "count") is count
            assert column_texts(frame) == ["count:3", "b1"]

            ctrl["set_framed"](False)
            pump()
            group = container(QGroupBox, "group")
            assert group is not None and container(QFrame, "frame") is None
            assert column_texts(group) == ["count:3", "b1"]
            assert host_order() == ["group", "tail"]
            # The body component kept its state and its effect never re-ran.
            assert ctrl["log"] == ["mount"]
        finally:
            root.close()
        """,
        mode,
    )


@pytest.mark.parametrize("mode", _MODES)
@pytest.mark.parametrize("reverse", [False, True])
def test_qt_swaps_authored_and_ordinary_contributions_in_one_update(mode: str, reverse: bool) -> None:
    script = """
    from pyrolyze.compiler import load_transformed_namespace
    from pyrolyze_qt6.native_host import mount_root

    SOURCE = '''
    #@pyrolyze
    from pyrolyze.api import pyrolyze, use_state
    from pyrolyze_qt6 import PySide6UiLibrary as Qt

    @pyrolyze
    def panel(control):
        moved, set_moved = use_state(False)
        control["panel"] = set_moved
        if moved:
            Qt.CQLabel("panel", objectName="panel")
        else:
            Qt.CQStatusBar(objectName="panel")
        Qt.CQMenuBar(objectName="menu", nativeMenuBar=False)

    @pyrolyze
    def plain(control):
        moved, set_moved = use_state(False)
        control["plain"] = set_moved
        if moved:
            Qt.CQStatusBar(objectName="plain")
        else:
            Qt.CQLabel("plain", objectName="plain")

    @pyrolyze
    def app(control):
        with Qt.CQMainWindow():
            with panel(control):
                pass
            plain(control)
    '''

    control = {}
    app = load_transformed_namespace(SOURCE, module_name="authored_qt_roles")["app"]
    root = mount_root(app, control)
    try:
        window = root.widget
        assert window.centralWidget().objectName() == "plain"
        assert window.statusBar().objectName() == "panel"
        setters = [control["panel"], control["plain"]]
        for setter in setters[::ORDER]:
            setter(True)
        root.context.run_pending_invalidations()
        root.reconcile()
        assert root.widget is window
        assert window.centralWidget().objectName() == "panel"
        assert window.statusBar().objectName() == "plain"
        control["panel"](False)
        try:
            root.context.run_pending_invalidations()
        except ValueError as error:
            assert "max_children=1" in str(error)
        else:
            raise AssertionError("both status bars were accepted")
        assert root.widget is window
        assert window.centralWidget().objectName() == "panel"
        assert window.statusBar().objectName() == "plain"
    finally:
        root.close()
    """
    _run_qt(script.replace("ORDER", "-1" if reverse else "1"), mode)
