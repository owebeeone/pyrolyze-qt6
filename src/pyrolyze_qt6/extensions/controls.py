"""Shared Qt controls for desktop panels and inspection surfaces."""

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPalette, QPen, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QAbstractButton, QApplication, QGraphicsDropShadowEffect, QLabel, QPushButton, QStyle, QStyleOptionButton, QWidget,
)

from ._control_colors import accent_fill, blend, command_face, dark_controls, paint_backing, paint_rounded_command


def panel_colors(appearance):
    """Base and alternate fills for functional panels, separate from canvas and rail."""
    if getattr(appearance, "theme", None) == "gyldan":
        return "#323232", "#3a3a3a"
    return appearance.palette.window, appearance.palette.panel


def drawer_fill(appearance):
    theme = appearance.palette
    if getattr(appearance, "theme", None) == "gyldan":
        # Recess the neutral panel surface without tinting it with the link color.
        return QColor(panel_colors(appearance)[0]).darker(125).name()
    if dark_controls(theme):
        return blend(theme.panel, theme.text, 0.17).name()
    return theme.panel


def text_size(appearance, kind="body"):
    pixels = {"heading": 16, "hint": 12}.get(kind, 13)
    return max(9, round(pixels * appearance.zoom * appearance.font_scale / 10))


class DesktopGroup(QWidget):
    """Apply the host appearance to existing and newly docked plugin widgets."""

    @staticmethod
    def sync(window, appearance):
        if getattr(window, "_desktop_appearance", None) == appearance:
            return
        window._desktop_appearance = appearance
        for group in window.findChildren(DesktopGroup):
            if group.window() == window:
                group.apply_appearance(appearance)

    def showEvent(self, event):
        appearance = getattr(self.window(), "_desktop_appearance", None)
        if appearance is not None:
            self.apply_appearance(appearance)
        super().showEvent(event)

    def watch_commands(self, container):
        # A plugin layout can mix inspection mounts and ordinary host commands.
        # Handle late arrivals too, without styling arbitrary descendants.
        if container is not None and container.layout() is not None:
            container.installEventFilter(self)
            for button in container.findChildren(QPushButton, options=Qt.FindDirectChildrenOnly):
                if type(button) is QPushButton:
                    button.installEventFilter(self)

    def eventFilter(self, widget, event):
        if event.type() == QEvent.ChildPolished and type(event.child()) is QPushButton:
            event.child().installEventFilter(self)
        if (event.type() == QEvent.Paint and type(widget) is QPushButton
                and not widget.isFlat() and not widget.styleSheet()):
            appearance = getattr(widget.window(), "_desktop_appearance", None)
            if appearance is not None:
                paint_backing(widget, appearance.palette)
        return False

    def apply_appearance(self, appearance):
        font = self.font()
        font.setPixelSize(text_size(appearance))
        self.setFont(font)


class ControlSpacing:
    """Logical pixels. Qt applies the screen's device pixel ratio separately."""

    def __init__(self, zoom=1):
        self.gap = max(2, round(2 * zoom))
        self.header = max(3, round(3 * zoom))
        self.padding = max(3, round(4 * zoom))
        self.margin = max(4, round(6 * zoom))
        self.button_clearance = 2
        self.button_gap = self.gap + self.button_clearance

    def grid_row(self, native_inset):
        # Qt already reserves a native inset between grid rows.
        return max(self.gap, native_inset) + self.button_clearance


class _Mark(QAbstractButton):
    """A small icon with its own action at the end of a button or label."""

    role = QPalette.ButtonText

    def __init__(self, action, parent):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.clicked.connect(lambda checked=False: action())
        accept = QShortcut(Qt.Key_Return, self)
        accept.setContext(Qt.WidgetShortcut)
        accept.activated.connect(self.click)

    def paintEvent(self, event):
        group = QPalette.Active if self.isEnabled() else QPalette.Disabled
        ink = self.parentWidget().palette().color(group, self.role)
        active = self.isEnabled() and (self.underMouse() or self.hasFocus())
        size = min(self.width(), self.height(), self.parentWidget().fontMetrics().height()) - 1
        box = QRectF(0, 0, size, size)
        box.moveCenter(QRectF(self.rect()).center())
        fill = QColor(ink)
        fill.setAlphaF(.35 if self.isDown() else .18 if active else 0)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setBrush(fill)
            self.draw(painter, box, ink)


