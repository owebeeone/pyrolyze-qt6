"""Paint the native tab slots without changing scrolling, hit tests or accessibility."""

from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QColor, QCursor, QPainter, QPolygonF, QRegion
from PySide6.QtWidgets import QTabBar


def style_strip(bar: QTabBar) -> None:
    bar.setAttribute(Qt.WidgetAttribute.WA_Hover)
    bar.setCursor(Qt.CursorShape.OpenHandCursor)
    bar.setStyleSheet("QTabBar::tab { padding: 5px 20px; min-height: 18px; }")


def paint_strip(bar: QTabBar) -> None:
    hovered = bar.tabAt(bar.mapFromGlobal(QCursor.pos())) if bar.underMouse() else -1
    with QPainter(bar) as painter:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for index in range(bar.count()):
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
            painter.setBrush(QColor("#193b60" if selected else "#bedbfa" if hovered == index else "#dce5ef"))
            painter.drawPolygon(face)
            if selected:
                painter.save()
                painter.setClipRegion(QRegion(face.toPolygon()))
                painter.fillRect(x - left, y + h - 3, w + left, 3, QColor("#2688f2"))
                painter.restore()
                if bar.hasFocus():
                    painter.setPen(QColor("#ffffff"))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRect(rect.adjusted(7, 2, -7, -5))
            grip = 13 if w >= 62 else 0
            if grip:
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor("#adcdf0" if selected else "#607995"))
                for dx in (11, 15):
                    for dy in (-4, 0, 4):
                        painter.drawEllipse(QPointF(x + dx, y + h / 2 + dy - 1), 1, 1)
            painter.setPen(QColor("#ffffff" if selected else "#1f3853"))
            label = rect.adjusted(grip + 7, 0, -8, -2)
            title = painter.fontMetrics().elidedText(bar.tabText(index), Qt.TextElideMode.ElideMiddle, label.width())
            painter.drawText(label, Qt.AlignmentFlag.AlignCenter, title)
