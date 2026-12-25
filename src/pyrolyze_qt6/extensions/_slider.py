"""Native stepped panel slider with optional screen-stationary dragging."""

from PySide6.QtCore import QEvent, QPoint, QPointF, QSignalBlocker, Qt
from PySide6.QtGui import QColor, QPainter, QPalette, QPen
from PySide6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QSlider, QStyle, QStyleOptionSlider, QToolButton, QWidget,
)

from ._control_colors import blend, command_face, dark_controls
from .controls import ControlSpacing, panel_colors


class _DragPanel(QWidget):
    """Freeze the track and its readout independently of the scrolling form."""

    def __init__(self, source, origin):
        super().__init__(source, Qt.ToolTip | Qt.FramelessWindowHint | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setPalette(source.palette())
        self.setAutoFillBackground(True)
        self.setFont(source.font())
        self.readout = QLabel(self)
        self.readout.setTextFormat(Qt.PlainText)
        self.readout.setAlignment(Qt.AlignCenter)
        self.track = QSlider(Qt.Horizontal, self)
        self.track.setRange(source.minimum(), source.maximum())
        self.track.setFixedSize(source.size())
        height = self.fontMetrics().height() + 4
        self.setFixedSize(source.width() + 4, source.height() + height + 4)
        above = origin.y() - height >= source.screen().availableGeometry().top()
        self.readout.setGeometry(2, 2 if above else source.height() + 2, source.width(), height)
        self.track.move(2, height + 2 if above else 2)
        self.move(origin - self.track.pos())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setPen(self.palette().highlight().color())
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))
        painter.end()


