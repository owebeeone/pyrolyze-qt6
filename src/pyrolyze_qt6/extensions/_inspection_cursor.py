"""Screen-density aware inspection gestures, drawn in logical pixels."""

from functools import lru_cache
from math import sqrt

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QCursor, QPainter, QPainterPath, QPainterPathStroker, QPen, QPixmap


def drag_mode(buttons):
    if buttons & Qt.MiddleButton or (buttons & Qt.LeftButton and buttons & Qt.RightButton):
        return "zoom"
    return "pan" if buttons == Qt.RightButton else "orbit"


def _polygon(first, *points):
    path = QPainterPath()
    path.moveTo(*first)
    for point in points:
        path.lineTo(*point)
    path.closeSubpath()
    return path


def _orbit(painter):
    # Isometric projection of three equal circles in perpendicular planes.
    radius = 13
    minor = radius / sqrt(3)
    bounds = QRectF(-radius, -minor, radius * 2, minor * 2)
    arc = QPainterPath()
    arc.arcMoveTo(bounds, 55)
    arc.arcTo(bounds, 55, 284)
    stroke = QPainterPathStroker()
    stroke.setWidth(3.5)
    # Draw all three tips in front so none is hidden at an intersection.
    tip = _polygon((9.25, 4.5), (16.75, 4.5), (13, -5))
    for path in (stroke.createStroke(arc).united(tip), tip):
        for color in ("#7cdfff", "#ffbc64", "#95efac"):
            painter.setBrush(QColor(color))
            painter.drawPath(path)
            painter.rotate(120)


@lru_cache(maxsize=12)
def drag_cursor(mode, ratio):
    side = round(36 * ratio)
    image = QPixmap(side, side)
    image.setDevicePixelRatio(ratio)
    image.fill(Qt.transparent)
    with QPainter(image) as painter:
        painter.setRenderHint(QPainter.Antialiasing)
        painter.translate(18, 18)
        painter.setPen(QPen(QColor("#10151c"), 1.45, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.setBrush(Qt.white)
        if mode == "orbit":
            _orbit(painter)
        elif mode == "pan":
            cross = QPainterPath()
            arm = ((-2, -2), (-2, -9), (-6, -9), (0, -16), (6, -9), (2, -9))
            cross.moveTo(*arm[0])
            for _ in range(4):
                for point in arm[1:]:
                    cross.lineTo(*point)
                arm = tuple((-y, x) for x, y in arm)
                cross.lineTo(*arm[0])
            cross.closeSubpath()
            painter.drawPath(cross)
        else:
            painter.drawPath(_polygon((0, -16), (4.5, -10), (1, -10), (4, 6),
                                      (9, 6), (0, 16), (-9, 6), (-4, 6), (-1, -10), (-4.5, -10)))
    return QCursor(image, 18, 18)
