"""Qt presentation for PyRolyze motion. All writes run on the GUI thread."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
import sys
from time import perf_counter
from typing import Any
from weakref import ref

import shiboken6
from PySide6.QtCore import QEvent, QObject, QRect, QSettings, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPalette, QPen
from PySide6.QtWidgets import (
    QAbstractButton, QApplication, QBoxLayout, QFormLayout, QGridLayout, QLayout, QTabWidget, QWidget,
)
from pyrolyze.api import MISSING
from pyrolyze.motion import (
    BackgroundMotion, ButtonMotion, LayoutMotion, Mode, Motion, MotionPolicy, _Binding,
)


@cache
def _mac_accessibility() -> QSettings:
    # Qt reverses the domain to read com.apple.universalaccess via CFPreferences.
    return QSettings(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, "universalaccess.apple.com", "")


def reduced_motion() -> bool:
    hints = QApplication.styleHints()
    if hasattr(hints, "accessibility") and hasattr(hints.accessibility(), "motionPreference"):
        return hints.accessibility().motionPreference() == Qt.MotionPreference.ReducedMotion
    if sys.platform == "darwin":
        return _mac_accessibility().value("reduceMotion", False, type=bool)
    if sys.platform == "win32":
        import ctypes
        enabled = ctypes.c_int()
        # SPI_GETCLIENTAREAANIMATION on versions before Qt exposed a preference.
        if ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(enabled), 0):
            return not enabled.value
    return not QApplication.isEffectEnabled(Qt.UIEffect.UI_AnimateCombo)


def _state(obj: object) -> Controller | None:
    return getattr(obj, "_pyrolyze_motion", None)


@cache
def layout_type(base: type[Any]) -> type[Any]:
    """Let Qt solve constraints. Restore displayed frames before the next paint."""
    if not issubclass(base, (QBoxLayout, QGridLayout, QFormLayout)):
        return base

    class AnimatedLayout(base):
        def setGeometry(self, rect: QRect) -> None:
            controller = _state(self)
            if controller is not None and controller.poll_preference and not controller.placing:
                controller.refresh()
            if controller is None or controller.closed or controller.layout is None or controller.placing:
                super().setGeometry(rect)
                return
            controller.placing = True
            try:
                children = [self.itemAt(i).widget() for i in range(self.count())]
                before = {w: w.geometry() for w in children if w is not None and not w.isHidden()}
                repeated = rect == self.geometry()
                super().setGeometry(rect)
                if controller.parent_frame:
                    # The outer layout has already solved this subtree at its
                    # destination. Its presentation frames must not retarget us.
                    for w in controller.moves.keys() & before.keys():
                        _place(w, before[w])
                else:
                    controller.reflow(before, repeated)
            finally:
                controller.placing = False

    return AnimatedLayout


def _place(widget: QWidget, rect: QRect) -> None:
    nested = _state(widget.layout())
    if nested is None or not nested.layout:
        widget.setGeometry(rect)
        return
    nested.parent_frame = True
    try:
        widget.setGeometry(rect)
    finally:
        nested.parent_frame = False


@dataclass(slots=True)
class _Move:
    start: QRect
    end: QRect
    speed: tuple[float, ...] = (0., 0., 0., 0.)
    velocity: tuple[float, ...] = (0., 0., 0., 0.)

    def sample(self, recipe: LayoutMotion, elapsed: float) -> QRect:
        values = [recipe.curve.sample(a, b, v, elapsed, recipe.seconds)
                  for a, b, v in zip(self.start.getRect(), self.end.getRect(), self.speed)]
        self.velocity = tuple(v for _, v in values)
        x, y, w, h = (round(x) for x, _ in values)
        return QRect(x, y, max(1, w), max(1, h))


class _Feedback(QWidget):
    """Paint over the native style without replacing the button or consuming events."""

    def __init__(self, button: QAbstractButton):
        super().__init__(button)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.amount = 0.
        self.setGeometry(button.rect())
        self.show()

    def paintEvent(self, event: Any) -> None:
        button = self.parentWidget()
        if not button.isEnabled():
            return
        colour = button.palette().color(QPalette.ColorRole.Highlight)
        with QPainter(self) as painter:
            if button.hasFocus():
                painter.setPen(QPen(colour, 2))
                painter.drawRoundedRect(self.rect().adjusted(2, 2, -2, -2), 3, 3)
            colour.setAlphaF(self.amount)
            painter.fillRect(self.rect(), colour)


class Controller(QObject):
    """One cancellable clock for a participating native mount."""

    def __init__(self, obj: QObject, baseline: MotionPolicy):
        super().__init__(obj)
        self.baseline = baseline
        self.binding = _Binding(MISSING)
        self.layout: LayoutMotion | None = None
        self.background: BackgroundMotion | None = None
        self.button: ButtonMotion | None = None
        self.mode = Mode.NORMAL
        self.placing = False
        self.parent_frame = False
        self.closed = False
        self.known: set[QWidget] | None = None
        self.moves: dict[QWidget, _Move] = {}
        self.fade: tuple[QPalette, QPalette, float] | None = None
        self.feedback: _Feedback | None = None
        self.pulse: tuple[float, float, float] | None = None
        self.clock = QTimer(self)
        self.clock.setTimerType(Qt.TimerType.PreciseTimer)
        self.clock.setInterval(16)
        self.clock.timeout.connect(self.tick)
        self.unsubscribe: list[Callable[[], None]] = []
        self.hints = QApplication.styleHints()
        self.strip = None
        if isinstance(obj, QTabWidget) and not obj.count():
            # Qt requires a replacement bar before attaching the first page.
            from .extensions._tab_strip import MotionTabBar
            self.strip = MotionTabBar(obj)
            obj.setTabBar(self.strip)
        self.poll_preference = False
        if hasattr(self.hints, "accessibility") and hasattr(self.hints.accessibility(), "motionPreferenceChanged"):
            self.accessibility = self.hints.accessibility()
            self.accessibility.motionPreferenceChanged.connect(self.refresh)
        elif isinstance(obj, (QLayout, QTabWidget)):
            # On older Qt releases sample at layout and frame boundaries.
            self.poll_preference = True
        obj._pyrolyze_motion = self
        if isinstance(obj, QAbstractButton):
            obj.installEventFilter(self)
            obj.pressed.connect(self.press)
            obj.released.connect(self.release)
        subscriptions = self.unsubscribe
        obj.destroyed.connect(lambda: _disconnect(subscriptions))

    def bind(self, value: object) -> None:
        _disconnect(self.unsubscribe)
        self.binding = value if isinstance(value, _Binding) else _Binding(value)
        self.refresh()
        weak = ref(self)

        def changed(_: object) -> None:
            controller = weak()
            if controller is not None and not controller.closed and shiboken6.isValid(controller):
                controller.refresh()

        for source in self.binding.sources:
            self.unsubscribe.append(source.subscribe_priority(changed))

    def refresh(self) -> None:
        if self.closed:
            return
        obj = self.parent()
        policy = self.binding.policy(self.baseline)
        mode = policy.mode.restrict(Mode.REDUCED) if reduced_motion() else policy.mode
        self.mode = mode
        local = self.binding.local
        if self.strip is not None and shiboken6.isValid(self.strip):
            recipe = policy.resolve(LayoutMotion) if mode.spatial and local != Motion.OFF else None
            self.strip.configure(recipe)
        if isinstance(obj, QLayout):
            recipe = policy.resolve(LayoutMotion, local)
            recipe = recipe if mode.spatial else None
            if recipe != self.layout:
                self.layout = recipe
                if recipe is None:
                    self.finish_moves()
                    self.known = None
                elif self.moves:
                    self.restart({w: w.geometry() for w in self.moves if shiboken6.isValid(w)},
                                 {w: m.end for w, m in self.moves.items()})
                elif obj.parentWidget() is not None and obj.parentWidget().isVisible():
                    self.known = {obj.itemAt(i).widget() for i in range(obj.count())}
            return
        if isinstance(obj, QAbstractButton):
            old_button = self.button
            self.button = policy.resolve(ButtonMotion, MISSING if isinstance(local, BackgroundMotion) else local)
            if self.button and self.feedback is None:
                self.feedback = _Feedback(obj)
            elif not self.button and self.feedback is not None:
                self.feedback.hide()
                self.feedback.deleteLater()
                self.feedback = None
                self.pulse = None
            if self.feedback is not None:
                self.feedback.update()
                if not mode.effects:
                    self.highlight(.32 if obj.isDown() else .14 if obj.underMouse() else 0., immediate=True)
                elif self.pulse and self.button != old_button:
                    self.highlight(self.pulse[1])
            if isinstance(local, ButtonMotion) or local == Motion.DEFAULT:
                local = MISSING
        old_background = self.background
        self.background = policy.resolve(BackgroundMotion, local)
        if self.fade:
            target = self.fade[1]
            if self.background is None or not mode.effects:
                self.fade = None
                obj.setPalette(target)
            elif old_background != self.background:
                self.fade = obj.palette(), target, perf_counter()

    def reflow(self, before: dict[QWidget, QRect], repeated: bool) -> None:
        host = self.parent().parentWidget()
        previous = self.known
        self.known = set(before)
        if host is None or not host.isVisible() or previous is None:
            self.moves.clear()
            return
        targets = {w: w.geometry() for w in before}
        # An unchanged, still-valid layout can skip solving entirely. A new
        # rectangle (or an invalidated layout) can genuinely target this frame.
        if repeated and targets == before and self.moves and previous == self.known:
            return
        if self.moves and all(w in targets and targets[w] == m.end for w, m in self.moves.items()) \
                and all(w in self.moves or before[w] == end for w, end in targets.items()):
            for w in self.moves:
                _place(w, before[w])
            return
        for w in before.keys() - previous:
            end = targets[w]
            before[w] = end.translated(0, min(16, end.height()))
        self.restart(before, targets)

    def restart(self, starts: dict[QWidget, QRect], targets: dict[QWidget, QRect]) -> None:
        old = self.moves
        self.moves = {}
        self.started = perf_counter()
        for w, start in starts.items():
            if start != targets[w]:
                move = _Move(start, targets[w])
                if w in old:
                    move.speed = old[w].velocity
                self.moves[w] = move
                _place(w, start)
        if self.moves:
            focus = QApplication.focusWidget()
            for w in self.moves:
                if w is focus or (focus is not None and w.isAncestorOf(focus)):
                    w.raise_()
                    break
            if not self.clock.isActive():
                self.clock.start()

    def owns(self, widget: QWidget) -> bool:
        layout = self.parent()
        return (shiboken6.isValid(widget) and widget.parentWidget() is layout.parentWidget()
                and layout.indexOf(widget) >= 0)

    def finish_moves(self) -> None:
        moves, self.moves = self.moves, {}
        for w, move in moves.items():
            if self.owns(w):
                w.setGeometry(move.end)

    def palette(self, target: object) -> bool:
        obj = self.parent()
        self.fade = None
        if not (self.background and self.mode.effects and isinstance(target, QPalette)
                and isinstance(obj, QWidget) and obj.isVisible()):
            return False
        self.fade = obj.palette(), QPalette(target), perf_counter()
        self.clock.start()
        return True

    def highlight(self, amount: float, immediate: bool = False) -> None:
        if self.feedback is None:
            return
        if immediate or not self.mode.effects:
            self.pulse = None
            self.feedback.amount = amount
            self.feedback.update()
        else:
            self.pulse = self.feedback.amount, amount, perf_counter()
            self.clock.start()

    def press(self) -> None:
        if not self.closed:
            self.highlight(.32, immediate=True)

    def release(self) -> None:
        if not self.closed:
            self.highlight(.14 if self.parent().underMouse() else 0.)

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if self.closed or self.feedback is None:
            return False
        kind = event.type()
        if kind == QEvent.Type.Resize:
            self.feedback.setGeometry(obj.rect())
        elif kind in (QEvent.Type.WindowDeactivate, QEvent.Type.Hide, QEvent.Type.UngrabMouse,
                      QEvent.Type.EnabledChange, QEvent.Type.FocusOut):
            self.highlight(0., immediate=True)
        elif kind == QEvent.Type.FocusIn:
            self.feedback.update()
        elif kind == QEvent.Type.Enter and obj.isEnabled():
            self.highlight(.32 if obj.isDown() else .14)
        elif kind == QEvent.Type.Leave:
            self.highlight(0.)
        return False

    def tick(self) -> None:
        if self.closed:
            return
        if self.poll_preference:
            self.refresh()
        now = perf_counter()
        obj = self.parent()
        recipe = self.layout
        if recipe and self.moves:
            elapsed = now - self.started
            generation = self.moves
            for widget, move in tuple(generation.items()):
                if self.owns(widget):
                    _place(widget, move.sample(recipe, elapsed))
                    # A synchronous resize handler may supersede this entire pass.
                    if self.closed or generation is not self.moves:
                        return
            if elapsed >= recipe.seconds:
                generation.clear()
        if self.fade and self.background:
            start, target, at = self.fade
            t = min(1., (now - at) * 1000 / self.background.duration_ms)
            if t >= 1:
                self.fade = None
                obj.setPalette(target)
            else:
                obj.setPalette(_blend(start, target, t))
        if self.pulse and self.button and self.feedback:
            a, b, at = self.pulse
            t = min(1., (now - at) * 1000 / self.button.duration_ms)
            self.feedback.amount = a + (b - a) * t
            self.feedback.update()
            if t >= 1:
                self.pulse = None
        if not (self.moves or self.fade or self.pulse):
            self.clock.stop()

    def close(self) -> None:
        self.closed = True
        if self.strip is not None and shiboken6.isValid(self.strip):
            self.strip.configure(None)
        self.clock.stop()
        _disconnect(self.unsubscribe)
        self.moves.clear()
        self.known = None
        self.fade = self.pulse = None


def _blend(start: QPalette, target: QPalette, t: float) -> QPalette:
    result = QPalette(target)
    for role in (QPalette.ColorRole.Window, QPalette.ColorRole.Base, QPalette.ColorRole.Button):
        for group in (QPalette.ColorGroup.Active, QPalette.ColorGroup.Inactive, QPalette.ColorGroup.Disabled):
            a, b = start.brush(group, role), target.brush(group, role)
            if a == b or a.style() != Qt.SolidPattern or b.style() != Qt.SolidPattern:
                continue
            channels = (x + (y - x) * t for x, y in zip(a.color().getRgbF(), b.color().getRgbF()))
            result.setColor(group, role, QColor.fromRgbF(*channels))
    return result


def _disconnect(subscriptions: list[Callable[[], None]]) -> None:
    while subscriptions:
        subscriptions.pop()()


def dispose(obj: object) -> None:
    state = _state(obj)
    if state is not None and shiboken6.isValid(state):
        state.close()


def bind(obj: QObject, baseline: MotionPolicy, value: object) -> None:
    state = _state(obj)
    if state is None:
        if value is MISSING:
            if isinstance(obj, QLayout):
                if baseline.layout == Motion.OFF:
                    return
            elif isinstance(obj, QTabWidget) and baseline.layout != Motion.OFF:
                pass
            elif baseline.background == Motion.OFF and (
                not isinstance(obj, QAbstractButton) or baseline.button == Motion.OFF
            ):
                return
        state = Controller(obj, baseline)
    state.bind(value)
