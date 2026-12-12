"""Exercise the shared Magic Tabs binding through Qt's real window mounts."""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap

import pytest


@pytest.mark.parametrize("case", [
    "round_trip", "replace_workbench", "no_outlet", "replace_float",
    "native_selection", "pointer_selection", "cancel_pointer", "reapply_selection",
    "shutdown_docked", "shutdown_floating",
])
def test_inspector_tab_lifetime_across_qt_hosts(case: str) -> None:
    result = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(_HARNESS + _CASES[case])],
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "PYROLYZE_RUNTIME_MODE": "transactional"},
        capture_output=True,
        text=True,
        check=False,
        timeout=25,
    )
    assert result.returncode == 0, result.stdout + result.stderr


_HARNESS = '''
from PySide6.QtCore import QCoreApplication, QEvent, QPoint, QPointF, QTimer, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QProxyStyle, QStyle, QStyleFactory, QTabWidget, QWidget

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze.magic_tabs import Applied, Rejected, TabBinding, Workbench, WorkbenchDisposed
from pyrolyze_qt6.native_host import mount_root

source = """
from pyrolyze.api import advertise_mount, keyed, mount, mount_key, pyrolyze, use_state
from pyrolyze.magic_tabs import Arrangement, FloatingOutlet, Workbench, WorkbenchView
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
def dock_only(desk: Workbench, state: Arrangement):
    with Window("Dock only"):
        with DockedTabs(desk, state):
            for region in keyed(state.regions, key=lambda region: region.id):
                for tab in keyed(region.tabs, key=lambda tab: tab.id):
                    advertise_mount(tab.mount_name, target=mount_key(tab.mount_name), expose=True)


@pyrolyze
def surface(desk: Workbench, state: Arrangement):
    with Window("Magic Tabs fixture"):
        with DockedTabs(desk, state):
            for region in keyed(state.regions, key=lambda region: region.id):
                for tab in keyed(region.tabs, key=lambda tab: tab.id):
                    advertise_mount(tab.mount_name, target=mount_key(tab.mount_name), expose=True)
        with mount(child_windows):
            FloatingOutlet(desk)
            for item in keyed(state.floating, key=lambda item: item):
                with FloatingTab(desk, item):
                    advertise_mount(item.tab.mount_name, target=mount_key(item.tab.mount_name), expose=True)


@pyrolyze
def app(desk: Workbench, controls, with_outlet):
    current, set_workbench = use_state(desk)
    controls["replace"] = set_workbench
    with WindowRoot():
        if with_outlet:
            WorkbenchView(current, surface)
        else:
            WorkbenchView(current, dock_only)
"""
ns = load_transformed_namespace(source, module_name="magic_tabs_qt_fixture")
events = []
mounted = set()

def bind(request):
    tab_id = request.tab_id
    events.append(("bind", tab_id))
    owned_widgets = set()

    def mount(widget):
        events.append(("mount", tab_id))
        mounted.add(widget)
        owned_widgets.add(widget)

    def unmount(widget):
        events.append(("unmount", tab_id))
        mounted.remove(widget)
        owned_widgets.remove(widget)

    def release():
        assert not owned_widgets, "binding released while its Inspector native content was still mounted"
        events.append(("release", tab_id))

    context = {"value": request.descriptor, "mount": mount, "unmount": unmount}
    return TabBinding("Inspector", ns["inspector"], context=context, release=release)

def on_closed(event):
    reason = "disposed" if isinstance(event, WorkbenchDisposed) else "closed"
    events.append((reason, event.tab_id))

desk = Workbench(("left", "right"), bind, allow_detach=True, on_closed=on_closed)
controls = {}
root = None

def show(with_outlet=True):
    global root, app, window
    root = mount_root(ns["app"], desk, controls, with_outlet)
    root.host.show()
    app = root.host.app
    window = root.windows[0]

def flush():
    for _ in range(8):
        app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

def open_inspector(descriptor="Loan 842", region="left"):
    result = desk.open(descriptor, region=region)
    assert isinstance(result, Applied) and result.tab_id is not None, result
    return result.tab_id

def edit(host):
    return host.findChild(QPushButton, "inspector-edit")

def pane(name):
    return window.findChild(QTabWidget, name)

'''

