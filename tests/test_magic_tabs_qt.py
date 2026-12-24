"""Exercise the shared Magic Tabs binding through Qt's real window mounts."""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap

import pytest


@pytest.mark.parametrize("case", [
    "splitter", "crowded", "chooser-location", "strip_motion", "close_cursor",
    "round_trip", "replace_workbench", "no_outlet", "replace_float", "double_click_dock",
    "native_selection", "pointer_selection", "cancel_pointer", "reapply_selection",
    "native_drag", "overlay_join", "cancel_drag", "edge_split", "tab_chooser", "responsive", "shutdown_docked", "shutdown_floating",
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
from PySide6.QtGui import QMouseEvent, QWheelEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication, QLabel, QMenu, QPushButton, QProxyStyle, QStyle, QStyleFactory, QTabWidget, QToolButton, QWidget,
)

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze.magic_tabs import Applied, LayoutVariant, PaneGroup, Rejected, TabBinding, Workbench, WorkbenchDisposed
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
    return TabBinding("Inspector", ns["inspector"], context=context, context_label=request.descriptor, release=release)

def on_closed(event):
    reason = "disposed" if isinstance(event, WorkbenchDisposed) else "closed"
    events.append((reason, event.tab_id))

desk = Workbench(("left", "right"), bind, allow_detach=True, on_closed=on_closed)
controls = {}
root = None

def show(with_outlet=True):
    global root, app, window
    root = mount_root(ns["app"], desk, controls, with_outlet, configure_store=controls.get("configure"))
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

def tab_point(name, index, *, after=False):
    bar = pane(name).tabBar()
    rect = bar.tabRect(index)
    x = rect.right() - 3 if after else rect.left() + 3
    return bar.mapToGlobal(QPoint(x, rect.center().y()))

def drop_marker():
    return window.findChild(QWidget, "magic-tabs-drop-marker")

def order(region):
    return tuple(tab.id for item in desk.snapshot.regions if item.id == region for tab in item.tabs)

'''

_CASES = {
    "close_cursor": '''
desk = Workbench(("left", "right"), bind, closable_tabs=True)
open_inspector("a")
open_inspector("b")
show()
try:
    window.resize(1100, 430)
    flush()
    bar = pane("left").tabBar()
    for i in (0, 1):
        rect = bar.tabRect(i)
        target = QPoint(rect.right() - 15, rect.center().y())
        QTest.mouseMove(bar, target)
        assert bar.cursor().shape() == Qt.CursorShape.ArrowCursor
        QTest.mouseMove(bar, rect.center())
        assert bar.cursor().shape() == Qt.CursorShape.OpenHandCursor
    QTest.mouseMove(bar, target)
    QTest.mouseMove(window, window.rect().bottomRight() - QPoint(10, 10))
    assert bar.cursor().shape() == Qt.CursorShape.OpenHandCursor
finally:
    root.close()
''',
    "strip_motion": '''
from PySide6.QtWidgets import QTabBar
from pyrolyze.motion import MOTION_POLICY, LayoutMotion, MotionPolicy, Curve
from pyrolyze_qt6 import motion
motion.reduced_motion = lambda: False
policy = MotionPolicy(layout=LayoutMotion(Curve.EASE, 650))
controls["configure"] = lambda s: s.provide(MOTION_POLICY, policy)
a, b, c = (open_inspector(x) for x in ("a", "b", "c"))
show()
try:
    window.resize(1240, 430)
    QTest.qWait(120)
    bar = pane("left").tabBar()
    first = bar.tabRect(0)
    assert isinstance(desk.move(c, region="left", before=a), Applied)
    QTest.qWait(85)
    mid = bar.tabRect(0)
    assert first.x() < mid.x() < bar.tabRect(2).width() * 2, (first, mid)
    assert bar.tabAt(mid.center()) == 0
    assert QTabBar.tabAt(bar, mid.center()) != 0
    QTest.mousePress(bar, Qt.LeftButton, pos=mid.center())
    QTest.qWait(80)
    assert bar.tabRect(0) == mid
    QTest.mouseRelease(bar, Qt.LeftButton, pos=mid.center())
    flush()
    assert desk.presentation.active == c
    assert isinstance(desk.move(c, region="left"), Applied)
    # Sample the return animation after the tab has advanced past the
    # interrupted position. Timer delivery varies across native backends.
    from time import monotonic
    deadline = monotonic() + 0.65
    while bar.tabRect(2).x() <= mid.x() and monotonic() < deadline:
        QTest.qWait(10)
    assert mid.x() < bar.tabRect(2).x() < QTabBar.tabRect(bar, 2).x()
    QTest.qWait(680)
    assert bar.tabRect(2) == QTabBar.tabRect(bar, 2)
    assert isinstance(desk.move(a, region="right"), Applied)
    QTest.qWait(85)
    assert first.x() < bar.tabRect(0).x() < bar.tabRect(0).width()
    motion.reduced_motion = lambda: True
    motion._state(pane("left")).refresh()
    assert bar.tabRect(0) == QTabBar.tabRect(bar, 0)
    QTest.keyClick(bar, Qt.Key_Right)
    flush()
    assert bar.accessibleTabName(0)
    assert bar.tabRect(1) == QTabBar.tabRect(bar, 1)
    motion.reduced_motion = lambda: False
    motion._state(pane("left")).refresh()
    QTest.qWait(50)
    assert isinstance(desk.move(c, region="left", before=b), Applied)
    # A marker at x=0 is clipped before it can be painted in full. Wait for
    # an interior slot instead of assuming a frame was delivered after 50 ms.
    deadline = monotonic() + 0.5
    while not first.x() < bar.tabRect(1).x() < QTabBar.tabRect(bar, 1).x() and monotonic() < deadline:
        QTest.qWait(10)
    handle = window.windowHandle()
    target = bar.mapToGlobal(bar.tabRect(1).topLeft() + QPoint(8, 10))
    source = tab_point("right", 0)
    QTest.mousePress(handle, Qt.LeftButton, pos=handle.mapFromGlobal(source))
    QTest.mouseMove(handle, handle.mapFromGlobal(target))
    flush()
    marker = drop_marker()
    assert marker.isVisible()
    assert marker.mapToGlobal(marker.rect().center()).x() == target.x() - 8
    QTest.mouseRelease(handle, Qt.LeftButton, pos=handle.mapFromGlobal(target))
    flush()
    assert order("left") == (c, a, b)
finally:
    root.close()
''',
    "crowded": '''
desk = Workbench(("left", "right"), bind, allow_detach=True, on_closed=on_closed, show_tab_chooser=True)
show()
try:
    window.resize(460, 330)
    ids = [open_inspector("Same" if i < 2 else "Project " + str(i)) for i in range(14)]
    flush()
    left = pane("left")
    bar = left.tabBar()
    button = left.findChild(QToolButton, "magic-tabs-chooser")
    assert button.isVisible() and "14" in button.text()
    assert "Project 13" in button.toolTip() and "Project 13" in bar.tabToolTip(13)
    assert bar.tabToolTip(0) != bar.tabToolTip(1)
    assert bar.rect().intersects(bar.tabRect(13))
    assert bar.cursor().shape() == Qt.CursorShape.OpenHandCursor
    def has_accent(index):
        pixels = bar.grab().toImage()
        rect = bar.tabRect(index)
        scale = pixels.devicePixelRatio()
        return pixels.pixelColor(int(rect.center().x() * scale), int((rect.bottom() - 1) * scale)).name() == "#2688f2"
    assert has_accent(13)
    before = desk.snapshot
    button.click()
    flush()
    menu = left.findChild(QMenu, "magic-tabs-choices")
    assert len({action.text() for action in menu.actions()}) == 14
    assert menu.actions()[-1].isChecked()
    menu.setActiveAction(menu.actions()[1])
    flush()
    assert left.currentIndex() == 1 and desk.snapshot is before
    QTest.keyClick(menu, Qt.Key.Key_Return)
    flush()
    assert desk.presentation.active == ids[1] and left.currentIndex() == 1
    assert bar.rect().intersects(bar.tabRect(1))
    assert has_accent(1)
finally:
    root.close()
''',
    "chooser-location": '''
desk = Workbench(("left", "right"), bind, allow_detach=True, on_closed=on_closed, show_tab_chooser=True)
show()
try:
    window.resize(560, 380)
    first = open_inspector("A & B")
    open_inspector("Other")
    flush()
    left = pane("left")
    button = left.findChild(QToolButton, "magic-tabs-chooser")
    QTest.mouseClick(button, Qt.MouseButton.LeftButton)
    flush()
    menu = left.findChild(QMenu, "magic-tabs-choices")
    assert menu.isVisible() and menu.screen() is button.screen()
    assert menu.height() >= menu.actionGeometry(menu.actions()[0]).height() > 0
    assert "A && B" in menu.actions()[0].text()
    QTest.mouseClick(menu, Qt.MouseButton.LeftButton, pos=menu.actionGeometry(menu.actions()[0]).center())
    flush()
    assert desk.presentation.active == first and not menu.isVisible()
finally:
    root.close()
''',
    "splitter": '''
show()
try:
    window.resize(680, 400)
    open_inspector()
    open_inspector("Other", region="right")
    flush()
    grip = window.findChild(QWidget, "magic-tabs-splitter")
    assert grip is not None and grip.isVisible()
    from types import SimpleNamespace
    from pyrolyze_qt6.extensions.controls import DesktopGroup

    def colors(splitter):
        image = splitter.grab().toImage()
        return (image.pixelColor(1, 1).name(),
                image.pixelColor(image.width() // 2, image.height() // 2).name(),
                image.pixelColor(image.width() - 2, image.height() - 2).name())

    def hover(splitter, point):
        handle = window.windowHandle()
        QTest.mouseMove(handle, handle.mapFromGlobal(splitter.mapToGlobal(point)))
        flush()

    def check_feedback(splitter):
        size = splitter.size()
        hover(splitter, QPoint(-20, -20) + splitter.rect().center())
        cursor = Qt.SplitHCursor if size.width() < size.height() else Qt.SplitVCursor
        for scheme, base, ink, muted, accent in [
            ('light', '#f5f6f8', '#2b2e33', '#566174', '#4f7fe0'),
            ('light', '#fdf6e3', '#586e75', '#586e75', '#268bd2'),
            ('dark', '#2c2f34', '#d6d8dd', '#adb5c3', '#6f9bff'),
            ('dark', '#151a22', '#dde3ee', '#8b96aa', '#e2b04a'),
        ]:
            theme = SimpleNamespace(scheme=scheme, window=base, text=ink, muted=muted,
                                    accent=accent, on_accent='#111827')
            DesktopGroup.sync(window, SimpleNamespace(palette=theme))
            flush()
            rest = colors(splitter)
            assert rest[0] == rest[2] != rest[1]
            if scheme == "light":
                from PySide6.QtGui import QColor
                assert QColor(muted).lightness() < QColor(rest[0]).lightness() < 130
            for point in (QPoint(0, 0), splitter.rect().center(), splitter.rect().bottomRight()):
                hover(splitter, point)
                assert window.childAt(splitter.mapTo(window, point)) == splitter
                assert splitter.cursor().shape() == cursor
                assert colors(splitter) == (accent, theme.on_accent, accent)
            hover(splitter, splitter.rect().center() - QPoint(20, 20))
            assert colors(splitter) == rest and splitter.size() == size

    check_feedback(grip)
    origin = grip.mapToGlobal(grip.rect().center())
    old = pane("left").width()
    before = desk.snapshot
    def send(kind, delta):
        p = origin + QPoint(delta, 0)
        left, none = Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton
        app.sendEvent(grip, QMouseEvent(kind, QPointF(grip.mapFromGlobal(p)), QPointF(p),
                      none if kind == QEvent.Type.MouseMove else left,
                      none if kind == QEvent.Type.MouseButtonRelease else left, Qt.KeyboardModifier.NoModifier))
        flush()
    send(QEvent.Type.MouseButtonPress, 0)
    assert colors(grip) == ('#dde3ee', '#151a22', '#dde3ee')
    send(QEvent.Type.MouseMove, 72)
    assert pane("left").width() == old + 72 and desk.snapshot is before
    send(QEvent.Type.MouseButtonRelease, 72)
    assert pane("left").width() == old + 72 and desk.snapshot.tabs == before.tabs
    assert desk.snapshot.revision == before.revision + 1
    assert not grip.dragging
    check_feedback(grip)
    moved = open_inspector("lower")
    assert isinstance(desk.split(moved, region="left", edge="below"), Applied)
    flush()
    grip = next(g for g in window.findChildren(QWidget, "magic-tabs-splitter") if g.width() > g.height())
    check_feedback(grip)
    origin = grip.mapToGlobal(grip.rect().center())
    old = pane("left").height()
    for kind, dy in [(QEvent.MouseButtonPress, 0), (QEvent.MouseMove, 26), (QEvent.MouseButtonRelease, 26)]:
        p = origin + QPoint(0, dy)
        app.sendEvent(grip, QMouseEvent(kind, QPointF(grip.mapFromGlobal(p)), QPointF(p),
                      Qt.NoButton if kind == QEvent.MouseMove else Qt.LeftButton,
                      Qt.NoButton if kind == QEvent.MouseButtonRelease else Qt.LeftButton, Qt.NoModifier))
        flush()
    assert pane("left").height() == old + 26 and not grip.dragging
    check_feedback(grip)
finally:
    root.close()
''',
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
    "double_click_dock": '''
from pyrolyze_qt6.extensions._tab_drag import TabDrag

desk = Workbench(("left", "right"), bind, allow_detach=True, closable_tabs=True, on_closed=on_closed)
show()
try:
    tab_id = open_inspector()
    flush()
    edit(window).click()
    flush()
    for home in ("left", "right"):
        if home == "right":
            desk.move(tab_id, region=home)
            flush()
        assert isinstance(desk.detach(tab_id), Applied)
        flush()
        host, = desk.presentation.floating
        floating = next(w for w in QApplication.topLevelWidgets() if w.windowTitle() == "Inspector" and w.isVisible())
        header = QLabel("Drag to dock", floating)
        header.show()
        # The mounted workbench filters events on any header bound to this host.
        TabDrag(desk).bind_floating(header, host)
        QTest.mouseDClick(header, Qt.RightButton)
        QTest.mouseClick(header, Qt.LeftButton)
        flush()
        assert desk.presentation.floating == (host,)
        if home == "left":
            QTest.mouseDClick(header, Qt.LeftButton)
        else:
            # Native expanded captions can omit MouseButtonDblClick.
            QTest.mouseClick(header, Qt.LeftButton)
        flush()
        assert not desk.presentation.floating and order(home) == (tab_id,)
        assert edit(pane(home)).text() == "Edits: 1"
        assert ("closed", tab_id) not in events and ("release", tab_id) not in events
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
    from PySide6.QtWidgets import QLineEdit
    assert tabs.cornerWidget() is None
    flags = Qt.KeyboardModifier.MetaModifier if app.platformName() == "cocoa" else Qt.KeyboardModifier.ControlModifier
    editor = QLineEdit(tabs.currentWidget())
    editor.show()
    editor.setFocus()
    QTest.keyClick(editor, Qt.Key.Key_Tab, flags)
    assert_selected(second)
    flush()
    QTest.keyClick(edit(tabs.currentWidget()), Qt.Key.Key_Backtab, flags | Qt.KeyboardModifier.ShiftModifier)
    assert_selected(first)
    flush()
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

    "native_drag": '''
show()
try:
    window.resize(720, 360)
    inspector = open_inspector("edited")
    flush()
    edit(window).click()
    others = (open_inspector("first target", "right"), open_inspector("second target", "right"))
    flush()
    left = Qt.MouseButton.LeftButton
    handle = window.windowHandle()
    before = desk.snapshot
    source = tab_point("left", 0)
    target = tab_point("right", 1)
    bar = pane("right").tabBar()
    expected_x = bar.mapToGlobal(bar.tabRect(1).topLeft()).x()
    QTest.mousePress(handle, left, pos=handle.mapFromGlobal(source))
    QTest.mouseMove(handle, handle.mapFromGlobal(target))
    flush()
    marker = drop_marker()
    assert marker is not None and marker.isVisible()
    assert marker.mapToGlobal(marker.rect().center()).x() == expected_x
    assert bar.mapToGlobal(bar.tabRect(1).topLeft()).x() == expected_x
    assert desk.snapshot is before and order("left") == (inspector,)
    QTest.mouseRelease(handle, left, pos=handle.mapFromGlobal(target))
    flush()
    assert not marker.isVisible() and desk.snapshot.revision == before.revision + 1
    assert order("left") == () and order("right") == (others[0], inspector, others[1])
    assert desk.snapshot.active == inspector and pane("right").currentIndex() == 1
    assert edit(pane("right").currentWidget()).text() == "Edits: 1"

    source = tab_point("right", 1)
    target = tab_point("right", 0)
    QTest.mousePress(handle, left, pos=handle.mapFromGlobal(source))
    QTest.mouseMove(handle, handle.mapFromGlobal(target))
    flush()
    assert marker.isVisible()
    QTest.mouseRelease(handle, left, pos=handle.mapFromGlobal(target))
    flush()
    assert order("right") == (inspector, *others)
    assert pane("right").currentIndex() == 0

    source = tab_point("right", 0)
    empty = pane("left")
    target = empty.mapToGlobal(empty.rect().center())
    QTest.mousePress(handle, left, pos=handle.mapFromGlobal(source))
    QTest.mouseMove(handle, handle.mapFromGlobal(target))
    flush()
    assert marker.isVisible() and marker.size() == empty.size()
    QTest.mouseRelease(handle, left, pos=handle.mapFromGlobal(target))
    flush()
    assert order("left") == (inspector,) and order("right") == others
    assert edit(pane("left").currentWidget()).text() == "Edits: 1"
    assert pane("left").currentWidget().findChild(QLabel, "inspector-context").text() == "edited"
    assert events.count(("bind", inspector)) == 1 and ("release", inspector) not in events
finally:
    root.close()
''',
    "overlay_join": '''
show()
try:
    window.resize(720, 360)
    resident = open_inspector("resident")
    incoming = open_inspector("incoming", "right")
    flush()
    target = pane("left")
    drawer = QWidget(window)
    drawer.setAutoFillBackground(True)
    drawer.setGeometry(0, 0, 130, window.height())
    drawer.show()
    drawer.raise_()
    flush()
    handle = window.windowHandle()
    source = handle.mapFromGlobal(tab_point("right", 0))
    center = handle.mapFromGlobal(target.mapToGlobal(target.rect().center()))
    marker = drop_marker()

    def hover():
        QTest.mousePress(handle, Qt.LeftButton, pos=source)
        QTest.mouseMove(handle, center)
        flush()
        assert marker.isVisible() and marker.drop.incoming is not None
        assert not marker.visibleRegion().contains(QPoint(5, 50))

    # A drawer moving over a pending destination must invalidate the drop.
    hover()
    drawer.resize(target.width(), window.height())
    flush()
    QTest.mouseRelease(handle, Qt.LeftButton, pos=center)
    flush()
    assert order("right") == (incoming,) and not marker.isVisible()

    # Paint of the exposed outline suffices if the target itself is visible.
    drawer.resize(130, window.height())
    flush()
    hover()
    QTest.mouseRelease(handle, Qt.LeftButton, pos=center)
    flush()
    assert order("left") == (resident, incoming) and not marker.isVisible()
finally:
    root.close()
''',
    "cancel_drag": '''
show()
try:
    window.resize(720, 360)
    first = open_inspector("inactive source")
    second = open_inspector("active in source")
    open_inspector("first target", "right")
    open_inspector("second target", "right")
    flush()
    left = Qt.MouseButton.LeftButton
    no_button = Qt.MouseButton.NoButton
    handle = window.windowHandle()
    source = tab_point("left", 0)
    bar = pane("left").tabBar()
    target = tab_point("right", 0)
    other = tab_point("right", 1, after=True)
    before = desk.snapshot

    def send(kind, point, changed, held):
        event = QMouseEvent(kind, QPointF(bar.mapFromGlobal(point)), QPointF(point), changed, held,
                            Qt.KeyboardModifier.NoModifier)
        QApplication.sendEvent(bar, event)

    send(QEvent.Type.MouseButtonPress, source, left, left)
    send(QEvent.Type.MouseMove, target, no_button, left)
    flush()
    assert drop_marker().isVisible()
    send(QEvent.Type.MouseMove, other, no_button, left)
    send(QEvent.Type.MouseButtonRelease, other, left, no_button)
    flush()
    assert desk.snapshot is before and not drop_marker().isVisible()

    QTest.mousePress(handle, left, pos=handle.mapFromGlobal(source))
    QTest.mouseMove(handle, handle.mapFromGlobal(target))
    flush()
    assert drop_marker().isVisible() and desk.snapshot is before
    QTest.keyClick(handle, Qt.Key.Key_Escape)
    QTest.mouseRelease(handle, left, pos=handle.mapFromGlobal(target))
    flush()
    assert desk.snapshot is before and not drop_marker().isVisible()
    assert order("left") == (first, second) and pane("left").currentIndex() == 1

    send(QEvent.Type.MouseButtonPress, source, left, left)
    send(QEvent.Type.MouseMove, target, no_button, left)
    flush()
    assert drop_marker().isVisible()
    QApplication.sendEvent(bar, QEvent(QEvent.Type.UngrabMouse))
    send(QEvent.Type.MouseButtonRelease, target, left, no_button)
    flush()
    assert desk.snapshot is before and not drop_marker().isVisible()

    send(QEvent.Type.MouseButtonPress, source, left, left)
    send(QEvent.Type.MouseMove, target, no_button, left)
    flush()
    assert drop_marker().isVisible()
    window.resize(760, 360)
    flush()
    send(QEvent.Type.MouseButtonRelease, tab_point("right", 0), left, no_button)
    flush()
    assert desk.snapshot is before and not drop_marker().isVisible()

    source = tab_point("left", 0)
    target = tab_point("right", 0)
    send(QEvent.Type.MouseButtonPress, source, left, left)
    send(QEvent.Type.MouseMove, target, no_button, left)
    flush()
    assert drop_marker().isVisible()
    desk.select(first)
    selected = desk.snapshot
    send(QEvent.Type.MouseButtonRelease, target, left, no_button)
    flush()
    assert desk.snapshot is selected and order("left") == (first, second)
    assert pane("left").currentIndex() == 0 and not drop_marker().isVisible()
finally:
    root.close()
''',
    "edge_split": '''
show()
try:
    window.resize(741, 363)
    inspector = open_inspector("edited", "left")
    resident = open_inspector("resident", "right")
    flush()
    edit(pane("left")).click()
    flush()
    source_bounds = pane("left").geometry()
    target = pane("right")
    old = target.geometry()
    handle = window.windowHandle()
    source = tab_point("left", 0)
    point = target.mapToGlobal(QPoint(target.width() - 3, target.height() // 2))
    button = Qt.MouseButton.LeftButton
    before = desk.snapshot
    QTest.mousePress(handle, button, pos=handle.mapFromGlobal(source))
    outside = window.mapToGlobal(QPoint(window.width() + 70, 150))
    QTest.mouseMove(handle, handle.mapFromGlobal(outside))
    flush()
    badge, = (w for w in QApplication.topLevelWidgets() if w.objectName() == "magic-tabs-drag-badge")
    assert badge.isVisible() and not badge.isActiveWindow()
    frame = badge.frameGeometry()
    assert min(abs(frame.left() - outside.x()), abs(frame.right() - outside.x())) <= 16
    assert abs(frame.center().y() - outside.y()) <= 32
    QTest.mouseMove(handle, handle.mapFromGlobal(point))
    flush()
    marker = drop_marker()
    guides, = (w for w in QApplication.allWidgets() if w.objectName() == "magic-tabs-drag-guides")
    assert guides.isVisible() and "Inspector" in guides.feedback.badge.text
    assert len(guides.feedback.zones) == 5 and guides.feedback.active.edge == "right"
    assert marker.isVisible() and marker.geometry() == old
    assert desk.snapshot is before and target.geometry() == old
    QTest.mouseRelease(handle, button, pos=handle.mapFromGlobal(point))
    flush()
    assert not guides.isVisible() and guides.feedback is None
    assert not badge.isVisible()
    after = desk.snapshot
    new, = (region.id for region in after.regions if region.id not in ("left", "right"))
    assert order("right") == (resident,) and order(new) == (inspector,)
    assert after.revision == before.revision + 1 and after.active == inspector
    left_width = (old.width() - 4) // 2
    assert pane("left").geometry() == source_bounds
    assert pane("right").geometry().getRect() == (old.x(), old.y(), left_width, old.height())
    assert pane(new).geometry().getRect() == (
        old.x() + left_width + 4, old.y(), old.width() - 4 - left_width, old.height(),
    )
    assert edit(pane(new).currentWidget()).text() == "Edits: 1"
    assert events.count(("bind", inspector)) == 1
finally:
    root.close()
''',
    "tab_chooser": '''
desk = Workbench(("left", "right"), bind, allow_detach=True, on_closed=on_closed, show_tab_chooser=True)
show()
try:
    window.resize(420, 320)
    first = open_inspector("Project 1")
    for j in range(2, 10):
        active = open_inspector(f"Project {j}")
    flush()
    left = pane("left")
    chooser = left.findChild(QToolButton, "magic-tabs-chooser")
    assert chooser is not None and chooser.isVisible()
    before = desk.snapshot
    chooser.click()
    flush()
    menu = left.findChild(QMenu, "magic-tabs-choices")
    assert menu.isVisible() and len(menu.actions()) == 9
    assert "Project 1" in menu.actions()[0].text() and menu.actions()[-1].isChecked()
    menu.setActiveAction(menu.actions()[0])
    flush()
    assert desk.snapshot is before and left.currentIndex() == 0
    QApplication.sendEvent(menu, QEvent(QEvent.Type.Leave))
    flush()
    assert menu.isVisible() and desk.snapshot is before and left.currentIndex() == 8
    menu.hovered.emit(menu.actions()[0])
    assert left.currentIndex() == 0
    QTest.keyClick(menu, Qt.Key.Key_Escape)
    flush()
    assert not menu.isVisible() and desk.snapshot is before and left.currentIndex() == 8

    chooser.click()
    flush()
    menu.setActiveAction(menu.actions()[0])
    QTest.keyClick(menu, Qt.Key.Key_Return)
    flush()
    assert desk.snapshot.active == first and desk.snapshot.revision == before.revision + 1
    assert left.currentIndex() == 0 and not menu.isVisible()
finally:
    root.close()
''',
    "responsive": '''
desk = Workbench(("left", "right"), bind, allow_detach=True, on_closed=on_closed, show_tab_chooser=True, responsive=(
    LayoutVariant("wide", PaneGroup(("left", "right")), "right", min_width=560),
    LayoutVariant("narrow", "single", "single"),
))
show()
try:
    window.resize(760, 380)
    flush()
    inspector = open_inspector("Edited inspection", "left")
    other = open_inspector("Other inspection", "right")
    flush()
    edit(pane("left").currentWidget()).click()
    desk.split(inspector, region="right", edge="below")
    split_home, = (region.id for region in desk.snapshot.regions if region.id not in ("left", "right"))
    desk.detach(inspector)
    flush()
    floating = next(w for w in QApplication.topLevelWidgets() if w.windowTitle() == "Inspector" and w.isVisible())
    assert edit(floating).text() == "Edits: 1"
    floating.close()
    flush()
    before = desk.snapshot
    assert edit(pane(split_home).currentWidget()).text() == "Edits: 1"
    window.resize(390, 380)
    flush()
    assert desk.snapshot is before and pane(split_home) is None
    narrow = pane("single")
    assert narrow.count() == 2 and narrow.currentWidget().findChild(QLabel, "inspector-context").text() == "Edited inspection"

    chooser = narrow.findChild(QToolButton, "magic-tabs-chooser")
    chooser.click()
    flush()
    menu = narrow.findChild(QMenu, "magic-tabs-choices")
    action = next(action for action in menu.actions() if "Other inspection" in action.text())
    menu.setActiveAction(action)
    QTest.keyClick(menu, Qt.Key.Key_Return)
    flush()
    assert desk.snapshot.active == other
    window.resize(760, 380)
    flush()
    assert pane("single") is None and desk.presentation.docking_layout == before.docking_layout
    assert edit(pane(split_home).currentWidget()).text() == "Edits: 1"
    assert events.count(("bind", inspector)) == 1 and ("release", inspector) not in events
    desk.close(inspector)
    flush()
    assert events.count(("release", inspector)) == 1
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