class CloseMark(_Mark):
    """A circled cross."""

    def draw(self, painter, box, ink):
        painter.setPen(QPen(ink, 1.6 if self.hasFocus() else 1))
        painter.drawEllipse(box)
        painter.setPen(QPen(ink, 1.5, Qt.SolidLine, Qt.RoundCap))
        arm = box.width() * .2
        c = box.center()
        painter.drawLine(c - QPointF(arm, arm), c + QPointF(arm, arm))
        painter.drawLine(c + QPointF(-arm, arm), c + QPointF(arm, -arm))


class CopyMark(_Mark):
    """Two overlapping pages that turn into a tick once the text is copied."""

    role = QPalette.WindowText

    def __init__(self, parent):
        self.value = ""
        super().__init__(self.copy, parent)
        self.done = QTimer(self)
        self.done.setSingleShot(True)
        self.done.setInterval(1500)
        self.done.timeout.connect(self.update)

    def copy(self):
        QApplication.clipboard().setText(self.value)
        self.done.start()
        self.update()

    def draw(self, painter, box, ink):
        painter.setPen(QPen(ink, 1) if self.hasFocus() else Qt.NoPen)
        painter.drawRoundedRect(box, 3, 3)
        unit = box.width() / 14
        painter.translate(box.topLeft())
        if self.done.isActive():
            painter.setPen(QPen(ink, 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPolyline([QPointF(x * unit, y * unit) for x, y in ((3, 7.5), (6, 10.5), (11, 4))])
            return
        painter.setPen(QPen(ink, 1.1, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(QRectF(5 * unit, 5 * unit, 6.5 * unit, 7 * unit), 1, 1)
        painter.drawPolyline([QPointF(x * unit, y * unit)
                              for x, y in ((3, 9), (2.5, 9), (2.5, 2), (9, 2), (9, 3))])


class DesktopLabel(QLabel):
    """Plain plugin text with theme colors and measured wrapping."""

    kinds = ("label", "hint", "heading", "number")
    _copy = None

    def present_copy(self, value, name="", label=""):
        """Make the text selectable and show an icon that copies value, unless it is empty."""
        if self._copy is None:
            if not value:
                return
            self._copy = CopyMark(self)
        self.setTextInteractionFlags(
            Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard if value else Qt.NoTextInteraction)
        mark = self._copy
        mark.value = value
        mark.setObjectName(name)
        mark.setAccessibleName(label)
        mark.setToolTip(label)
        mark.setVisible(bool(value))
        if value:
            margins = self.contentsMargins()
            margins.setRight(self.fontMetrics().height() + 8)
            self.setContentsMargins(margins)
            self.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self._place_copy()

    def _place_copy(self):
        if self._copy is not None and not self._copy.isHidden():
            # Beside the first line when the text wraps.
            line = self.fontMetrics().height()
            height = min(self.height(), line + 2 * self.contentsMargins().top())
            self._copy.setGeometry(self.width() - line - 8, 0, line + 8, height)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._place_copy()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTextFormat(Qt.PlainText)

    def present(self, item, theme, size):
        heading = item.kind == "heading"
        self.setText(item.label)
        self.setWordWrap(item.kind in ("hint", "heading"))
        self.setAlignment(Qt.AlignVCenter | (Qt.AlignRight if item.kind == "number" else Qt.AlignLeft))
        pad = ControlSpacing().gap
        self.setContentsMargins(pad, pad, pad, pad)
        font = self.font()
        font.setPixelSize(size)
        font.setWeight(QFont.DemiBold if heading else QFont.Normal)
        self.setFont(font)
        palette = self.palette()
        palette.setColor(QPalette.WindowText, QColor(theme.text))
        palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor(theme.muted))
        self.setPalette(palette)


class DesktopButton(QPushButton):
    """Native command by default. Panels may supply a checkable choice or swatch."""

    theme = None
    _close = None

    def present_close(self, action, name="", label=""):
        """Show a close mark inside the button, or hide it when action is None.

        The first action is kept, so it should look up what to do when called.
        """
        if self._close is None:
            if action is None:
                return
            self._close = CloseMark(action, self)
        mark = self._close
        mark.setObjectName(name)
        mark.setAccessibleName(label)
        mark.setToolTip(label)
        mark.setVisible(action is not None)
        self._place_close()
        self.update()

    def close_width(self):
        """Room at the end of the button that the label must leave free."""
        if self._close is None or self._close.isHidden():
            return 0
        return self.fontMetrics().height() + 8

    def _place_close(self):
        if width := self.close_width():
            self._close.setGeometry(self.width() - width, 0, width, self.height())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._place_close()

    def _mac_command(self):
        return (self.theme is not None and QApplication.style().name() == "macos"
                and not self.styleSheet() and self.icon().isNull() and "\n" not in self.text())

    def sizeHint(self):
        hint = super().sizeHint()
        # Cocoa switches to a square bezel above 32 logical pixels. Keep
        # the rounded bezel only when its native content area fits the font.
        if hint.height() > 32 and self._mac_command():
            option = QStyleOptionButton()
            self.initStyleOption(option)
            option.rect.setSize(hint)
            option.rect.setHeight(32)
            contents = self.style().subElementRect(QStyle.SE_PushButtonContents, option, self)
            if self.fontMetrics().height() <= contents.height():
                hint.setHeight(32)
        return hint

    def paintEvent(self, event):
        if not self.styleSheet():
            appearance = getattr(self.window(), "_desktop_appearance", None)
            theme = self.theme or (appearance.palette if appearance is not None else None)
            if ((self.isChecked() and dark_controls(theme))
                    or (self.height() > 32 and self._mac_command())):
                paint_rounded_command(self, theme, self.close_width())
                return
            paint_backing(self, theme)
        if not self.close_width():
            super().paintEvent(event)
            return
        # Keep the native face and centre the label in the space that is left.
        option = QStyleOptionButton()
        self.initStyleOption(option)
        with QPainter(self) as painter:
            style = self.style()
            style.drawControl(QStyle.CE_PushButtonBevel, option, painter, self)
            option.rect.adjust(0, 0, -self.close_width(), 0)
            style.drawControl(QStyle.CE_PushButtonLabel, option, painter, self)
            if option.state & QStyle.State_HasFocus:
                option.rect = style.subElementRect(QStyle.SE_PushButtonFocusRect, option, self)
                style.drawPrimitive(QStyle.PE_FrameFocusRect, option, painter, self)

    def __init__(self, label, action, parent=None):
        super().__init__(label, parent)
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(lambda checked=False: action())
        accept = QShortcut(Qt.Key_Return, self)
        accept.setContext(Qt.WidgetShortcut)
        accept.activated.connect(self.click)

    def present(self, item, theme, background, size, *, navigation=False):
        self.theme = theme
        self.setText(item.label)
        selectable = item.kind in ("choice", "card")
        self.setCheckable(selectable)
        self.setChecked(selectable and bool(item.value))
        raised = selectable and not navigation
        if raised and self.graphicsEffect() is None:
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setOffset(0, 1)
            shadow.setBlurRadius(2)
            shadow.setColor(QColor(0, 0, 0, 45))
            self.setGraphicsEffect(shadow)
        elif not raised and self.graphicsEffect() is not None:
            self.setGraphicsEffect(None)
        if item.kind == "card" and item.image is not None:
            from PIL.ImageQt import ImageQt

            pixmap = QPixmap.fromImage(ImageQt(item.image))
            self.setIcon(QIcon(pixmap))
            self.setIconSize(pixmap.size())
        elif not self.icon().isNull():
            self.setIcon(QIcon())
        if raised:
            self._style_choice(item.kind, theme, background, size)
            return

        # Navigation choices share the native command bezel. The marker also
        # identifies the current destination in an inactive window.
        if self.isChecked():
            self.setText("✓ " + item.label)
        if self.styleSheet():
            self.setStyleSheet("")
        font = self.font()
        font.setPixelSize(size)
        self.setFont(font)
        if item.kind != "primary":
            self.update()
            return
        fill = theme.accent
        ink = theme.on_accent
        self.setStyleSheet(
            f"QPushButton {{color:{ink};background:{fill};font-size:{size}px;"
            f"border:1px solid {theme.panel};border-radius:6px;padding:3px;}}"
            f"QPushButton:hover {{border:2px solid {theme.accent};}}"
            f"QPushButton:focus {{border:2px dashed {theme.text};}}"
            f"QPushButton:pressed {{background:{theme.panel};color:{theme.text};}}"
            f"QPushButton:disabled {{color:{theme.muted};}}"
        )

    def fit_label(self):
        """Keep both ends of long titles, including any trailing window number."""
        label = self.text()
        metrics = self.fontMetrics()
        width = metrics.horizontalAdvance(label)
        inset = self.sizeHint().width() - width
        if self.icon().isNull():
            inset = min(16, inset)
        available = self.width() - max(8, inset) - self.close_width()
        if width > available and len(label) > 1:
            self.setText(metrics.elidedText(label, Qt.ElideMiddle, max(0, available)))
            if not self.toolTip():
                self.setToolTip(label)

    def _style_choice(self, kind, t, background, size):
        # Give both kinds of selection the same fine edge. Keep
        # the selected fill distinct even when the display loses hue.
        if dark_controls(t):
            face, ink = command_face(t), "#ffffff"
            edge = QColor(t.text).darker(110)
            selected, selected_text = t.accent, t.on_accent
            hover = QColor(face).darker(110).name()
        else:
            face, ink = QColor(t.window).lighter(105).name(), t.text
            edge = QColor(t.muted)
            edge.setAlphaF(0.82)
            selected, selected_text = t.text, background
            hover = t.panel
        align = "text-align:left;padding-left:5px;" if kind == "card" else ""
        selected_states = ""
        if dark_controls(t):
            selected_states = (
                f"QPushButton:enabled:hover:checked {{background:{accent_fill(t, hovered=True).name()};}}"
                f"QPushButton:enabled:pressed:checked {{background:{accent_fill(t, pressed=True).name()};"
                f"color:{t.on_accent};}}"
                f"QPushButton:disabled:checked {{background:{accent_fill(t, enabled=False).name()};"
                f"color:{t.text};}}"
            )
        self.setStyleSheet(
            f"QPushButton {{background:{face};color:{ink};font-size:{size}px;"
            f"border:1px solid {edge.name(QColor.HexArgb)};"
            f"border-radius:5px;padding:1px 3px;{align}}}"
            f"QPushButton:checked {{background:{selected};color:{selected_text};border-color:{selected};}}"
            f"QPushButton:enabled:hover:!checked {{border-color:{t.text};background:{hover};}}"
            f"QPushButton:enabled:hover:checked {{border-color:{background};}}"
            f"QPushButton:enabled:pressed:!checked, QPushButton:enabled:pressed:checked "
            f"{{background:{t.muted};color:{background};}}"
            f"QPushButton:enabled:focus:!checked {{border:2px dashed {t.text};}}"
            f"QPushButton:enabled:focus:checked {{border:2px dashed {background};}}"
            f"QPushButton:disabled {{color:{t.muted};background:{background};border-color:{t.border};}}"
            f"{selected_states}"
        )
