# fmt: off
#@pyrolyze
# fmt: on
from dataclasses import dataclass, replace
from functools import partial
from itertools import groupby
from PIL.ImageQt import ImageQt
from pyrolyze.api import use_grip
from pyrolyze.api import (
    ComponentRef,
    advertise_mount,
    keyed,
    mount,
    mount_key,
    pyrolyze,
    use_effect,
    use_memo,
    use_state,
)
from pyrolyze.magic_tabs import FloatingOutlet, workbench_icon
from pyrolyze.motion import Motion
from pyrolyze.windows import Window, child_windows, window_icon
from pyrolyze_qt6.extensions._control_colors import DesktopCheckBox
from pyrolyze_qt6.extensions._slider import SliderRow
from pyrolyze_qt6.extensions._tab_drag import TabDrag, tab_id_at
from pyrolyze_qt6.extensions.controls import ControlSpacing, DesktopButton, DesktopGroup, DesktopLabel, drawer_fill, panel_colors, text_size
from pyrolyze_qt6.extensions.magic_tabs import _TabContents, _Pane
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Q
from pyrolyze_qt6.motion import reduced_motion as reduced_motion
from pyrolyze_qt6.native_host import mount_root as mount_root
from PySide6.QtCore import QEvent, QObject, QPoint, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPalette, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QLineEdit,
    QMenu,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTabWidget,
    QWidget,
    QWidgetItem,
)

from pyrolyze.desktop import PanelSurface

display_name = "Qt 6"


def focus_tab(docking, tab_id, region, caption):
    """Activate the current window without changing its placement."""
    if caption is not None:
        page = window = caption.window()
    else:
        pane = docking._panes.get(region)
        if pane is None or pane.currentIndex() < 0 or tab_id_at(pane, pane.currentIndex()) != tab_id:
            return False
        page = pane.currentWidget()
        window = pane.window()
    if window.isMinimized():
        window.setWindowState(window.windowState() & ~Qt.WindowMinimized)
    if not page.isVisible():
        return False
    window.raise_()
    window.activateWindow()

    def eligible(widget):
        return (widget is not None and widget.window() == window
                and page.isAncestorOf(widget) and widget.isVisible() and widget.isEnabled()
                and widget.focusPolicy() != Qt.NoFocus
                and (caption is None or not caption.widget.isAncestorOf(widget)))

    target = window.focusWidget()
    if not eligible(target):
        target = next((w for w in page.findChildren(QWidget)
                       if eligible(w) and w.focusPolicy() & Qt.TabFocus), None)
    if target is not None:
        target.setFocus(Qt.OtherFocusReason)
    return True


@pyrolyze
def panel(owner):
    Q.CQWidget(on_mount=owner.attach, on_unmount=owner.detach)


class WallpaperLayer:
    def __init__(self, widget):
        self.widget = widget
        self.label = None

    def bounds(self):
        w = self.widget
        win = w.window()
        if not w.isVisible() or w.size().isEmpty():
            return None
        p = w.mapTo(win, QPoint())
        x, y = p.x(), p.y()
        return (win.width(), win.height()), (x, y, x + w.width(), y + w.height())

    def draw(self, part):
        if self.label is None:
            self.label = QLabel(self.widget)
            self.label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.label.setGeometry(self.widget.rect())
        self.label.setPixmap(QPixmap.fromImage(ImageQt(part)))
        if isinstance(self.widget, QTabWidget):
            self.label.raise_()
        else:
            self.label.lower()
        self.label.show()

    def clear(self):
        if self.label is not None:
            self.label.hide()
            self.label.deleteLater()
            self.label = None


class Docking(TabDrag):
    """Extend the adapter's own press so escape and translated hit tests agree."""

    def register(self, region, pane):
        super().register(region, pane)
        self.workbench.host.backdrop.attach(pane, WallpaperLayer(pane), region)

    def unregister(self, region, pane):
        self.workbench.host.backdrop.detach(pane)
        super().unregister(region, pane)

    def _track(self, event):
        press = self._press
        if (
            press
            and press.pane is not None
            and self._dragging
            and event.type() == QEvent.MouseButtonRelease
            and event.button() == Qt.LeftButton
            and self.workbench.presentation is press.drag.arrangement
            and not press.pane.window()
            .frameGeometry()
            .contains(event.globalPosition().toPoint())
        ):
            self._cancel()
            self.workbench.host.tear_out(
                press.drag.tab_id, event.globalPosition().toPoint()
            )
            return True
        return super()._track(event)


