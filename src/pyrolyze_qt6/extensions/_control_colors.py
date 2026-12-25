"""Desktop control colors. Keep the platform's geometry and event handling."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QStyle, QStyledItemDelegate, QStyleOptionButton,
    QStyleOptionViewItem, QWidgetItem,
)


def blend(base, tint, fraction):
    return QColor.fromRgbF(*(
        (1 - fraction) * a + fraction * b
        for a, b in zip(QColor(base).getRgbF(), QColor(tint).getRgbF())
    ))


def command_backing(theme):
    # Keep enough headroom for Cocoa's translucent white text and bezel.
    return blend(theme.panel, theme.text, 0.065).name()


def dark_controls(theme):
    return theme is not None and getattr(theme, "scheme", None) == "dark"


def command_face(theme):
    # Cocoa composites its dark button bezel over the surface beneath it.
    # Use that same composite for controls which have no native bezel.
    return blend(command_backing(theme), Qt.white, 0.25).name()


def accent_fill(theme, enabled=True, pressed=False, hovered=False):
    if not enabled:
        return blend(theme.accent, theme.window, 0.55)
    fill = QColor(theme.accent)
    if pressed:
        return fill.darker(115)
    return fill.lighter(110) if hovered else fill


def paint_backing(button, theme):
    if not dark_controls(theme) or QApplication.platformName() != "cocoa":
        return
    rect = QWidgetItem(button).geometry().translated(-button.pos())
    fill = QColor(command_backing(theme))
    if button.isEnabled() and button.underMouse() and not button.isDown():
        fill = fill.darker(120)
    with QPainter(button) as painter:
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(fill)
        painter.drawRoundedRect(rect, 5, 5)


def _indicator(painter, rect, state, checked, theme):
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    box = QRectF(0, 0, 14, 14)
    box.moveCenter(QRectF(rect).center())
    enabled = bool(state & QStyle.State_Enabled)
    active = checked != Qt.Unchecked
    pressed = bool(state & QStyle.State_Sunken)
    hover = bool(state & QStyle.State_MouseOver)
    fill = accent_fill(theme, enabled, pressed, hover) if active else QColor(command_face(theme))
    ink = QColor(theme.on_accent if enabled else theme.text)
    if not active and not enabled:
        fill = blend(fill, theme.window, 0.55)
    elif not active and (pressed or hover):
        fill = fill.darker(120)
    if state & QStyle.State_HasFocus:
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(theme.text), 1, Qt.DashLine))
        painter.drawRoundedRect(box.adjusted(-1.5, -1.5, 1.5, 1.5), 4, 4)
    painter.setBrush(fill)
    painter.setPen(QPen(QColor(theme.text), 1) if not active else Qt.NoPen)
    painter.drawRoundedRect(box, 3, 3)
    if active:
        painter.translate(box.topLeft())
        painter.setPen(QPen(ink, 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if checked == Qt.PartiallyChecked:
            painter.drawLine(QPointF(3, 7), QPointF(11, 7))
        else:
            painter.drawPolyline(QPolygonF([QPointF(3, 7), QPointF(6, 10), QPointF(11, 4)]))
    painter.restore()


class DesktopCheckBox(QCheckBox):
    theme = None

    def paintEvent(self, event):
        if not dark_controls(self.theme):
            return super().paintEvent(event)
        option = QStyleOptionButton()
        self.initStyleOption(option)
        rect = self.style().subElementRect(QStyle.SE_CheckBoxIndicator, option, self)
        option.rect = self.style().subElementRect(QStyle.SE_CheckBoxContents, option, self)
        with QPainter(self) as painter:
            self.style().drawControl(QStyle.CE_CheckBoxLabel, option, painter, self)
            _indicator(painter, rect, option.state, self.checkState(), self.theme)


class CheckColumn(QStyledItemDelegate):
    """Retain the item view's own layout, check state, and click target."""

    theme = None

    def paint(self, painter, option, index):
        if not dark_controls(self.theme):
            return super().paint(painter, option, index)
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        style = opt.widget.style()
        rect = style.subElementRect(QStyle.SE_ItemViewItemCheckIndicator, opt, opt.widget)
        opt.features &= ~QStyleOptionViewItem.HasCheckIndicator
        style.drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)
        _indicator(painter, rect, opt.state, opt.checkState, self.theme)


class DesktopComboBox(QComboBox):
    theme = None

    def paintEvent(self, event):
        if not dark_controls(self.theme) or QApplication.platformName() != "cocoa":
            return super().paintEvent(event)
        # Use the command bezel and keep the native combo box popup and input.
        opt = QStyleOptionButton()
        opt.initFrom(self)
        pressed = self.view().isVisible()
        rect = self.style().subElementRect(QStyle.SE_PushButtonLayoutItem, opt, self)
        rect.adjust(5, 0, -5, 0)
        face = QColor(command_face(self.theme))
        if not self.isEnabled():
            face = blend(face, self.theme.window, 0.55)
        elif pressed or self.underMouse():
            face = face.darker(110)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(Qt.NoPen)
            if self.hasFocus():
                painter.setPen(QPen(QColor(self.theme.text), 1, Qt.DashLine))
            painter.setBrush(face)
            painter.drawRoundedRect(rect, 5, 5)
            label = rect.adjusted(8, 0, -24, 0)
            painter.setPen(QColor(Qt.white if self.isEnabled() else self.theme.muted))
            painter.drawText(label, Qt.AlignVCenter | Qt.AlignLeft,
                             self.fontMetrics().elidedText(self.currentText(), Qt.ElideRight, label.width()))
            painter.translate(rect.right() - 11, QRectF(rect).center().y())
            painter.setPen(Qt.NoPen)
            painter.setBrush(accent_fill(self.theme, self.isEnabled(), pressed, self.underMouse()))
            painter.drawRoundedRect(QRectF(-8, -8, 16, 16), 4, 4)
            painter.setPen(QPen(QColor(self.theme.on_accent), 1.25, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            for dy in (-1, 1):
                painter.drawPolyline(QPolygonF([QPointF(-3, dy), QPointF(0, dy * 4), QPointF(3, dy)]))


def paint_rounded_command(button, theme, trailing=0):
    """Use the native layout rectangle, including room for the Cocoa shadow."""
    selected = button.isChecked()
    enabled = button.isEnabled()
    dark = dark_controls(theme)
    ink = QColor(theme.on_accent if selected else ("#ffffff" if dark else theme.text))
    if selected:
        fill = accent_fill(theme, enabled, button.isDown(), button.underMouse())
    else:
        fill = QColor(command_face(theme) if dark else "#ffffff")
        if enabled and (button.isDown() or button.underMouse()):
            fill = fill.darker(126 if button.isDown() else 110)
        if not enabled:
            fill = blend(fill, theme.window, .45)
    if not enabled:
        ink = blend(ink, fill, .45)

    rect = QWidgetItem(button).geometry().translated(-button.pos())
    with QPainter(button) as painter:
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        if not selected:
            painter.setBrush(QColor(0, 0, 0, 45))
            painter.drawRoundedRect(rect.translated(0, 1), 5, 5)
        painter.setBrush(fill)
        painter.drawRoundedRect(rect, 5, 5)
        painter.setPen(ink)
        painter.drawText(rect.adjusted(0, 0, -trailing, 0),
                         Qt.AlignCenter | Qt.TextHideMnemonic, button.text())
        if button.hasFocus():
            painter.setPen(QPen(ink, 1, Qt.DashLine))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(rect.adjusted(2, 2, -2, -2), 4, 4)