_CASES = {
    "round_trip": '''
show()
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
,
    "replace_workbench": '''
show()
tab_id = open_inspector("first")
try:
    flush()
    edit(window).click()
    flush()
    assert edit(window).text() == "Edits: 1"
    successor = Workbench(("left", "right"), bind, allow_detach=True, on_closed=on_closed)
    replacement = successor.open("second", region="left")
    assert isinstance(replacement, Applied) and replacement.tab_id == tab_id
    controls["replace"](successor)
    flush()
    assert desk.snapshot.tabs == ()
    assert events.count(("release", tab_id)) == 1
    assert len(mounted) == 1
    window = root.windows[0]
    assert window.findChild(QLabel, "inspector-context").text() == "second"
    assert edit(window).text() == "Edits: 0"
    successor.close(tab_id)
    flush()
    assert events.count(("release", tab_id)) == 2 and not mounted
finally:
    root.close()
''',
    "no_outlet": '''
show(with_outlet=False)
try:
    tab_id = open_inspector()
    flush()
    before = desk.snapshot
    assert isinstance(desk.detach(tab_id), Rejected)
    flush()
    assert desk.snapshot is before and pane("left").count() == 1
finally:
    root.close()
''',
    "replace_float": '''
show()
try:
    tab_id = open_inspector()
    flush()
    assert isinstance(desk.detach(tab_id), Applied)
    flush()
    original = next(w for w in QApplication.topLevelWidgets() if w.windowTitle() == "Inspector" and w.isVisible())
    edit(original).click()
    flush()
    desk.move(tab_id, region="right")
    desk.detach(tab_id)
    original.close()
    flush()
    replacement = next(w for w in QApplication.topLevelWidgets() if w.windowTitle() == "Inspector" and w.isVisible())
    assert replacement is not original and desk.snapshot.floating[0].home == "right"
    assert edit(replacement).text() == "Edits: 1"
    replacement.close()
    flush()
    assert pane("right").count() == 1 and desk.snapshot.floating == ()
finally:
    root.close()
''',
    "native_selection": '''
show()
try:
    first = open_inspector("first")
    second = open_inspector("second")
    third = open_inspector("third", "right")
    flush()
    tabs = pane("left")
    bar = tabs.tabBar()

    def assert_selected(tab):
        assert desk.snapshot.regions[0].selected == tab and desk.snapshot.active == tab

    bar.setFocus()
    QTest.keyClick(bar, Qt.Key.Key_Left)
    assert_selected(first)
    flags = Qt.KeyboardModifier.ControlModifier
    QTest.keyClick(tabs, Qt.Key.Key_Tab, flags)
    assert_selected(second)
    flush()

    updates = []
    tabs.currentChanged.connect(updates.append)
    desk.select(first)
    QCoreApplication.sendPostedEvents(root.poster, QEvent.Type.MetaCall)
    current = tabs.currentIndex()
    assert tabs.currentIndex() == 1
    QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=bar.tabRect(1).center())
    assert_selected(second)
    flush()
    assert tabs.currentIndex() == current and 0 not in updates

    desk.move(first, region="right")
    desk.select(third)
    before = desk.snapshot
    QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=bar.tabRect(0).center())
    assert desk.snapshot is before
    QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=bar.tabRect(1).center())
    assert_selected(second)
    revision = desk.snapshot.revision
    flush()
    assert desk.snapshot.revision == revision
    assert pane("right").currentWidget().findChild(QLabel, "inspector-context").text() == "third"
finally:
    root.close()
''',
    "pointer_selection": '''
class WheelStyle(QProxyStyle):
    def styleHint(self, hint, *args):
        if hint == QStyle.StyleHint.SH_TabBar_AllowWheelScrolling:
            return 1
        return super().styleHint(hint, *args)

