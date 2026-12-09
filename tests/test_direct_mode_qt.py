"""PySide6 Qt Direct Mode integration tests.

Each test runs in an isolated Direct Mode subprocess (``PYROLYZE_RUNTIME_MODE=direct``)
under offscreen Qt to validate the real ``mount_root`` / ``QtRoot`` /
``_PySide6MountableEngine`` adapter seam without perturbing the default
Transactional Mode pytest process.
"""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import Mapping


def _run_qt_direct(
    script: str,
    *,
    extra_pythonpath: list[Path] | None = None,
) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["QT_QPA_PLATFORM"] = "offscreen"
    env["PYROLYZE_RUNTIME_MODE"] = "direct"
    if extra_pythonpath:
        existing = env.get("PYTHONPATH", "")
        prefix = os.pathsep.join(str(p) for p in extra_pythonpath)
        env["PYTHONPATH"] = f"{prefix}{os.pathsep}{existing}" if existing else prefix
    result = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(script)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(
            f"Qt Direct subprocess failed (rc={result.returncode}):\n"
            f"--- stdout ---\n{result.stdout}\n"
            f"--- stderr ---\n{result.stderr}"
        )
    return result


def test_qt_direct_mount_root_counter_preserves_widget_identity() -> None:
    _run_qt_direct(
        """
        import textwrap
        from PySide6.QtWidgets import QBoxLayout, QLabel, QMainWindow, QPushButton

        from pyrolyze.compiler import load_transformed_namespace
        from pyrolyze.runtime import is_direct_mode
        from pyrolyze_qt6.native_host import mount_root

        assert is_direct_mode()

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from PySide6.QtWidgets import QBoxLayout
            from pyrolyze.api import pyrolyze, use_state
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            @pyrolyze
            def counter():
                count, set_count = use_state(0)
                with Qt.CQMainWindow(windowTitle="Direct Counter"):
                    with Qt.CQWidget(objectName="central"):
                        with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                            Qt.CQLabel(f"Count: {count}", objectName="count_label")
                            Qt.CQPushButton("Inc", objectName="inc_btn", on_clicked=lambda: set_count(lambda c: c + 1))
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_direct_counter_mod")
        root = mount_root(ns["counter"])
        try:
            assert isinstance(root.widget, QMainWindow)
            label = root.widget.findChild(QLabel, "count_label")
            btn = root.widget.findChild(QPushButton, "inc_btn")
            assert label is not None and btn is not None
            assert label.text() == "Count: 0"
            btn.click()
            for _ in range(5):
                root.host.app.processEvents()
            assert root.widget.findChild(QLabel, "count_label") is label
            assert label.text() == "Count: 1"
        finally:
            root.close()
        """
    )


