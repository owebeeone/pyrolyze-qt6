"""Exercise declarative Qt windows through a single mounted application root."""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap

import pytest


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_windows_render_close_confirmation_and_keep_siblings(mode: str) -> None:
    _run(mode, _SCENARIO)


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_standalone_portable_window_owns_children_and_allows_native_close(mode: str) -> None:
    _run(mode, _STANDALONE)


def _run(mode: str, source: str) -> None:
    result = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(source)],
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "PYROLYZE_RUNTIME_MODE": mode},
        capture_output=True,
        text=True,
        check=False,
        timeout=25,
    )
    assert result.returncode == 0, result.stdout + result.stderr


_SCENARIO = '''
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QPushButton

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_qt6.native_host import mount_root

namespace = load_transformed_namespace(
    """
from pyrolyze.api import mount, pyrolyze, use_state
from pyrolyze.windows import Window, WindowRoot, child_windows
from pyrolyze_qt6.generated_library import PySide6UiLibrary as W


@pyrolyze
def app(probe):
    document_open, set_document_open = use_state(True)
    close_requested, set_close_requested = use_state(False)
    preview_open, set_preview_open = use_state(False)
    center, set_center = use_state(True)
    probe["set_preview_open"] = set_preview_open
    probe["set_center"] = set_center

    def request_close():
        probe["close_requests"] += 1
        set_close_requested(True)

    with WindowRoot():
        if document_open:
            with Window("Document", center=center, on_close_requested=request_close):
                W.CQLabel("Unsaved document", minimumWidth=550, minimumHeight=420)
                with mount(child_windows):
                    Window("Inspector")
                    if close_requested:
                        with Window("Confirm"):
                            with W.CQWidget():
                                with W.CQVBoxLayout():
                                    W.CQPushButton("Cancel", on_clicked=lambda: set_close_requested(False))
                                    W.CQPushButton("Discard", on_clicked=lambda: set_document_open(False))
        Window("Peer")
        if preview_open:
            Window("Preview")
""",
    module_name="qt_declarative_windows",
)
probe = {"close_requests": 0}
root = mount_root(namespace["app"], probe)


def flush():
    for _ in range(6):
        root.host.app.processEvents()


def windows():
    return {w.windowTitle(): w for w in QApplication.topLevelWidgets() if w.isVisible()}


def click(window, label):
    button = next(b for b in window.findChildren(QPushButton) if b.text() == label)
    button.click()
    flush()


try:
    assert root.widget is None
    assert windows() == {}
    root.host.show()
    flush()
    initial = windows()
    assert set(initial) == {"Document", "Inspector", "Peer"}, set(initial)
    document, inspector, peer = (initial[name] for name in ("Document", "Inspector", "Peer"))
    assert root.windows == (document, peer)
    assert document.parentWidget() is None
    assert peer.parentWidget() is None
    assert inspector.isWindow()
    assert inspector.windowHandle().transientParent() is document.windowHandle()
    assert document.width() >= 550 and document.height() >= 420
    assert document.frameGeometry().center() == document.screen().availableGeometry().center()
    document.move(40, 60)
    flush()
    moved_position = document.pos()

    assert inspector.close()  # An omitted callback preserves immediate closing.
    assert not inspector.isVisible()
    assert probe["close_requests"] == 0
    probe["set_preview_open"](True)
    flush()
    assert set(windows()) == {"Document", "Peer", "Preview"}
    assert windows()["Peer"] is peer
    assert document.pos() == moved_position
    probe["set_center"](False)
    flush()
    assert document.pos() == moved_position
    probe["set_center"](True)
    flush()
    assert document.frameGeometry().center() == document.screen().availableGeometry().center()

    assert not document.close()
    flush()
    assert probe["close_requests"] == 1
    assert windows()["Document"] is document
    confirm = windows()["Confirm"]
    assert confirm.windowHandle().transientParent() is document.windowHandle()
    click(confirm, "Cancel")
    assert "Confirm" not in windows()
    assert windows()["Document"] is document

    assert not document.close()
    flush()
    click(windows()["Confirm"], "Discard")
    assert set(windows()) == {"Peer", "Preview"}
    assert windows()["Peer"] is peer
    assert probe["close_requests"] == 2

    assert peer.close()
    QTimer.singleShot(0, lambda: probe["set_preview_open"](False))
    watchdog = QTimer()
    watchdog.setSingleShot(True)
    watchdog.timeout.connect(lambda: root.host.app.exit(1))
    watchdog.start(2000)
    assert root.host.app.exec() == 0
    watchdog.stop()
    assert windows() == {}
finally:
    root.close()
    flush()
assert windows() == {}
'''


_STANDALONE = '''
from PySide6.QtWidgets import QApplication

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_qt6.native_host import mount_root

namespace = load_transformed_namespace(
    """
from pyrolyze.api import mount, pyrolyze, use_state
from pyrolyze.windows import Window, child_windows


@pyrolyze
def app(probe):
    guard_close, set_guard_close = use_state(True)
    min_width, set_min_width = use_state(300)
    probe["set_guard_close"] = set_guard_close
    probe["set_min_width"] = set_min_width

    def request_close():
        probe["close_requests"] += 1

    with Window(
        "Standalone", min_width=min_width, min_height=220,
        on_close_requested=request_close if guard_close else None,
    ):
        with mount(child_windows):
            Window("Owned")
""",
    module_name="qt_standalone_window",
)
probe = {"close_requests": 0}
root = mount_root(namespace["app"], probe)


def flush():
    for _ in range(6):
        root.host.app.processEvents()


def visible_titles():
    return {w.windowTitle() for w in QApplication.topLevelWidgets() if w.isVisible()}


try:
    assert root.windows == (root.widget,)
    root.host.show()
    assert visible_titles() == {"Standalone", "Owned"}
    assert (root.widget.minimumWidth(), root.widget.minimumHeight()) == (300, 220)
    probe["set_min_width"](520)
    flush()
    assert root.widget.width() >= 520
    assert (root.widget.minimumWidth(), root.widget.minimumHeight()) == (520, 220)
    probe["set_min_width"](0)
    flush()
    assert (root.widget.minimumWidth(), root.widget.minimumHeight()) == (0, 220)

    assert not root.widget.close()
    flush()
    assert probe["close_requests"] == 1

    probe["set_guard_close"](False)
    flush()
    assert root.widget.close()
    assert visible_titles() == set()
finally:
    root.close()
    flush()
assert probe["close_requests"] == 1
'''
