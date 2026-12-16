"""Animate Magic Tabs headers over native tab slots, keeping the native pages."""

from time import perf_counter

from PySide6.QtCore import QPoint, QPointF, QRect, QTimer, Qt
from PySide6.QtGui import QColor, QCursor, QPainter, QPolygonF, QRegion
from PySide6.QtWidgets import QTabBar, QTabWidget

from pyrolyze.magic_tabs import TabId
from pyrolyze.motion import LayoutMotion
from pyrolyze_qt6.motion import _Move, _state

from ._tab_drag import close_rect, tab_id_at


class MotionTabBar(QTabBar):
    """Only Magic Tabs calls sync. Other tab widgets retain native rendering."""

    def __init__(self, pane: QTabWidget) -> None:
        super().__init__(pane)
        self.recipe: LayoutMotion | None = None
        self.display: dict[TabId, QRect] = {}
        self.targets: dict[TabId, QRect] = {}
        self.moves: dict[TabId, _Move] = {}
        self.clock = QTimer(self)
        self.clock.setTimerType(Qt.TimerType.PreciseTimer)
        self.clock.setInterval(16)
        self.clock.timeout.connect(self.tick)
        self.paused: float | None = None

    def configure(self, recipe: LayoutMotion | None) -> None:
        if self.recipe == recipe:
            return
        self.recipe = recipe
        if recipe is None:
            self.clock.stop()
            self.display.clear()
            self.targets.clear()
            self.moves.clear()
        elif self.moves:
            self.retarget(self.targets)
        self.update()

    def sync(self) -> None:
        pane = self.parentWidget()
        state = _state(pane)
        if state and state.poll_preference:
            state.refresh()
        if not self.recipe:
            return
        targets = {key: QTabBar.tabRect(self, i) for i in range(self.count())
                   if (key := tab_id_at(pane, i)) is not None and self.isTabVisible(i)}
        if targets == self.targets:
            return
        if not self.targets or tuple(targets) == tuple(self.targets):
            # Let native scrolling, clipping and font/size changes take effect immediately.
            self.clock.stop()
            self.moves.clear()
            self.display = targets.copy()
            self.targets = targets
        else:
            self.retarget(targets)

    def retarget(self, targets: dict[TabId, QRect]) -> None:
        moves = {}
        for key, end in targets.items():
            start = self.display.get(key, end.translated(0, min(10, end.height())))
            if start != end:
                move = _Move(start, end)
                if key in self.moves:
                    move.speed = self.moves[key].velocity
                moves[key] = move
        self.moves = moves
        self.targets = targets
        self.display = {key: moves[key].start if key in moves else end for key, end in targets.items()}
        self.started = self.paused or perf_counter()
        if moves and self.paused is None:
            self.clock.start()

    def pause_motion(self, pause: bool) -> None:
        if pause and self.paused is None:
            self.paused = perf_counter()
            self.clock.stop()
        elif not pause and self.paused is not None:
            if self.moves:
                self.started += perf_counter() - self.paused
                self.clock.start()
            self.paused = None

    def tick(self) -> None:
        if self.recipe is None or self.paused is not None:
            return
        elapsed = perf_counter() - self.started
        for key, move in self.moves.items():
            self.display[key] = move.sample(self.recipe, elapsed)
        if elapsed >= self.recipe.seconds:
            self.moves.clear()
            self.clock.stop()
        self.update()

    def tabRect(self, index: int) -> QRect:
        if self.moves:
            key = tab_id_at(self.parentWidget(), index)
            if key in self.display:
                return QRect(self.display[key])
        return super().tabRect(index)

    def paint_order(self) -> list[int]:
        order = list(range(self.count()))
        if self.moves and self.currentIndex() in order:
            order.append(order.pop(self.currentIndex()))
        return order

    def tabAt(self, point: QPoint) -> int:
        if not self.moves:
            return super().tabAt(point)
        for index in reversed(self.paint_order()):
            if self.isTabVisible(index) and self.tabRect(index).contains(point):
                return index
        return -1


_GRIP_INSET = 20
_CLOSE_INSET = 25