def test_qt_direct_layout_direction_remount_and_shown_root_remount() -> None:
    _run_qt_direct(
        """
        import textwrap
        from PySide6.QtCore import Qt as NativeQt
        from PySide6.QtWidgets import QBoxLayout, QLabel, QMainWindow, QMenuBar, QWidget

        from pyrolyze.compiler import load_transformed_namespace
        from pyrolyze_qt6.native_host import mount_root

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from PySide6.QtCore import Qt as NativeQt
            from PySide6.QtWidgets import QBoxLayout
            from pyrolyze.api import mount, pyrolyze, use_state
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            @pyrolyze
            def layout_swap_app(ctrl):
                horizontal, set_horizontal = use_state(False)
                ctrl["set_horizontal"] = set_horizontal
                direction = (
                    QBoxLayout.Direction.LeftToRight
                    if horizontal
                    else QBoxLayout.Direction.TopToBottom
                )
                with Qt.CQWidget(objectName="host_widget"):
                    with Qt.CQBoxLayout(direction, objectName="swap_layout"):
                        Qt.CQLabel("A", objectName="label_a")
                        Qt.CQLabel("B", objectName="label_b")

            @pyrolyze
            def root_remount_app(ctrl):
                as_main, set_as_main = use_state(False)
                ctrl["set_as_main"] = set_as_main
                if not as_main:
                    with Qt.CQWidget(objectName="plain_root"):
                        with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                            Qt.CQLabel("Plain", objectName="lbl")
                else:
                    with Qt.CQMainWindow(windowTitle="Remounted Main", objectName="main_root"):
                        with mount(Qt.mounts.menu_bar):
                            with Qt.CQMenuBar(objectName="mb", nativeMenuBar=False):
                                pass
                        with Qt.CQWidget(objectName="central"):
                            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                                Qt.CQLabel("Main", objectName="lbl")
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_direct_remount_mod")

        # 1. Child-only CQBoxLayout.direction remount under a clean QWidget parent.
        ctrl1 = {}
        r1 = mount_root(ns["layout_swap_app"], ctrl1)
        try:
            host_w = r1.widget
            assert isinstance(host_w, QWidget)
            old_layout = host_w.layout()
            assert isinstance(old_layout, QBoxLayout)
            assert old_layout.direction() == QBoxLayout.Direction.TopToBottom
            ctrl1["set_horizontal"](True)
            for _ in range(5):
                r1.host.app.processEvents()
            new_layout = host_w.layout()
            assert isinstance(new_layout, QBoxLayout)
            assert new_layout is not old_layout
            assert new_layout.direction() == QBoxLayout.Direction.LeftToRight
            assert host_w.findChild(QLabel, "label_a").text() == "A"
            assert host_w.findChild(QLabel, "label_b").text() == "B"
        finally:
            r1.close()

        # 2. Shown top-level root remount (QWidget -> QMainWindow): stays visible with chrome!
        ctrl2 = {}
        r2 = mount_root(ns["root_remount_app"], ctrl2)
        try:
            r2.host.show()
            for _ in range(5):
                r2.host.app.processEvents()
            old_w = r2.widget
            assert isinstance(old_w, QWidget) and not isinstance(old_w, QMainWindow)
            assert old_w.isVisible()
            ctrl2["set_as_main"](True)
            for _ in range(5):
                r2.host.app.processEvents()
            new_w = r2.widget
            assert isinstance(new_w, QMainWindow)
            assert new_w is not old_w
            assert new_w.isVisible()
            mb = new_w.findChild(QMenuBar, "mb")
            assert mb is not None and mb.isVisible()
        finally:
            r2.close()

        # 3. Unshown top-level root remount stays hidden!
        ctrl3 = {}
        r3 = mount_root(ns["root_remount_app"], ctrl3)
        try:
            assert not r3.widget.isVisible()
            ctrl3["set_as_main"](True)
            for _ in range(5):
                r3.host.app.processEvents()
            assert isinstance(r3.widget, QMainWindow)
            assert not r3.widget.isVisible()
        finally:
            r3.close()
        """
    )


def test_qt_direct_controlled_line_edit_two_roots_and_deferred_close() -> None:
    _run_qt_direct(
        """
        import textwrap
        from PySide6.QtWidgets import QBoxLayout, QLabel, QLineEdit

        from pyrolyze.compiler import load_transformed_namespace
        from pyrolyze_qt6.native_host import mount_root

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from PySide6.QtWidgets import QBoxLayout
            from pyrolyze.api import pyrolyze, use_effect, use_state
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            @pyrolyze
            def controlled_app(ctrl):
                text, set_text = use_state("fixed")
                accept, set_accept = use_state(False)
                ctrl["set_accept"] = set_accept
                ctrl["set_text"] = set_text

                def on_edited(next_val):
                    ctrl["seen"].append(next_val)
                    if accept:
                        set_text(next_val)

                with Qt.CQWidget():
                    with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                        Qt.CQLineEdit(text=text, objectName="edit", on_textEdited=on_edited)

            @pyrolyze
            def peer_app(ctrl, name):
                val, set_val = use_state(0)
                ctrl["set_val"] = set_val
                use_effect(lambda: ctrl["on_eff"](val), deps=(val,))
                with Qt.CQWidget():
                    with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                        Qt.CQLabel(f"{name}:{val}", objectName="lbl")
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_direct_ctrl_mod")

        # Controlled QLineEdit: rejected edit reasserts; accepted edit preserves!
        ctrl = {"seen": []}
        root = mount_root(ns["controlled_app"], ctrl)
        try:
            edit = root.widget.findChild(QLineEdit, "edit")
            assert edit is not None and edit.text() == "fixed"
            edit.setText("rejected")
            edit.textEdited.emit("rejected")
            for _ in range(5):
                root.host.app.processEvents()
            assert ctrl["seen"] == ["rejected"]
            assert edit.text() == "fixed"

            ctrl["set_accept"](True)
            for _ in range(5):
                root.host.app.processEvents()
            edit.setText("accepted")
            edit.textEdited.emit("accepted")
            for _ in range(5):
                root.host.app.processEvents()
            assert edit.text() == "accepted"
        finally:
            root.close()

        # Two coexisting Qt roots: closing root A inside its effect leaves root B active!
        c1 = {"on_eff": lambda v: r1.close() if v == 1 else None}
        c2 = {"on_eff": lambda v: None}
        r1 = mount_root(ns["peer_app"], c1, "A")
        r2 = mount_root(ns["peer_app"], c2, "B")
        try:
            c1["set_val"](1)
            c2["set_val"](42)
            for _ in range(8):
                r2.host.app.processEvents()
            assert r1.closed
            assert not r2.closed
            assert r2.widget.findChild(QLabel, "lbl").text() == "B:42"
        finally:
            r2.close()
        """
    )