@pyrolyze
def DockedTabs(board, state):
    drag = use_memo(lambda: Docking(board), deps=(board,))
    use_effect(lambda: board.host.bind_tabs(drag), deps=(drag,))
    use_effect(lambda: drag.arrangement_changed(state), deps=(drag, state))
    with Q.CQWidget(on_mount=drag.mount, on_unmount=drag.unmount):
        with Q.CQHBoxLayout(motion=Motion.OFF, on_mount=drag.mount_layout):
            for region in keyed(state.regions, key=lambda r: r.id):
                with _Pane(board, region, drag):
                    for tab in keyed(region.tabs, key=lambda t: t.id):
                        advertise_mount(
                            tab.mount_name,
                            target=mount_key(tab.mount_name),
                            expose=True,
                        )


def _flush(layout):
    layout.setContentsMargins(0, 0, 0, 0)


@pyrolyze
def _FloatingPage(board, child):
    state = use_grip(board._presentation_ref())
    with Window(state.current_tab(child).title, on_close_requested=partial(board.request_window_close, child)):
        with Q.CQWidget():
            with Q.CQVBoxLayout(motion=Motion.OFF, spacing=0, on_mount=_flush):
                Q.CQWidget(on_mount=partial(board.host.attach_caption, child), on_unmount=board.host.detach_caption)
                with Q.CQWidget():
                    with _TabContents(board, child.tab):
                        advertise_mount(child.tab.mount_name, target=mount_key(child.tab.mount_name), expose=True)


def _surface_layout(host, layout):
    _flush(layout)
    if getattr(host, "menu_only", False):
        layout.setDirection(layout.Direction.TopToBottom)
        layout.setSpacing(0)


def _mac_title_bar():
    return QApplication.platformName() == "cocoa" and hasattr(Qt, "ExpandedClientAreaHint")


def _hide_mac_title(window):
    # On Cocoa winId() is an NSView. Hide only the NSWindow's title text:
    # removing Qt.WindowTitleHint also removes the native window controls.
    # Keep the window's actual name for accessibility and the Window menu.
    import ctypes as c

    objc = c.CDLL(None)
    ptr = c.c_void_p
    selector = c.CFUNCTYPE(ptr, c.c_char_p)(("sel_registerName", objc))
    get_window = c.CFUNCTYPE(ptr, ptr, ptr)(("objc_msgSend", objc))
    set_visibility = c.CFUNCTYPE(None, ptr, ptr, c.c_long)(("objc_msgSend", objc))
    native = get_window(int(window.winId()), selector(b"window"))
    if native:
        set_visibility(native, selector(b"setTitleVisibility:"), 1)  # NSWindowTitleHidden


def _title_layout(layout):
    # Cocoa's safe-area inset describes the height of the caption, not the
    # horizontal space occupied by its three native buttons. Use logical points
    # independent of the user's content zoom and the screen's pixel ratio.
    layout.setContentsMargins(80 if _mac_title_bar() else 0, 0, 0, 0)


class _TitleDrag(QObject):
    offset = None

    def eventFilter(self, widget, event):
        kind = event.type()
        if kind == QEvent.MouseButtonPress and event.button() == Qt.LeftButton:
            window = widget.window()
            handle = window.windowHandle()
            if not handle or window.isFullScreen():
                return False
            # Cocoa can decline a native move for an expanded client area.
            # In that case keep the cursor anchored in global coordinates.
            if not handle.startSystemMove():
                self.offset = event.globalPosition().toPoint() - window.frameGeometry().topLeft()
            return True
        if self.offset is not None:
            if kind == QEvent.MouseMove and event.buttons() & Qt.LeftButton:
                widget.window().move(event.globalPosition().toPoint() - self.offset)
                return True
            if kind in (QEvent.MouseButtonRelease, QEvent.UngrabMouse, QEvent.Hide, QEvent.WindowDeactivate):
                self.offset = None
        return False


def _title_drag_space(widget):
    if _mac_title_bar():
        widget.installEventFilter(_TitleDrag(widget))


class _WindowIconWatch(QObject):
    """Keep a button's icon equal to the icon mounted on its window.

    Report only whether there is one. The icon is a constructor argument of
    QPushButton, so rendering it would rebuild the button, which reports again.
    """

    def __init__(self, button, report):
        super().__init__(button)
        self.button = button
        self.report = report
        self.window = None
        button.installEventFilter(self)

    def eventFilter(self, widget, event):
        if event.type() == QEvent.Show and widget.window() is not self.window:
            if self.window is not None:
                self.window.windowIconChanged.disconnect(self.changed)
            self.window = widget.window()
            self.window.windowIconChanged.connect(self.changed)
            self.changed(self.window.windowIcon())
        return False

    def changed(self, icon):
        self.button.setIcon(icon)
        self.report(not icon.isNull())


