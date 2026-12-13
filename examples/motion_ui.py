#@pyrolyze
"""Native layout continuity, button feedback and a bounded palette transition."""

from PySide6.QtGui import QColor, QPalette

from pyrolyze.api import app_context_override, keyed, mount, pyrolyze, use_state
from pyrolyze.motion import (
    MOTION_POLICY, BackgroundMotion, ButtonMotion, Curve, LayoutMotion, Mode, Motion, MotionPolicy,
)
from pyrolyze_qt6 import PySide6UiLibrary as Qt
from pyrolyze_qt6.motion import reduced_motion


def banner(accent: bool) -> QPalette:
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#99e4ce" if accent else "#d6e5ff"))
    palette.setColor(QPalette.WindowText, QColor("#102439"))
    return palette


def status(mode: Mode, spring: bool) -> str:
    if mode == Mode.INSTANT:
        return "Instant"
    if reduced_motion():
        return "Reduced by system preference"
    if mode == Mode.REDUCED:
        return "Reduced"
    return "Spring" if spring else "Ease"


@pyrolyze
def tile(number: int, select) -> None:
    clicks, change = use_state(0)
    Qt.CQPushButton(
        f"Item {number}  ·  {clicks} clicks", minimumHeight=44, objectName=f"tile{number}",
        on_clicked=lambda: (change(clicks + 1), select(number)),
    )


@pyrolyze
def motion_demo() -> None:
    items, arrange = use_state((1, 2, 3, 4))
    mode, set_mode = use_state(Mode.NORMAL)
    spring, set_spring = use_state(False)
    grid, set_grid = use_state(False)
    accent, paint = use_state(False)
    slow, set_slow = use_state(False)
    policy = MotionPolicy(
        mode=mode, button=ButtonMotion(),
        layout=LayoutMotion(curve=Curve.SPRING if spring else Curve.EASE,
                            duration_ms=950 if slow else None),
    )
    with app_context_override[MOTION_POLICY](policy):
        with Qt.CQWidget(windowTitle="PyRolyze motion", minimumWidth=520, minimumHeight=460):
            with Qt.CQVBoxLayout(motion=Motion.OFF):
                Qt.CQLabel(
                    f"  {status(mode, spring)}   ·   Click an item to bring it to the top",
                    minimumHeight=42, autoFillBackground=True, palette=banner(accent),
                    motion=BackgroundMotion(duration_ms=550 if slow else 180),
                )
                with Qt.CQHBoxLayout(motion=Motion.OFF):
                    Qt.CQPushButton("Ease", on_clicked=lambda: (set_mode(Mode.NORMAL), set_spring(False)))
                    Qt.CQPushButton("Spring", on_clicked=lambda: (set_mode(Mode.NORMAL), set_spring(True)))
                    Qt.CQPushButton("Reduced", on_clicked=lambda: set_mode(Mode.REDUCED))
                    Qt.CQPushButton("Instant", on_clicked=lambda: set_mode(Mode.INSTANT))
                    Qt.CQCheckBox("Slow", checked=slow, on_clicked=lambda: set_slow(not slow))
                with Qt.CQHBoxLayout(motion=Motion.OFF):
                    Qt.CQPushButton("Reverse", on_clicked=lambda: (arrange(items[::-1]), paint(not accent)))
                    Qt.CQPushButton("Add", enabled=len(items) < 8,
                                     on_clicked=lambda: arrange((max(items) + 1, *items)))
                    Qt.CQPushButton("Remove", enabled=len(items) > 1,
                                     on_clicked=lambda: arrange(items[1:]))
                    Qt.CQPushButton("Use box" if grid else "Use grid", on_clicked=lambda: set_grid(not grid))
                    Qt.CQPushButton("Colour", on_clicked=lambda: paint(not accent))
                with Qt.CQWidget():
                    if grid:
                        with Qt.CQGridLayout():
                            for k in keyed(items, key=lambda n: n):
                                with mount(Qt.mounts.widget(row=items.index(k) // 2, column=items.index(k) % 2,
                                                            rowSpan=1, columnSpan=1)):
                                    tile(k, lambda n: arrange((n, *[x for x in items if x != n])))
                    else:
                        with Qt.CQVBoxLayout():
                            for k in keyed(items, key=lambda n: n):
                                tile(k, lambda n: arrange((n, *[x for x in items if x != n])))