show()
try:
    first = open_inspector("first")
    second = open_inspector("second")
    flush()
    managed = pane("left")
    stock = QTabWidget()
    stock.addTab(QWidget(), "first")
    stock.addTab(QWidget(), "second")
    stock.setCurrentIndex(1)
    stock.show()
    flush()
    before = desk.snapshot
    for tabs in (stock, managed):
        bar = tabs.tabBar()
        style = WheelStyle()
        style.setParent(bar)
        bar.setStyle(style)
        QTest.mouseClick(bar, Qt.MouseButton.RightButton, pos=bar.tabRect(0).center())
        flush()
        assert tabs.currentIndex() == 1
    assert desk.snapshot is before

    for tabs in (stock, managed):
        bar = tabs.tabBar()
        point = bar.tabRect(1).center()
        wheel = QWheelEvent(QPointF(point), QPointF(bar.mapToGlobal(point)), QPoint(), QPoint(0, 120),
                            Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                            Qt.ScrollPhase.NoScrollPhase, False)
        QApplication.sendEvent(bar, wheel)
        flush()
        assert tabs.currentIndex() == 0
    assert desk.snapshot.regions[0].selected == first and desk.snapshot.active == first
    assert desk.snapshot.revision == before.revision + 1

    desk.select(second)
    revision = desk.snapshot.revision
    flush()
    assert managed.currentIndex() == 1 and desk.snapshot.revision == revision

    toolbar_tab = open_inspector("right", "right")
    flush()
    assert desk.snapshot.active == toolbar_tab
    QTest.mouseClick(managed.tabBar(), Qt.MouseButton.LeftButton, pos=managed.tabBar().tabRect(1).center())
    assert desk.snapshot.active == second
finally:
    root.close()
''',
    "cancel_pointer": '''
class ReleaseStyle(QProxyStyle):
    def styleHint(self, hint, *args):
        if hint == QStyle.StyleHint.SH_TabBar_SelectMouseType:
            return QEvent.Type.MouseButtonRelease.value
        return super().styleHint(hint, *args)

show()
try:
    open_inspector("first")
    second = open_inspector("second")
    right = open_inspector("right", "right")
    flush()
    tabs = pane("left")
    bar = tabs.tabBar()
    style = QStyleFactory.create("macOS") or ReleaseStyle()
    style.setParent(bar)
    bar.setStyle(style)
    assert tabs.currentIndex() == 1
    before = desk.snapshot
    assert before.active == right
    left = Qt.MouseButton.LeftButton
    source = bar.tabRect(0).center()
    target = bar.tabRect(1).center()

    QTest.mousePress(bar, left, pos=source)
    QTest.mouseMove(bar, target)
    QTest.mouseRelease(bar, left, pos=target)
    flush()
    assert desk.snapshot is before and tabs.currentIndex() == 1

    QTest.mouseClick(bar, left, pos=target)
    flush()
    assert desk.snapshot.revision == before.revision + 1 and desk.snapshot.active == second
    assert tabs.currentIndex() == 1
finally:
    root.close()
''',
    "reapply_selection": '''
show()
try:
    first = open_inspector("first")
    second = open_inspector("second")
    desk.select(first)
    flush()
    tabs = pane("left")
    assert tabs.currentWidget().findChild(QLabel, "inspector-context").text() == "first"

    desk.move(first, region="left")
    before = desk.snapshot
    flush()
    assert before.regions[0].tabs[0].id == second
    assert tabs.currentWidget().findChild(QLabel, "inspector-context").text() == "first"
    assert desk.snapshot is before and before.active == first

    third = open_inspector("third")
    flush()
    desk.move(second, region="right")
    before = desk.snapshot
    bar = tabs.tabBar()
    QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=bar.tabRect(0).center())
    flush()
    assert tabs.currentWidget().findChild(QLabel, "inspector-context").text() == "third"
    assert desk.snapshot is before and before.regions[0].selected == third
finally:
    root.close()
''',

}
_shutdown = '''
show()
tab_id = open_inspector()
flush()
{detach}
try:
    QTimer.singleShot(0, app.exit)
    root.host.exec()
finally:
    root.close()
assert events[-3:] == [("unmount", tab_id), ("release", tab_id), ("disposed", tab_id)]
assert not mounted
'''
_CASES["shutdown_docked"] = _shutdown.format(detach="")
_CASES["shutdown_floating"] = _shutdown.format(detach="desk.detach(tab_id)\nflush()")