class _KeyboardFocus(QObject):
    """Mark a widget focused with Tab. Opening a window also focuses one, with nothing to show."""

    def __init__(self, widget):
        super().__init__(widget)
        widget.installEventFilter(self)

    def eventFilter(self, widget, event):
        if event.type() in (QEvent.FocusIn, QEvent.FocusOut):
            shown = event.type() == QEvent.FocusIn and event.reason() in (
                Qt.TabFocusReason, Qt.BacktabFocusReason)
            if bool(widget.property("keyboardFocus")) is not shown:
                widget.setProperty("keyboardFocus", shown)
                widget.style().unpolish(widget)
                widget.style().polish(widget)
        return False


def _attach_title(host, report, button):
    host.bar.attach(button)
    _WindowIconWatch(button, report)
    _KeyboardFocus(button)


@pyrolyze
def _TitleButton(host):
    appearance = use_grip(host.appearance_ref())
    t = appearance.palette
    size = text_size(appearance)
    has_icon, set_has_icon = use_state(False)
    attach = use_memo(lambda: partial(_attach_title, host, set_has_icon), deps=[host])
    icon_size = max(16, round(size * 1.5))
    style = (
        f"QPushButton {{background:{t.canvas}; color:{t.text}; border:none; outline:none;"
        f"font-size:{size}px; font-weight:600; padding:3px 11px; border-radius:4px;}}"
        f"QPushButton:hover, QPushButton[keyboardFocus=\"true\"] {{background:{t.panel};}}"
    )
    with Q.CQHBoxLayout(motion=Motion.OFF, on_mount=_title_layout, spacing=0):
        Q.CQPushButton(
            (" " if has_icon else "☰  ") + host.title, objectName="desktop.menu", accessibleName=host.title + " menu",
            iconSize=QSize(icon_size, icon_size),
            motion=Motion.OFF,  # Motion feedback outlines whichever button was clicked last.
            styleSheet=style, minimumHeight=30,
            on_clicked=lambda *_: host.popup(), on_mount=attach, on_unmount=host.bar.detach,
        )
        Q.CQWidget(
            objectName="title-drag-space", minimumHeight=max(32, round(36 * appearance.zoom)),
            on_mount=_title_drag_space,
        )


@pyrolyze
def surface(board, state):
    host = board.host
    with Window(host.title, width=1160, height=790, center=True, min_width=600):
        with Q.CQWidget():
            with Q.CQVBoxLayout(motion=Motion.OFF, on_mount=_flush, spacing=0):
                with Q.CQHBoxLayout(motion=Motion.OFF, on_mount=partial(_surface_layout, host), spacing=6):
                    with Q.CQVBoxLayout(motion=Motion.OFF, on_mount=_flush, spacing=6):
                        if getattr(host, "menu_only", False):
                            _TitleButton(host)
                        else:
                            Q.CQWidget(on_mount=host.bar.attach, on_unmount=host.bar.detach)
                            Q.CQWidget(
                                on_mount=host.sidebar.attach, on_unmount=host.sidebar.detach
                            )
                    with DockedTabs(board, state):
                        for region in keyed(state.regions, key=lambda r: r.id):
                            for tab in keyed(region.tabs, key=lambda t: t.id):
                                advertise_mount(
                                    tab.mount_name,
                                    target=mount_key(tab.mount_name),
                                    expose=True,
                                )
                if getattr(host.desk, "status_view", None) is not None:
                    status: ComponentRef[[object]] = host.desk.status_view
                    status(host.desk)
        advertise_mount(workbench_icon, target=window_icon, expose=True)
        with mount(child_windows):
            FloatingOutlet(board)
            for child in keyed(state.floating, key=lambda f: f):
                with _FloatingPage(board, child):
                    advertise_mount(
                        child.tab.mount_name,
                        target=mount_key(child.tab.mount_name),
                        expose=True,
                    )


class Handle(QPushButton):
    def mousePressEvent(self, event):
        self.origin = event.globalPosition().x(), self.shell.sidebar_width

    def mouseMoveEvent(self, event):
        if event.buttons() and hasattr(self, "origin"):
            self.shell.resize(
                self.origin[1] + event.globalPosition().x() - self.origin[0]
            )

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Left, Qt.Key_Right):
            self.shell.resize(
                self.shell.sidebar_width + (10 if event.key() == Qt.Key_Right else -10)
            )
        else:
            super().keyPressEvent(event)


