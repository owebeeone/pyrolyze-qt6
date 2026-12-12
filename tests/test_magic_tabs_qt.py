"""Exercise the shared Magic Tabs binding through Qt's real window mounts."""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap


def test_inspector_tab_lifetime_across_qt_hosts() -> None:
    result = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(_SCENARIO)],
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "PYROLYZE_RUNTIME_MODE": "transactional"},
        capture_output=True,
        text=True,
        check=False,
        timeout=25,
    )
    assert result.returncode == 0, result.stdout + result.stderr


_SCENARIO = '''
from functools import partial

from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QTabWidget

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze.magic_tabs import Applied, TabBinding, Workbench, WorkbenchDisposed
from pyrolyze_qt6.native_host import mount_root

source = """
from functools import partial

from pyrolyze.api import advertise_mount, keyed, mount, mount_key, pyrolyze, use_state
from pyrolyze.magic_tabs import Arrangement, Workbench, WorkbenchView
from pyrolyze.windows import Window, WindowRoot, child_windows
from pyrolyze_qt6 import PySide6UiLibrary as Q
from pyrolyze_qt6.extensions.magic_tabs import DockedTabs, FloatingTab


@pyrolyze
def inspector(context):
    edits, set_edits = use_state(0)
    with Q.CQWidget():
        with Q.CQVBoxLayout():
            Q.CQLabel(context["value"], objectName="inspector-context")
            Q.CQPushButton(f"Edits: {edits}", objectName="inspector-edit", on_clicked=lambda: set_edits(edits + 1),
                           on_mount=context["mount"], on_unmount=context["unmount"])


@pyrolyze
def surface(desk: Workbench, state: Arrangement):
    with Window("Magic Tabs fixture"):
        with DockedTabs(desk, state):
            for region in keyed(state.regions, key=lambda region: region.id):
                for tab in keyed(region.tabs, key=lambda tab: tab.id):
                    advertise_mount(tab.mount_name, target=mount_key(tab.mount_name), expose=True)
        with mount(child_windows):
            for item in keyed(state.floating, key=lambda item: item.tab.id):
                with FloatingTab(desk, item):
                    advertise_mount(item.tab.mount_name, target=mount_key(item.tab.mount_name), expose=True)


@pyrolyze
def app(desk: Workbench):
    with WindowRoot():
        WorkbenchView(desk, surface)
"""
ns = load_transformed_namespace(source, module_name="magic_tabs_qt_fixture")
events = []
mounted = set()

def bind(request):
    tab_id = request.tab_id
    events.append(("bind", tab_id))

    def mount(widget):
        events.append(("mount", tab_id))
        mounted.add(widget)

    def unmount(widget):
        events.append(("unmount", tab_id))
        mounted.remove(widget)

    def release():
        assert not mounted, "binding released while Inspector native content was still mounted"
        events.append(("release", tab_id))

    context = {"value": request.descriptor, "mount": mount, "unmount": unmount}
    return TabBinding("Inspector", ns["inspector"], context=context, release=release)

def on_closed(event):
    reason = "disposed" if isinstance(event, WorkbenchDisposed) else "closed"
    events.append((reason, event.tab_id))

desk = Workbench(("left", "right"), bind, allow_detach=True, on_closed=on_closed)
root = mount_root(ns["app"], desk)
root.host.show()
app = root.host.app
window = root.windows[0]

def flush():
    for _ in range(8):
        app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

def open_inspector():
    result = desk.open("Loan 842", region="left")
    assert isinstance(result, Applied) and result.tab_id is not None, result
    return result.tab_id

def edit(host):
    return host.findChild(QPushButton, "inspector-edit")

def pane(name):
    return window.findChild(QTabWidget, name)

try:
    flush()
    skipped = open_inspector()
    desk.close(skipped)
    flush()
    assert events == [("bind", skipped), ("release", skipped), ("closed", skipped)]
    assert edit(window) is None

    tab_id = open_inspector()
    flush()
    assert pane("left").tabText(0) == "Inspector"
    assert window.findChild(QLabel, "inspector-context").text() == "Loan 842"
    edit(window).click()
    flush()
    assert edit(window).text() == "Edits: 1"

    assert isinstance(desk.move(tab_id, region="right"), Applied)
    flush()
    assert pane("left").count() == 0 and pane("right").tabText(0) == "Inspector"
    assert edit(window).text() == "Edits: 1"

    assert isinstance(desk.detach(tab_id), Applied)
    flush()
    floating = next(w for w in QApplication.topLevelWidgets() if w.windowTitle() == "Inspector" and w.isVisible())
    assert floating.windowHandle().transientParent() is window.windowHandle()
    assert edit(floating).text() == "Edits: 1"
    edit(floating).click()
    floating.close()
    flush()
    assert pane("right").tabText(0) == "Inspector"
    assert edit(window).text() == "Edits: 2"
    assert events.count(("bind", tab_id)) == 1
    assert ("release", tab_id) not in events

    assert isinstance(desk.move(tab_id, region="left"), Applied)
    assert isinstance(desk.close(tab_id), Applied)
    flush()
    assert pane("left").count() == 0 and pane("right").count() == 0
    assert events[-2:] == [("release", tab_id), ("closed", tab_id)]
    assert events.count(("release", tab_id)) == 1

    last = open_inspector()
    flush()
    root.close()
    flush()
    assert events[-2:] == [("release", last), ("disposed", last)]
    assert not mounted
finally:
    root.close()
'''