class DesktopSlider(QSlider):
    def __init__(self, parent, invoke):
        super().__init__(Qt.Horizontal, parent)
        self._overlay = None
        self._stationary = False
        self.setFocusPolicy(Qt.StrongFocus)
        self.valueChanged.connect(lambda tick: invoke(self._minimum + tick * self._step))

    def present(self, item, appearance):
        self._stationary = item.stationary
        self._format = item.value_format
        self._minimum, self._step = item.minimum, item.step
        with QSignalBlocker(self):
            self.setRange(0, round((item.maximum - item.minimum) / item.step))
            self.setPageStep(max(1, self.maximum() // 5))
            if self._overlay is None:
                self.setValue(round((item.value - item.minimum) / item.step))
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(panel_colors(appearance)[0]))
        palette.setColor(QPalette.Highlight, QColor(appearance.palette.accent))
        palette.setColor(QPalette.WindowText, QColor(appearance.palette.text))
        self.setPalette(palette)

    def wheelEvent(self, event):
        # Let the panel scroll without changing the value under the pointer.
        event.ignore()

    def mousePressEvent(self, event):
        if not self._stationary or event.button() != Qt.LeftButton:
            return super().mousePressEvent(event)
        if self._overlay is not None:
            return

        # Freeze the native style geometry before changing the live model.
        opt = QStyleOptionSlider()
        self.initStyleOption(opt)

        def handle(tick):
            opt.sliderPosition = tick
            return self.style().subControlRect(QStyle.CC_Slider, opt, QStyle.SC_SliderHandle, self)

        thumb = handle(self.value())
        first, last = handle(self.minimum()).center().x(), handle(self.maximum()).center().x()
        origin = self.mapToGlobal(QPoint())
        self._start = self.value()
        self._left = origin.x() + min(first, last)
        self._span = abs(last - first)
        self._reverse = first > last
        pos = event.position().toPoint()
        self._offset = pos.x() - thumb.center().x() if thumb.contains(pos) else 0

        # A non-activating native window stays put even when the scroll area,
        # panel or containing window moves. The original owns the gesture.
        self._overlay = _DragPanel(self, origin)
        self._overlay.show()
        # A window manager can adjust a tooltip's initial placement on show.
        # Align the realized native track before applying the first delta.
        offset = origin - self._overlay.track.mapToGlobal(QPoint())
        if not offset.isNull():
            self._overlay.move(self._overlay.pos() + offset)
        self.grabMouse()
        QApplication.instance().installEventFilter(self)
        self._drag(event)

    def _drag(self, event):
        x = event.globalPosition().toPoint().x() - self._left - self._offset
        tick = QStyle.sliderValueFromPosition(self.minimum(), self.maximum(), x, self._span, self._reverse)
        self._overlay.track.setValue(tick)
        value = format(self._minimum + tick * self._step, self._format)
        self._overlay.readout.setText(f"{self.accessibleName()}   {value}")
        self.setValue(tick)

    def mouseMoveEvent(self, event):
        if self._overlay is None:
            return super().mouseMoveEvent(event)
        self._drag(event)

    def mouseReleaseEvent(self, event):
        if self._overlay is None or event.button() != Qt.LeftButton:
            return super().mouseReleaseEvent(event)
        try:
            self._drag(event)
        finally:
            self._finish()

    def _finish(self):
        overlay, self._overlay = self._overlay, None
        if overlay is None:
            return
        QApplication.instance().removeEventFilter(self)
        if QWidget.mouseGrabber() is self:
            self.releaseMouse()
        overlay.hide()
        overlay.deleteLater()

    def eventFilter(self, target, event):
        kind = event.type()
        if kind in (QEvent.ShortcutOverride, QEvent.KeyPress) and event.key() == Qt.Key_Escape:
            event.accept()
            if kind == QEvent.KeyPress:
                self._finish()
                self.setValue(self._start)
            return True
        if (kind == QEvent.ApplicationDeactivate
                or (target is self.window() and kind == QEvent.WindowDeactivate)
                or (target is self and kind in (QEvent.Hide, QEvent.UngrabMouse, QEvent.EnabledChange))):
            self._finish()
        return False


class _StepButton(QToolButton):
    """A circular control with native press, release and keyboard handling."""

    def __init__(self, parent, direction):
        super().__init__(parent)
        self.direction = direction
        self.setFocusPolicy(Qt.StrongFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setAttribute(Qt.WA_Hover)

    def paintEvent(self, event):
        theme = self.theme
        face = QColor(command_face(theme) if dark_controls(theme) else "#ffffff")
        ink = QColor(theme.text)
        edge = blend(face, ink, .55)
        if not self.isEnabled():
            face = blend(face, theme.window, .65)
            ink = blend(ink, face, .55)
            edge = blend(edge, face, .55)
        elif self.isDown() or self.underMouse():
            face = blend(face, theme.accent, .42 if self.isDown() else .20)
            edge = QColor(theme.accent)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.translate(self.width() / 2, self.height() / 2)
            radius = self.width() / 2 - 1.5
            painter.setPen(QPen(QColor(theme.accent) if self.hasFocus() else edge, 2 if self.hasFocus() else 1))
            painter.setBrush(face)
            painter.drawEllipse(QPointF(), radius, radius)
            painter.scale(self.direction * radius / 10, radius / 10)
            painter.setPen(QPen(ink, 1.7, Qt.SolidLine, Qt.RoundCap))
            painter.drawLine(-5, 0, 5, 0)
            painter.drawLine(1, -4, 5, 0)
            painter.drawLine(1, 4, 5, 0)


class SliderRow(QWidget):
    """Keep the native track separate from the one-step targets."""

    def __init__(self, parent, invoke):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.less = _StepButton(self, -1)
        self.track = DesktopSlider(self, invoke)
        self.more = _StepButton(self, 1)
        layout.addWidget(self.less)
        layout.addWidget(self.track, 1)
        layout.addWidget(self.more)
        self.setFocusProxy(self.track)
        self.less.clicked.connect(lambda: self.track.triggerAction(QSlider.SliderSingleStepSub))
        self.more.clicked.connect(lambda: self.track.triggerAction(QSlider.SliderSingleStepAdd))
        self.track.valueChanged.connect(self._limits)

    def _limits(self):
        self.less.setEnabled(self.track.value() > self.track.minimum())
        self.more.setEnabled(self.track.value() < self.track.maximum())

    def present(self, item, appearance):
        self.layout().setSpacing(ControlSpacing(appearance.zoom).button_gap)
        diameter = max(20, min(28, round(24 * appearance.zoom)))
        self.track.setObjectName("desktop." + item.id)
        self.track.setAccessibleName(self.accessibleName())
        self.track.present(item, appearance)
        for button, verb in ((self.less, "Decrease"), (self.more, "Increase")):
            button.theme = appearance.palette
            button.setFixedSize(diameter, diameter)
            button.setObjectName(self.objectName() + "." + verb.lower())
            button.setAccessibleName(f"{verb} {self.accessibleName().lower()}")
            button.update()
        self._limits()