def test_qt_direct_grip_integration_and_cleanup() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    grip_py_src = repo_root / "grip-py" / "src"
    grip_pyrolyze_src = repo_root / "grip-pyrolyze" / "src"
    if not (grip_py_src.exists() and grip_pyrolyze_src.exists()):
        return

    _run_qt_direct(
        """
        import textwrap
        from PySide6.QtWidgets import QBoxLayout, QLabel

        from grip_core import Grok, GripRegistry, create_atom_value_tap
        from grip_pyrolyze import install_grip_session
        from pyrolyze.compiler import load_transformed_namespace
        from pyrolyze_qt6.native_host import mount_root

        reg = GripRegistry()
        MSG = reg.add("Msg", "")
        grok = Grok(registry=reg)
        tap_a = create_atom_value_tap(MSG, initial="hello-A")
        tap_b = create_atom_value_tap(MSG, initial="hello-B")
        ctx_a = grok.main_presentation_context.get_or_create_child_context("ctx-a")
        ctx_b = grok.main_presentation_context.get_or_create_child_context("ctx-b")
        ctx_a.register_tap(tap_a)
        ctx_b.register_tap(tap_b)

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from PySide6.QtWidgets import QBoxLayout
            from grip_pyrolyze import push_grip_context, use_grip
            from pyrolyze.api import pyrolyze, use_state
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            MSG_GRIP = None

            @pyrolyze
            def leaf_label(log):
                log["leaf"] += 1
                msg = use_grip(MSG_GRIP)
                Qt.CQLabel(str(msg), objectName="msg_label")

            @pyrolyze
            def middle_pass(log):
                log["middle"] += 1
                with Qt.CQWidget():
                    with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                        leaf_label(log)

            @pyrolyze
            def grip_app(ctrl, log):
                ctx_name, set_ctx_name = use_state("ctx-a")
                ctrl["set_ctx_name"] = set_ctx_name
                with Qt.CQWidget():
                    with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                        push_grip_context(ctx_name, middle_pass, log=log)
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_direct_grip_mod")
        ns["MSG_GRIP"] = MSG
        ctrl = {}
        log = {"middle": 0, "leaf": 0}
        root = mount_root(
            ns["grip_app"],
            ctrl,
            log,
            configure_store=lambda store: install_grip_session(store, grok),
        )
        try:
            lbl = root.widget.findChild(QLabel, "msg_label")
            assert lbl is not None and lbl.text() == "hello-A"
            assert log["middle"] == 1 and log["leaf"] == 1

            # Push live GRIP update on ctx-a: only leaf re-renders, label identity preserved!
            tap_a.set("hello-A-2")
            for _ in range(5):
                root.host.app.processEvents()
            assert root.widget.findChild(QLabel, "msg_label") is lbl
            assert lbl.text() == "hello-A-2"
            assert log["middle"] == 1 and log["leaf"] == 2

            # Switch pushed GRIP context to ctx-b across skipped middle_pass!
            ctrl["set_ctx_name"]("ctx-b")
            for _ in range(5):
                root.host.app.processEvents()
            assert lbl.text() == "hello-B"
            assert log["middle"] == 1 and log["leaf"] == 3

            # Old ctx-a tap updates no longer touch leaf; ctx-b updates do!
            tap_a.set("stale-A")
            for _ in range(5):
                root.host.app.processEvents()
            assert lbl.text() == "hello-B"
            assert log["leaf"] == 3

            tap_b.set("hello-B-2")
            for _ in range(5):
                root.host.app.processEvents()
            assert lbl.text() == "hello-B-2"
            assert log["leaf"] == 4
        finally:
            root.close()

        # Verify 100% GRIP listener release after close()!
        drip_a = grok.query(MSG, ctx_a)
        drip_b = grok.query(MSG, ctx_b)
        assert not drip_a.has_subscribers()
        assert not drip_b.has_subscribers()
        """,
        extra_pythonpath=[grip_py_src, grip_pyrolyze_src],
    )


