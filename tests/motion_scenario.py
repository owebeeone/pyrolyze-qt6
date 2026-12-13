#@pyrolyze
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QWidget
from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt as Keys, QEvent
from PySide6.QtWidgets import QFormLayout, QBoxLayout
from pyrolyze.api import MISSING
from PySide6.QtTest import QTest
from pyrolyze.api import app_context_override, keyed, mount, pyrolyze, use_state
from pyrolyze.motion import (
    BackgroundMotion, ButtonMotion, Curve, LayoutMotion, Mode, Motion, MotionPolicy, MOTION_POLICY,
)
from pyrolyze_qt6 import PySide6UiLibrary as Qt
from pyrolyze_qt6.native_host import mount_root
from pyrolyze_qt6 import motion as native


def palette(colour):
    p = QPalette()
    p.setColor(QPalette.ColorRole.Window, QColor(colour))
    return p


def expose(change):
    global update
    update = change


@pyrolyze
def row(k):
    Qt.CQPushButton(str(k), objectName=f"b{k}", minimumHeight=40, motion=Motion.DEFAULT)


@pyrolyze
def body(order, grid, colour):
    with Qt.CQWidget(minimumWidth=320, minimumHeight=270):
        with Qt.CQVBoxLayout():
            Qt.CQLabel("Colour", objectName="ink", autoFillBackground=True,
                       palette=palette(colour), motion=BackgroundMotion(duration_ms=400))
            with Qt.CQWidget(objectName="panel", minimumHeight=200):
                if grid:
                    with Qt.CQGridLayout():
                        for k in keyed(order, key=lambda item: item):
                            with mount(Qt.mounts.widget(row=order.index(k)//2, column=order.index(k)%2,
                                                        rowSpan=1, columnSpan=1)):
                                row(k)
                else:
                    with Qt.CQVBoxLayout():
                        for k in keyed(order, key=lambda item: item):
                            row(k)


@pyrolyze
def app(grid):
    state, change = use_state(((0, 1, 2, 3), Mode.NORMAL, "white"))
    order, mode, colour = state
    expose(change)
    with app_context_override[MOTION_POLICY](MotionPolicy(mode=mode)):
        with app_context_override[MOTION_POLICY](MotionPolicy(layout=LayoutMotion(duration_ms=400))):
            body(order, grid, colour)


def run(grid):
    root = mount_root(app, grid)
    try:
        root.host.show()
        QTest.qWait(100)
        window = root.widget
        button = window.findChild(QPushButton, "b0")
        panel = window.findChild(QWidget, "panel")
        ink = window.findChild(QLabel, "ink")
        initial = button.geometry()
        button.setFocus()
        update(((3, 2, 1, 0), Mode.NORMAL, "black"))
        QTest.qWait(90)
        mid = button.geometry()
        assert initial.y() < mid.y(), (initial, mid)
        assert window.findChild(QPushButton, "b0") is button
        assert 0 < ink.palette().color(QPalette.ColorRole.Window).red() < 255
        assert window.focusWidget() is button
        assert panel.childAt(mid.center()) is button
        actions = []
        button.clicked.connect(lambda: actions.append(1))
        QTest.mouseClick(panel.childAt(mid.center()), Keys.LeftButton)
        assert actions == [1]
        update(((0, 1, 2, 3), Mode.NORMAL, "white"))
        QTest.qWait(50)
        assert button.y() > initial.y()
        QTest.qWait(450)
        assert button.geometry() == initial
        update(((3, 2, 1, 0), Mode.NORMAL, "black"))
        QTest.qWait(80)
        update(((3, 2, 1, 0), Mode.REDUCED, "black"))
        QTest.qWait(45)
        end = button.geometry()
        assert end.y() > mid.y()
        assert ink.palette().color(QPalette.ColorRole.Window).red() > 0
        update(((3, 2, 1, 0), Mode.INSTANT, "black"))
        QTest.qWait(45)
        assert ink.palette().color(QPalette.ColorRole.Window).red() == 0
        assert button.geometry() == end
        update(((3, 2, 1), Mode.NORMAL, "white"))
        QTest.qWait(60)
        assert window.findChild(QPushButton, "b0") is None
        update(((0, 3, 2, 1), Mode.NORMAL, "white"))
        QTest.qWait(70)
        fresh = window.findChild(QPushButton, "b0")
        assert fresh is not None and fresh is not button
        assert fresh.y() > initial.y(), (fresh.geometry(), initial)
        QTest.qWait(440)
        assert fresh.geometry() == initial
        window.resize(window.width() + 180, window.height() + 90)
        QTest.qWait(60)
        progress = fresh.width()
        assert progress > initial.width(), (initial, fresh.geometry(), panel.geometry(), native._state(panel.layout()).moves.get(fresh), native._state(window.layout()).moves.get(panel))
        native.reduced_motion = lambda: True
        state = native._state(panel.layout())
        if hasattr(state, "accessibility"):
            state.accessibility.motionPreferenceChanged.emit(Keys.MotionPreference.ReducedMotion)
        else:
            state.refresh()
        assert fresh.width() > progress and not state.moves
        native.reduced_motion = lambda: False
        state.refresh()
        update(((1, 2, 3, 0), Mode.NORMAL, "black"))
        QTest.qWait(40)
    finally:
        root.close()
        QTest.qWait(60)