def style_strip(bar: QTabBar, closable: bool = False) -> None:
    bar._magic_tabs_closable = closable
    bar.setAttribute(Qt.WidgetAttribute.WA_Hover)
    bar.setCursor(Qt.CursorShape.OpenHandCursor)
    scale = getattr(bar, "_magic_tabs_scale", 1.0)
    left, right = (_GRIP_INSET, _CLOSE_INSET) if closable else (8, 8)
    padding = " ".join(f"{round(value * scale)}px" for value in (5, right, 5, left))
    bar.setStyleSheet(f"QTabBar::tab {{ padding: {padding}; min-height: {round(18 * scale)}px; }}")


def scale_strip(pane: QTabWidget, zoom: float, font_scale: float) -> None:
    bar = pane.tabBar()
    scale = zoom * font_scale
    bar._magic_tabs_scale = max(0.7, scale)
    font = bar.font()
    font.setPixelSize(max(7, round(13 * scale)))
    bar.setFont(font)
    style_strip(bar, getattr(bar, "_magic_tabs_closable", False))
    if (chooser := pane.cornerWidget()) is not None:
        chooser.setFont(font)
        chooser.updateGeometry()
    bar.updateGeometry()
    pane.updateGeometry()
    bar.update()


def paint_strip(bar: QTabBar) -> None:
    colors = getattr(bar, "_magic_tabs_colors", {})
    if isinstance(bar, MotionTabBar):
        bar.sync()
    scale = getattr(bar, "_magic_tabs_scale", 1.0)
    hovered = bar.tabAt(bar.mapFromGlobal(QCursor.pos())) if bar.underMouse() else -1
    with QPainter(bar) as painter:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for index in bar.paint_order() if isinstance(bar, MotionTabBar) else range(bar.count()):
            rect = bar.tabRect(index)
            if not bar.isTabVisible(index) or not rect.intersects(bar.rect()):
                continue
            selected = index == bar.currentIndex()
            x, y, w, h = rect.getRect()
            # Centre each sloping seam on the boundary between native targets.
            left = 3 if bar.tabAt(QPoint(x - 1, rect.center().y())) >= 0 else 0
            right = 3 if bar.tabAt(QPoint(x + w, rect.center().y())) >= 0 else 0
            face = QPolygonF([
                QPointF(x + 7 - left, y), QPointF(x + w + right - 1, y),
                QPointF(x + w + right - 7, y + h), QPointF(x - left + 1, y + h),
            ])
            painter.setPen(Qt.PenStyle.NoPen)
            fill = colors.get("selected", "#193b60") if selected else (
                colors.get("hover", "#bedbfa") if hovered == index else colors.get("idle", "#dce5ef")
            )
            painter.setBrush(QColor(fill))
            painter.drawPolygon(face)
            if selected:
                painter.save()
                painter.setClipRegion(QRegion(face.toPolygon()))
                painter.fillRect(x - left, y + h - 3, w + left, 3, QColor(colors.get("underline", "#2688f2")))
                painter.restore()
                if bar.hasFocus():
                    painter.setPen(QColor(colors.get("selected_text", "#ffffff")))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRect(rect.adjusted(7, 2, -7, -5))
            close = close_rect(rect, bar)
            show_close = (getattr(bar, "_magic_tabs_closable", False) and (selected or hovered == index)
                          and not close.isEmpty())
            grip = 13 if w >= (78 if show_close else 62) * scale else 0
            if grip:
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(colors.get("selected_grip", "#adcdf0") if selected else colors.get("grip", "#607995")))
                for dx in (11, 15):
                    for dy in (-4, 0, 4):
                        painter.drawEllipse(QPointF(x + dx * scale, y + h / 2 + dy * scale - 1), scale, scale)
            painter.setPen(QColor(colors.get("selected_text", "#ffffff") if selected else colors.get("text", "#1f3853")))
            if show_close:
                center = close.center()
                radius = round(4 * scale)
                for offset in (-radius, radius):
                    painter.drawLine(center + QPoint(-radius, offset), center + QPoint(radius, -offset))
            label = rect.adjusted(round(_GRIP_INSET * scale) if grip else 7, 0,
                                  -round(_CLOSE_INSET * scale) if show_close else -8, -2)
            title = painter.fontMetrics().elidedText(bar.tabText(index), Qt.TextElideMode.ElideMiddle, label.width())
            painter.drawText(label, Qt.AlignmentFlag.AlignCenter, title)