def test_qt_direct_native_fault_closes_the_root() -> None:
    _run_qt_direct(
        """
        import textwrap
        from PySide6.QtWidgets import QLabel

        from pyrolyze.compiler import load_transformed_namespace
        from pyrolyze_qt6.native_host import mount_root

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from pyrolyze.api import pyrolyze, use_state
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            @pyrolyze
            def app(ctrl):
                v, set_v = use_state(0)
                ctrl["set_v"] = set_v
                with Qt.CQMainWindow(windowTitle="w"):
                    Qt.CQLabel(f"v:{v}", objectName="lbl")
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_direct_fault_mod")
        ctrl = {"fault": False}
        root = mount_root(ns["app"], ctrl)
        store = root.context.app_context_store
        engine = root.context.engine
        original_patch = engine.direct_patch_props

        def faulty_patch(node, kind, props):
            if ctrl["fault"]:
                raise RuntimeError("forced native fault")
            return original_patch(node, kind, props)

        engine.direct_patch_props = faulty_patch
        try:
            ctrl["set_v"](1)
            for _ in range(5):
                root.host.app.processEvents()
            assert root.widget.findChild(QLabel, "lbl").text() == "v:1"

            ctrl["fault"] = True
            ctrl["set_v"](2)
            for _ in range(5):
                root.host.app.processEvents()
            assert root.context.retired_on_fault
            assert root.closed
            assert store._closed
            assert root.host.root_node is None
            assert root.widget is None
        finally:
            root.close()
        """
    )


def test_qt_direct_layout_direction_flip_keeps_child_state() -> None:
    _run_qt_direct(
        """
        import textwrap
        from PySide6.QtWidgets import QBoxLayout, QLabel

        from pyrolyze.compiler import load_transformed_namespace
        from pyrolyze_qt6.native_host import mount_root

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from PySide6.QtWidgets import QBoxLayout
            from pyrolyze.api import pyrolyze, use_state
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            @pyrolyze
            def counter(name, ctrl):
                n, set_n = use_state(0)
                ctrl["set_" + name] = set_n
                Qt.CQLabel(f"{name}:{n}", objectName=name)

            @pyrolyze
            def app(ctrl):
                horizontal, set_horizontal = use_state(False)
                ctrl["set_horizontal"] = set_horizontal
                direction = (
                    QBoxLayout.Direction.LeftToRight
                    if horizontal
                    else QBoxLayout.Direction.TopToBottom
                )
                with Qt.CQWidget(objectName="host_widget"):
                    with Qt.CQBoxLayout(direction, objectName="swap_layout"):
                        counter("first", ctrl)
                        with Qt.CQWidget(objectName="nested"):
                            with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom):
                                counter("second", ctrl)
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_direct_flip_state_mod")
        ctrl = {}
        root = mount_root(ns["app"], ctrl)

        def pump():
            for _ in range(5):
                root.host.app.processEvents()

        try:
            host_w = root.widget
            ctrl["set_first"](5)
            ctrl["set_second"](7)
            pump()
            old_layout = host_w.layout()
            assert host_w.findChild(QLabel, "first").text() == "first:5"

            ctrl["set_horizontal"](True)
            pump()
            new_layout = host_w.layout()
            assert new_layout is not old_layout
            assert new_layout.direction() == QBoxLayout.Direction.LeftToRight
            assert new_layout.count() == 2
            labels = {lbl.objectName(): lbl.text() for lbl in host_w.findChildren(QLabel)}
            assert labels == {"first": "first:5", "second": "second:7"}, labels

            # The preserved hooks are still live.
            ctrl["set_first"](6)
            pump()
            assert host_w.findChild(QLabel, "first").text() == "first:6"
        finally:
            root.close()
        """
    )


def test_qt_invalid_runtime_mode_allocates_no_host() -> None:
    env = dict(os.environ)
    env["QT_QPA_PLATFORM"] = "offscreen"
    env["PYROLYZE_RUNTIME_MODE"] = "bogus"
    script = textwrap.dedent(
        """
        import textwrap
        from PySide6.QtWidgets import QApplication

        from pyrolyze.compiler import load_transformed_namespace
        import pyrolyze_qt6.native_host as native_host

        SOURCE = textwrap.dedent('''
            #@pyrolyze
            from pyrolyze.api import pyrolyze
            from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

            @pyrolyze
            def app():
                Qt.CQLabel("x")
        ''').lstrip()
        ns = load_transformed_namespace(SOURCE, module_name="qt_bad_mode_mod")
        created = []
        original_create_host = native_host.create_host
        native_host.create_host = lambda: created.append(1) or original_create_host()
        try:
            native_host.mount_root(ns["app"])
        except ValueError as exc:
            assert "PYROLYZE_RUNTIME_MODE" in str(exc)
        else:
            raise AssertionError("expected ValueError")
        assert created == []
        assert QApplication.instance() is None
        """
    )
    result = subprocess.run(
        [sys.executable, "-c", script], env=env, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, f"--- stdout ---\n{result.stdout}\n--- stderr ---\n{result.stderr}"