@pyrolyze
def controls():
    recipe, change = use_state(Motion.OFF)
    expose(change)
    with Qt.CQWidget():
        with Qt.CQHBoxLayout():
            Qt.CQPushButton("A", objectName="a", motion=recipe)
            Qt.CQPushButton("B", objectName="b")
            Qt.CQLabel("plain", objectName="plain")


@pyrolyze
def invalid():
    with app_context_override[MOTION_POLICY](None):
        Qt.CQLabel("invalid")


@pyrolyze
def wrong_family():
    Qt.CQLabel("wrong", motion=LayoutMotion())


@pyrolyze
def unsupported():
    with Qt.CQWidget():
        with Qt.CQStackedLayout(motion=Motion.DEFAULT):
            Qt.CQLabel("wrong")


def invalid_props():
    for component in (wrong_family, unsupported):
        try:
            root = mount_root(component)
        except Exception as error:
            assert "motion" in str(error), repr(error)
        else:
            root.close()
            raise AssertionError("invalid recipe accepted")


def inputs():
    policy = MotionPolicy(button=ButtonMotion())
    root = mount_root(controls, configure_store=lambda s: s.provide(MOTION_POLICY, policy))
    try:
        root.host.show()
        QTest.qWait(50)
        a = root.widget.findChild(QPushButton, "a")
        b = root.widget.findChild(QPushButton, "b")
        assert native._state(root.widget.findChild(QLabel, "plain")) is None
        assert native._state(a) is None or native._state(a).button is None
        assert native._state(b).button == ButtonMotion()
        update(MISSING)
        QTest.qWait(40)
        state = native._state(a)
        assert state.button == ButtonMotion()
        seen = []
        a.clicked.connect(lambda: seen.append("a"))
        a.setFocus()
        QTest.keyPress(a, Keys.Key_Space)
        assert state.feedback.amount > .2 and a.isDown()
        QTest.keyRelease(a, Keys.Key_Space)
        QTest.qWait(140)
        assert state.feedback.amount < .2 and seen == ["a"]
        QTest.mousePress(a, Keys.LeftButton)
        assert state.feedback.amount > .2
        QApplication.sendEvent(a, QEvent(QEvent.Type.WindowDeactivate))
        QTest.qWait(140)
        assert state.feedback.amount < .2
        a.setEnabled(False)
        QTest.qWait(30)
        assert state.feedback.amount == 0.
    finally:
        root.close()
        QTest.qWait(40)
    try:
        mount_root(invalid)
    except Exception as error:
        assert "MotionPolicy" in str(error), repr(error)
    else:
        raise AssertionError("null scope accepted")