def _surface_colors(widget, background, text):
    # A QWidget background stylesheet also matches every descendant and
    # replaces native control drawing and size hints on macOS.
    palette = widget.palette()
    palette.setColor(QPalette.Window, QColor(background))
    palette.setColor(QPalette.WindowText, QColor(text))
    widget.setPalette(palette)
    widget.setBackgroundRole(QPalette.Window)
    widget.setAutoFillBackground(True)


def _theme_window(window, theme):
    tabs = (
        "QTabWidget::tab-bar {alignment:left;} "
        f"QTabWidget::pane {{background:{theme.window}; border:0; padding:0;}}"
    )
    if window.styleSheet() != tabs:
        window.setStyleSheet(tabs)
    # Replacing the sheet can restore the palette from the previous polish.
    _surface_colors(window, theme.canvas, theme.text)


class _Header:
    def window(self):
        return self.widget.window()

    def create_header(self):
        window = self.window()
        self.unified = QApplication.platformName() in ("cocoa", "windows") and hasattr(
            Qt, "ExpandedClientAreaHint"
        )
        if self.unified:
            visible = window.isVisible()
            window.setWindowFlags(
                window.windowFlags()
                | Qt.ExpandedClientAreaHint
                | Qt.NoTitleBarBackgroundHint
            )
            window.setAttribute(Qt.WA_ContentsMarginsRespectsSafeArea, False)
            window.setMinimumWidth(max(390, window.minimumWidth()))
            if visible:
                window.show()
        header = QLabel(self.widget)
        header.setAccessibleName("Drag to dock")
        header.setCursor(Qt.OpenHandCursor)
        header.setTextFormat(Qt.PlainText)
        header.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        header.setFocusPolicy(Qt.ClickFocus)
        header.show()
        return header

    def remove_header(self):
        self.float_header.hide()
        self.float_header.deleteLater()

    def place_float(self, point):
        w = self.widget.window()
        w.resize(640, 480)
        bounds = w.screen().availableGeometry()
        screen = QApplication.screenAt(point)
        if screen:
            bounds = screen.availableGeometry()
        w.move(
            QPoint(
                max(bounds.left(), min(point.x() - 320, bounds.right() - 640)),
                max(bounds.top(), min(point.y() - 12, bounds.bottom() - 100)),
            )
        )
        w.raise_()

    def layout_header(self):
        w = self.widget
        top = self.header_height
        if self.float_header is not None:
            if self.unified and QApplication.platformName() == "windows":
                # Qt draws the native caption controls on the right. The
                # expanded title area still belongs to the floating window.
                top = max(32, w.window().windowHandle().safeAreaMargins().top())
                _surface_colors(w, self.t.canvas, self.t.text)
                self.float_header.setGeometry(w.width() - 274, (top - 22) // 2, 116, 22)
            elif self.unified:
                top = max(32, top)
                self.float_header.setGeometry(w.width() - 126, 4, 116, 22)
            else:
                self.float_header.setGeometry(0, 0, w.width(), top)
            self.float_header.setStyleSheet(
                f"background:{self.t.accent};color:{self.t.on_accent};padding-left:10px;font-size:13px;font-weight:bold;border-radius:5px"
            )
            self.float_header.setText(
                "⠿  Drag to dock" if self.unified else self.header_text
            )
        return top


@dataclass
class Caption(_Header):
    widget: object
    shell: object
    floating: object
    float_header: object = None
    last: object = None

    def __post_init__(self):
        # Only the caption background moves the window. The dock label has
        # its own mouse handler in TabDrag and remains a separate target.
        _title_drag_space(self.widget)

    def width(self):
        return self.widget.width()

    def arrange(self):
        w = self.widget
        if QApplication.platformName() == "windows":
            from pyrolyze._windows_caption import apply_caption

            apply_caption(int(w.window().winId()), dark=self.t.scheme == "dark",
                          canvas=self.t.canvas, text=self.t.text)
        _theme_window(w.window(), self.t)
        DesktopGroup.sync(w.window(), self.shell.appearance)
        w.setFixedHeight(self.layout_header())


class Surface(_Header, PanelSurface):
    supports_slider = True

    def __init__(self, w, m):
        super().__init__(w, m)
        if self.kind == "bar":
            self.shell.backdrop.attach(w, WallpaperLayer(w))
        self._unmount = {}
        self.scroll = QScrollArea(w)
        self.scroll.setFrameShape(QScrollArea.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.body = QWidget()
        self.scroll.setWidget(self.body)
        self.scroll.show()
        if self.kind == "rail":
            self.handle = Handle(w)
            self.handle.shell = self.shell
            self.handle.setCursor(Qt.SplitHCursor)
            self.handle.setAccessibleName("Resize sidebar")

    def viewport_height(self):
        return self.widget.height()

    def width(self):
        return self.widget.width()

    def begin(self, width):
        w = self.widget
        if (self.kind == "bar" or self.floating is not None) and QApplication.platformName() == "windows":
            from pyrolyze._windows_caption import apply_caption

            apply_caption(int(w.window().winId()), dark=self.t.scheme == "dark",
                          canvas=self.t.canvas, text=self.t.text)
        if self.kind == "page":
            # Magic Tabs wraps both docked and floating panels in a content
            # host and a page. They are attached only after the panel mounts.
            host = w.parentWidget()
            if host is not None and host.parentWidget() is not None:
                for wrapper in (host, host.parentWidget()):
                    if wrapper.layout() is not None:
                        _flush(wrapper.layout())
        if self.kind == "bar":
            w.setFixedWidth(self.shell.menu_width())
            w.setFixedHeight(round(64 * self.a.zoom))
        if self.kind == "bar" or self.floating is not None:
            _theme_window(w.window(), self.t)
            DesktopGroup.sync(w.window(), self.a)
        if self.kind == "rail":
            self.bg = drawer_fill(self.a)
            # The scrollbar lies outside the viewport. Fill the entire
            # overlay behind its translucent track and thumb.
            _surface_colors(w, self.bg, self.t.text)
            w.setFixedWidth(width)
            self.handle.setGeometry(width - 7, 0, 7, w.height())
            self.handle.setStyleSheet(f"background:{self.t.accent};border:none")
            self.handle.setVisible(width > 100)
        top = self.layout_header()
        self.scroll.setGeometry(
            0,
            top,
            w.width() - (7 if self.kind == "rail" else 0),
            max(0, w.height() - top),
        )
        # Leave the wallpaper visible through the bar. Fill only the
        # viewport on panels so controls keep their native palettes.
        if self.kind == "bar":
            self.scroll.viewport().setAutoFillBackground(False)
        else:
            fill = self.bg if self.kind == "rail" else panel_colors(self.a)[0]
            viewport = self.scroll.viewport()
            _surface_colors(viewport, fill, self.t.text)
            if self.kind == "page":
                # Reparenting a docked page can reset its palette on polish.
                # Bind the fill to this viewport alone, never its controls.
                viewport.setObjectName("desktopPanelViewport")
                sheet = f"QWidget#desktopPanelViewport {{background:{fill};}}"
                if viewport.styleSheet() != sheet:
                    viewport.setStyleSheet(sheet)
        thumb = "255,255,255" if self.t.scheme == "dark" else "0,0,0"
        self.scroll.verticalScrollBar().setStyleSheet(
            "QScrollBar:vertical {background:transparent; width:13px; margin:0; border:none;}"
            "QScrollBar::handle:vertical {margin:2px 3px; min-height:26px; border-radius:3px;"
            f"background:rgba({thumb},100);}}"
            f"QScrollBar::handle:vertical:hover {{background:rgba({thumb},155);}}"
            "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical "
            "{height:0; border:none; background:transparent;}"
            "QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical "
            "{background:transparent;}"
        )
        self.body.setAutoFillBackground(False)

    def put(self, item, box, size):
        if self.shell is not None:
            size = text_size(self.a, item.kind)
        key = item.id
        created = key not in self.controls
        if created:
            if item.kind in DesktopLabel.kinds:
                control = DesktopLabel(self.body)
            elif item.kind == "slider":
                control = SliderRow(self.body, partial(self.invoke, key))
            elif item.kind == "input":
                control = QLineEdit(self.body)
                control.textEdited.connect(lambda text: self.invoke(key, text))
            elif item.kind == "check":
                control = DesktopCheckBox(self.body)
                control.clicked.connect(lambda checked=False: self.invoke(key))
                control.setCursor(Qt.PointingHandCursor)
            else:
                control = DesktopButton(item.label, partial(self.invoke, key), self.body)
            self.controls[key] = control
            control.show()
        c = self.controls[key]
        c.setGeometry(*box)
        c.setEnabled(item.enabled)
        default_name = "desktop." + key + (".row" if isinstance(c, SliderRow) else "")
        c.setObjectName(getattr(item, "object_name", "") or default_name)
        c.setAccessibleName(getattr(item, "accessible_name", "") or self.accessible(item))
        c.setToolTip(getattr(item, "tooltip", ""))
        if isinstance(c, DesktopLabel):
            c.present(item, self.t, size)
            # Items may supply copy_text, copy_name and copy_label.
            c.present_copy(getattr(item, "copy_text", ""), getattr(item, "copy_name", ""),
                           getattr(item, "copy_label", "Copy"))
        elif isinstance(c, DesktopButton):
            c.present(item, self.t, self.bg, size, navigation=self.kind == "rail")
            self._menu(c, key, getattr(item, "menu_actions", ()))
            # Items may supply close_action, close_name and close_label.
            closing = getattr(item, "close_action", None)
            c.present_close(partial(self._close, key) if closing else None,
                            getattr(item, "close_name", ""), getattr(item, "close_label", "Close"))
        else:
            font = c.font()
            font.setPixelSize(size)
            c.setFont(font)
            if isinstance(c, SliderRow):
                c.present(item, self.a)
            elif isinstance(c, QLineEdit):
                c.setPlaceholderText(item.label)
                if c.text() != item.value:
                    c.setText(item.value)
            else:
                c.theme = self.t
                c.setText(item.label)
                c.setChecked(bool(item.value))

        if created:
            if unmount := getattr(item, "on_unmount", None):
                self._unmount[c] = unmount
            if mount := getattr(item, "on_mount", None):
                mount(c)

    def _menu(self, button, key, choices):
        # An open check menu shares these actions with its button. Update
        # state in place and resolve callbacks from the latest panel items.
        previous = getattr(button, "_panel_actions", {})
        if not previous and not choices:
            return
        current = {}
        for choice in choices:
            name = choice.object_name
            action = previous.get(name)
            if action is None:
                action = button.addAction(choice.label)
                action.setObjectName(name)
                action.setCheckable(True)
                action.triggered.connect(partial(self._choose, key, name))
            action.setEnabled(button.isEnabled())
            action.setText(choice.label)
            action.setChecked(choice.checked)
            current[name] = action
        for name in previous.keys() - current.keys():
            button.removeAction(previous[name])
            previous[name].deleteLater()
        if list(current.values()) != button.actions():
            for action in current.values():
                button.removeAction(action)
            button.addActions(list(current.values()))
        button._panel_actions = current

    def _close(self, key):
        # Resolve the callback from the latest items, as menu actions do.
        item = self.items.get(key)
        action = getattr(item, "close_action", None)
        if action and item.enabled and id(self.widget) in self.shell.views:
            self.mount.invoke(replace(item, action=action))

    def _choose(self, key, name, checked=False):
        item = self.items.get(key)
        if item is None or not item.enabled or id(self.widget) not in self.shell.views:
            return
        for choice in getattr(item, "menu_actions", ()):
            if choice.object_name == name:
                self.mount.invoke(replace(item, action=choice.action))
                return

    def _fit_rows(self, rows, width):
        # Keep the plugin's row grouping and weights. QWidgetItem accounts for
        # transparent native margins, just as it does in the Tools grid.
        space = ControlSpacing(self.a.zoom)
        total = max(1, width - 2 * space.margin)
        y = space.margin
        previous_buttons = False
        for items in rows:
            if items[0].kind == "heading" and y > space.margin:
                y += space.margin
            row = [self.controls[i.id] for i in items]
            gaps = [
                space.button_gap if isinstance(a, DesktopButton) and isinstance(b, DesktopButton)
                else space.gap for a, b in zip(row, row[1:])
            ]
            available = total - sum(gaps)
            weight = sum(i.weight for i in items)
            widths = [max(1, round(available * i.weight / weight)) for i in items]
            stack = len(row) > 1 and all(isinstance(c, DesktopButton) for c in row) and any(
                c.fontMetrics().horizontalAdvance(c.text()) + 16 > w for c, w in zip(row, widths)
            )
            lanes = [[(c, total)] for c in row] if stack else [list(zip(row, widths))]
            for lane in lanes:
                buttons = any(isinstance(c, DesktopButton) for c, _ in lane)
                if previous_buttons and buttons:
                    y += space.button_clearance
                previous_buttons = buttons
                height = max(max(QWidgetItem(c).sizeHint().height(), c.heightForWidth(w))
                             for c, w in lane)
                x = space.margin
                for index, (c, w) in enumerate(lane):
                    if index:
                        x += gaps[index - 1]
                    QWidgetItem(c).setGeometry(QRect(x, y, w, height))
                    x += w
                y += height + space.padding
        return y + space.margin

    def end(self, height):
        width = max(1, self.scroll.width())
        if self.kind == "bar":
            height = self.widget.height()
        else:
            groups = groupby(self.items.values(), key=lambda i: self.controls[i.id].y())
            rows = [list(group) for _, group in groups]
            # Start from the whole scroll area on every reflow. The viewport
            # may still reflect a scrollbar from the preceding layout.
            height = self._fit_rows(rows, width)
            if height > self.scroll.height():
                gutter = self.scroll.verticalScrollBar().sizeHint().width()
                width = max(1, width - gutter)
                height = self._fit_rows(rows, width)
            for control in self.controls.values():
                if isinstance(control, DesktopButton):
                    control.fit_label()
        self.body.resize(width, height)

    def remove(self, c):
        if unmount := self._unmount.pop(c, None):
            unmount(c)
        c.hide()
        c.deleteLater()

    def close(self):
        for control in tuple(self._unmount):
            self._unmount.pop(control)(control)
        if self.float_header is not None:
            self.remove_header()
        self.shell.backdrop.detach(self.widget)
        self.scroll.deleteLater()

    def focus_control(self, key):
        self.controls[key].setFocus()

    def focus(self):
        self.controls["menu"].setFocus()

    def menu(self, items):
        menu = QMenu(self.widget)
        choices = {}
        for item in items:
            if item.kind == "heading":
                menu.addSection(item.label)
            else:
                a = menu.addAction(item.label)
                a.setEnabled(item.enabled)
                choices[a] = item
        chosen = choices.get(
            menu.exec(
                self.controls["menu"].mapToGlobal(
                    self.controls["menu"].rect().bottomLeft()
                )
            )
        )
        menu.deleteLater()
        if chosen and chosen.action:
            chosen.action()


class _CaptionGlow(QWidget):
    """Translucent edge light, outside the layout and transparent to title drags."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("desktop.caption-glow")
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setFocusPolicy(Qt.NoFocus)

    def paintEvent(self, event):
        light = QLinearGradient(0, 0, 0, self.height())
        light.setColorAt(0, QColor(0, 197, 255, 15))
        light.setColorAt(.65, QColor(0, 197, 255, 50))
        light.setColorAt(.92, QColor(0, 184, 255, 130))
        light.setColorAt(1, QColor(0, 145, 235, 245))
        with QPainter(self) as painter:
            painter.fillRect(self.rect(), light)


def caption_glow(parent, enabled):
    if parent is None:
        return
    glow = getattr(parent, "_caption_glow", None)
    if not enabled:
        if glow is not None and not glow.isHidden():
            glow.hide()
        return
    if glow is None:
        parent._caption_glow = glow = _CaptionGlow(parent)
    handle = parent.window().windowHandle()
    height = max(32, handle.safeAreaMargins().top()) if handle and hasattr(handle, "safeAreaMargins") else 32
    glow.setGeometry(0, 0, parent.width(), min(height, parent.height()))
    glow.show()
    glow.raise_()


class TitleMenu(PanelSurface):
    """Bridge the declarative menu button to the native window caption."""
    menu = Surface.menu
    focus = Surface.focus

    def __init__(self, button, mount):
        super().__init__(button, mount)
        # Follow Qt's style-aware size hint and leave spare width for dragging.
        policy = button.sizePolicy()
        policy.setHorizontalPolicy(QSizePolicy.Policy.Fixed)
        button.setSizePolicy(policy)
        self.controls["menu"] = button
        self.overlay = None

    def window(self):
        return self.widget.window()

    def refresh(self):
        window = self.window()
        if not isinstance(window, QMainWindow):
            return
        if getattr(self.shell, "navigation_overlay", False):
            if self.overlay is None:
                self.overlay = QWidget(window.centralWidget())
                self.overlay.setObjectName("desktop.navigation-overlay")
                self.overlay.hide()
                self.shell.sidebar.attach(self.overlay)
            width = self.shell.rail_width()
            visible = self.shell.overlay_width()
            parent = self.overlay.parentWidget()
            top = self.widget.mapTo(parent, self.widget.rect().bottomLeft()).y() + 1
            self.overlay.setGeometry(visible - width, top, width, max(1, parent.height() - top))
            self.overlay.setVisible(visible > 0)
            if visible:
                self.overlay.raise_()
        t = self.shell.appearance.palette
        windows_caption = QApplication.platformName() == "windows" and hasattr(Qt, "ExpandedClientAreaHint")
        unified = windows_caption or _mac_title_bar()
        if unified and not window.windowFlags() & Qt.ExpandedClientAreaHint:
            visible = window.isVisible()
            flags = window.windowFlags() | Qt.ExpandedClientAreaHint | Qt.NoTitleBarBackgroundHint
            if windows_caption:
                flags |= Qt.CustomizeWindowHint
            window.setWindowFlags(flags)
            window.setAttribute(Qt.WA_ContentsMarginsRespectsSafeArea, False)
            if visible:
                window.show()
        handle = window.windowHandle()
        if windows_caption and handle:
            # QWidget normalizes title hints. Clear only the caption text on
            # QWindow, retaining high bits such as CustomizeWindowHint.
            flags = Qt.WindowType(int(window.windowFlags()) & ~int(Qt.WindowTitleHint))
            if handle.flags() != flags:
                handle.setFlags(flags)
        height = max(32, handle.safeAreaMargins().top()) if unified and handle else 32
        DesktopGroup.sync(window, self.shell.appearance)
        if self.last == (t, height, window):
            return
        self.last = (t, height, window)
        self.t = t
        if _mac_title_bar():
            _hide_mac_title(window)
        if QApplication.platformName() == "windows" and not unified:
            from pyrolyze._windows_caption import apply_caption
            apply_caption(int(window.winId()), dark=t.scheme == "dark", canvas=t.canvas, text=t.text)
        self.widget.setMinimumHeight(height)
        _theme_window(window, t)

    def close(self):
        if self.overlay is not None:
            self.shell.sidebar.detach(self.overlay)
            self.overlay.deleteLater()
            self.overlay = None
        self.controls.clear()


class Keys(QObject):
    def eventFilter(self, obj, event):
        if (
            event.type() == QEvent.KeyPress
            and not QApplication.activePopupWidget()
            and not QApplication.activeModalWidget()
            and not isinstance(QApplication.focusWidget(), QLineEdit)
        ):
            combo = event.keyCombination()
            from PySide6.QtGui import QKeySequence

            chord = (
                QKeySequence(combo)
                .toString()
                .replace("Ctrl+", "Mod+")
                .replace("Meta+", "Mod+")
            )
            return self.shell.shortcut(chord)
        return False


def run(root, host, seconds):
    app = root.host.app
    host.set_quit(app.exit)
    timer = QTimer()
    # Native macOS titles and Qt's expanded Windows caption controls use
    # the application scheme independently of the widget stylesheet.
    hints = app.styleHints() if app.platformName() == "cocoa" or (
        app.platformName() == "windows" and hasattr(Qt, "ExpandedClientAreaHint")
    ) else None
    if hints is not None:
        previous = hints.colorScheme()

        def sync_scheme():
            dark = host.appearance.palette.scheme == "dark"
            scheme = Qt.ColorScheme.Dark if dark else Qt.ColorScheme.Light
            if hints.colorScheme() != scheme:
                hints.setColorScheme(scheme)
                # A native scheme change can repolish even explicitly colored
                # widgets after the plugin has already presented its new theme.
                for surface in host.views.values():
                    surface.last = None
                    surface.window()._desktop_appearance = None

        sync_scheme()
        timer.timeout.connect(sync_scheme)
    timer.timeout.connect(host.tick)
    timer.start(32)
    keys = Keys()
    keys.shell = host
    app.installEventFilter(keys)
    timeout = QTimer()
    if seconds:
        timeout.setSingleShot(True)
        timeout.timeout.connect(app.quit)
        timeout.start(round(seconds * 1000))
    try:
        return root.host.exec()
    finally:
        app.removeEventFilter(keys)
        timeout.stop()
        timer.stop()
        if hints is not None and hints.colorScheme() != previous:
            hints.setColorScheme(previous)


def window_size(window):
    if window.isVisible() and not (window.isMaximized() or window.isMinimized() or window.isFullScreen()):
        return window.width(), window.height()


def resize_window(window, width, height):
    area = window.screen().availableGeometry()
    width = min(max(600, width), max(1, area.width() - 24))
    height = min(max(400, height), max(1, area.height() - 64))
    window.resize(width, height)
    window.move(area.center() - window.rect().center())


def placement(window):
    """Return a callback that restores the main window geometry."""
    geometry = window.saveGeometry()
    return lambda w: w.restoreGeometry(geometry)