@pyrolyze
def spring_panel(kind):
    order, change = use_state((0, 1, 2))
    expose(change)
    spring = LayoutMotion(curve=Curve.SPRING, duration_ms=550)
    with Qt.CQWidget(minimumWidth=360, minimumHeight=180):
        if kind == "form":
            with Qt.CQFormLayout(motion=spring):
                for k in keyed(order, key=lambda item: item):
                    with mount(Qt.mounts.widget(row=order.index(k), role=QFormLayout.SpanningRole)):
                        row(k)
        elif kind == "box":
            with Qt.CQBoxLayout(QBoxLayout.LeftToRight, motion=spring):
                for k in keyed(order, key=lambda item: item):
                    row(k)
        else:
            with Qt.CQHBoxLayout(motion=spring):
                for k in keyed(order, key=lambda item: item):
                    row(k)


def spring_test(kind):
    root = mount_root(spring_panel, kind)
    try:
        root.host.show()
        QTest.qWait(60)
        window = root.widget
        a = window.findChild(QPushButton, "b0")
        b = window.findChild(QPushButton, "b1")
        get = lambda widget: widget.y() if kind == "form" else widget.x()
        start = get(a)
        state = native._state(window.layout())
        update((2, 1, 0))
        QTest.qWait(85)
        mid = get(a)
        assert mid > start, (kind, start, mid, state.moves)
        update((0, 1, 2))
        QTest.qWait(35)
        assert any(state.moves[a].speed), kind
        QTest.qWait(580)
        assert get(a) == start
        a.setFocus()
        before = get(b)
        update((1, 2))
        QTest.qWait(50)
        assert window.focusWidget() is not a
        assert start < get(b) < before, (kind, start, get(b), before)
        QTest.qWait(570)
        assert get(b) == start
        update(())
        QTest.qWait(50)
        assert window.findChild(QPushButton) is None
    finally:
        root.close()
        QTest.qWait(35)


def exact_retarget():
    root = mount_root(spring_panel, "horizontal")
    try:
        root.host.show()
        QTest.qWait(75)
        window = root.widget
        a = window.findChild(QPushButton, "b0")
        initial = a.width()
        origin = window.width()
        window.resize(origin + 300, window.height())
        QTest.qWait(85)
        mid = a.width()
        assert initial < mid < initial + 100
        # The native target is exactly the displayed frame at interruption.
        window.resize(origin + (mid - initial) * 3, window.height())
        QTest.qWait(610)
        final = a.geometry()
        window.layout().invalidate()
        window.layout().activate()
        QTest.qWait(610)
        assert final == a.geometry(), (mid, final, a.geometry())
    finally:
        root.close()
        QTest.qWait(30)


@pyrolyze
def paint_panel():
    state, change = use_state(("white", 360))
    expose(change)
    colour, duration = state
    with app_context_override[MOTION_POLICY](MotionPolicy(background=BackgroundMotion(duration))):
        Qt.CQLabel("paint", autoFillBackground=True, palette=palette(colour))


def colour_test():
    root = mount_root(paint_panel)
    try:
        root.host.show()
        QTest.qWait(50)
        surface = root.widget
        state = native._state(surface)
        sources = state.binding.sources
        update(("black", 360))
        QTest.qWait(110)
        red = lambda: surface.palette().color(QPalette.Window).red()
        mid = red()
        assert 0 < mid < 255
        update(("black", 1300))
        QTest.qWait(55)
        assert 0 < red() <= mid, (mid, red())
        update(("white", 250))
        QTest.qWait(100)
        assert mid < red() < 255
        QTest.qWait(200)
        assert red() == 255
        update(("black", 700))
        QTest.qWait(40)
    finally:
        root.close()
        QTest.qWait(40)
    assert state.closed and not state.unsubscribe
    assert not any(source.has_subscribers() for source in sources)


def exercise():
    native.reduced_motion = lambda: False
    run(False)
    run(True)
    inputs()
    invalid_props()
    exact_retarget()
    colour_test()
    for kind in ("form", "box", "horizontal"):
        spring_test(kind)
