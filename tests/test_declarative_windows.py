"""Exercise declarative Qt windows through a single mounted application root."""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap

import pytest


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_windows_render_close_confirmation_and_keep_siblings(mode: str) -> None:
    _run(mode, _SCENARIO)


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_standalone_portable_window_owns_children_and_allows_native_close(mode: str) -> None:
    _run(mode, _STANDALONE)


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_empty_root_is_opt_in_and_can_reopen_during_event_loop(mode: str) -> None:
    _run(mode, _EMPTY_ROOT)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows caption geometry")
def test_client_caption_retains_resize_margin_without_visible_seam():
    import ctypes as c
    from ctypes import wintypes as wt

    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication
    from pyrolyze_qt6.windows import QtWindow

    app = QApplication.instance() or QApplication([])
    if app.platformName() != "windows" or not hasattr(Qt, "ExpandedClientAreaHint"):
        pytest.skip("requires native Windows and expanded client area")
    window = QtWindow()
    window.setWindowFlags(window.windowFlags() | Qt.ExpandedClientAreaHint | Qt.NoTitleBarBackgroundHint)
    window.resize(640, 400)
    user = c.windll.user32
    try:
        window.show()
        for state in (window.showNormal, window.showMaximized, window.showNormal):
            state()
            app.processEvents()
            hwnd = wt.HWND(int(window.winId()))
            # Exercise both focus transitions. A QWidget grab or PrintWindow
            # would repaint the client area and mask a second native caption.
            for active in (False, True):
                message = wt.MSG(hWnd=hwnd.value, message=0x0086, wParam=active)
                assert window.nativeEvent(b"windows_generic_MSG", c.addressof(message)) == (True, 1)
            frame, origin = wt.RECT(), wt.POINT()
            assert user.GetWindowRect(hwnd, c.byref(frame))
            assert user.ClientToScreen(hwnd, c.byref(origin))
            dpi = user.GetDpiForWindow(hwnd)
            margin = user.GetSystemMetricsForDpi(32, dpi) + user.GetSystemMetricsForDpi(92, dpi)
            if not window.isMaximized():
                assert origin.x - frame.left == margin - 1
                assert origin.y == frame.top
                point = (origin.x & 0xffff) | ((origin.y + 100) << 16)
                assert user.SendMessageW(hwnd, 0x84, 0, point) == 10  # HTLEFT
    finally:
        window.close()
        window.deleteLater()


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_title_menu_fits_its_label_and_leaves_drag_space(mode):
    _run(mode, _TITLE_SIZE)


@pytest.mark.skipif(sys.platform != "darwin", reason="native macOS caption geometry")
@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_mac_menu_and_floating_caption(mode):
    pytest.importorskip("PIL.ImageQt")
    from PySide6.QtCore import Qt

    if not hasattr(Qt, "ExpandedClientAreaHint"):
        pytest.skip("requires expanded client area")
    _run(mode, _MAC_CAPTION, platform="cocoa")


def _run(mode: str, source: str, *, platform="offscreen") -> None:
    result = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(source)],
        env={**os.environ, "QT_QPA_PLATFORM": platform, "PYROLYZE_RUNTIME_MODE": mode},
        capture_output=True,
        text=True,
        check=False,
        timeout=25,
    )
    assert result.returncode == 0, result.stdout + result.stderr


_EMPTY_ROOT = '''
from PySide6.QtCore import QTimer
from shiboken6 import isValid

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_qt6.native_host import mount_root

source = """
from pyrolyze.api import pyrolyze, use_effect, use_state
from pyrolyze.windows import Window

def observe(events):
    events.append("app mounted")
    return lambda: events.append("app unmounted")

@pyrolyze
def panel(events):
    Window("Conditional", on_unmount=lambda _window: events.append("window unmounted"))

@pyrolyze
def app(controls, events, initially_open):
    opened, set_opened = use_state(initially_open)
    controls["set_opened"] = set_opened
    use_effect(lambda: observe(events), deps=())
    if opened:
        with panel(events):
            pass
"""
app = load_transformed_namespace(source, module_name="qt_empty_root")["app"]

controls = {}
root = mount_root(app, controls, [], True)
try:
    controls["set_opened"](False)
    try:
        root.context.run_pending_invalidations()
        root.reconcile()
    except ValueError as error:
        assert "received 0" in str(error)
    else:
        raise AssertionError("empty render accepted without the flag")
finally:
    root.close()

try:
    mount_root(app, {}, [], False, allow_empty_root=True)
except ValueError as error:
    assert "received 0" in str(error)
else:
    raise AssertionError("the flag allowed an empty initial mount")

events = []
root = mount_root(app, controls, events, True, allow_empty_root=True)
root.host.app.setQuitOnLastWindowClosed(False)
original = root.widget
setter = controls["set_opened"]

def remove():
    assert original.isVisible()
    setter(False)
    QTimer.singleShot(35, reopen)

def reopen():
    assert root.windows == () and root.widget is None and not root.closed
    assert not isValid(original) or not original.isVisible()
    assert events == ["app mounted", "window unmounted"]
    setter(True)
    QTimer.singleShot(35, finish)

def finish():
    assert root.widget is not original and root.widget.isVisible()
    assert events == ["app mounted", "window unmounted"]
    root.host.app.exit(0)

watchdog = QTimer()
watchdog.setSingleShot(True)
watchdog.timeout.connect(lambda: root.host.app.exit(1))
try:
    QTimer.singleShot(0, remove)
    watchdog.start(2000)
    assert root.host.exec() == 0
finally:
    watchdog.stop()
    root.close()
assert events == ["app mounted", "window unmounted", "app unmounted", "window unmounted"]
'''


_SCENARIO = '''
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QPushButton

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_qt6.native_host import mount_root

namespace = load_transformed_namespace(
    """
from pyrolyze.api import mount, pyrolyze, use_state
from pyrolyze.windows import Window, WindowRoot, child_windows
from pyrolyze_qt6.generated_library import PySide6UiLibrary as W


@pyrolyze
def app(probe):
    document_open, set_document_open = use_state(True)
    close_requested, set_close_requested = use_state(False)
    preview_open, set_preview_open = use_state(False)
    center, set_center = use_state(True)
    probe["set_preview_open"] = set_preview_open
    probe["set_center"] = set_center

    def request_close():
        probe["close_requests"] += 1
        set_close_requested(True)

    with WindowRoot():
        if document_open:
            with Window("Document", center=center, on_close_requested=request_close):
                W.CQLabel("Unsaved document", minimumWidth=550, minimumHeight=420)
                with mount(child_windows):
                    Window("Inspector")
                    if close_requested:
                        with Window("Confirm"):
                            with W.CQWidget():
                                with W.CQVBoxLayout():
                                    W.CQPushButton("Cancel", on_clicked=lambda: set_close_requested(False))
                                    W.CQPushButton("Discard", on_clicked=lambda: set_document_open(False))
        Window("Peer")
        if preview_open:
            Window("Preview")
""",
    module_name="qt_declarative_windows",
)
probe = {"close_requests": 0}
root = mount_root(namespace["app"], probe)


def flush():
    for _ in range(6):
        root.host.app.processEvents()


def windows():
    return {w.windowTitle(): w for w in QApplication.topLevelWidgets() if w.isVisible()}


def click(window, label):
    button = next(b for b in window.findChildren(QPushButton) if b.text() == label)
    button.click()
    flush()


try:
    assert root.widget is None
    assert windows() == {}
    root.host.show()
    flush()
    initial = windows()
    assert set(initial) == {"Document", "Inspector", "Peer"}, set(initial)
    document, inspector, peer = (initial[name] for name in ("Document", "Inspector", "Peer"))
    assert root.windows == (document, peer)
    assert document.parentWidget() is None
    assert peer.parentWidget() is None
    assert inspector.isWindow()
    assert inspector.windowHandle().transientParent() is document.windowHandle()
    assert document.width() >= 550 and document.height() >= 420
    assert document.frameGeometry().center() == document.screen().availableGeometry().center()
    document.move(40, 60)
    flush()
    moved_position = document.pos()

    assert inspector.close()  # An omitted callback preserves immediate closing.
    assert not inspector.isVisible()
    assert probe["close_requests"] == 0
    probe["set_preview_open"](True)
    flush()
    assert set(windows()) == {"Document", "Peer", "Preview"}
    assert windows()["Peer"] is peer
    assert document.pos() == moved_position
    probe["set_center"](False)
    flush()
    assert document.pos() == moved_position
    probe["set_center"](True)
    flush()
    assert document.frameGeometry().center() == document.screen().availableGeometry().center()

    assert not document.close()
    flush()
    assert probe["close_requests"] == 1
    assert windows()["Document"] is document
    confirm = windows()["Confirm"]
    assert confirm.windowHandle().transientParent() is document.windowHandle()
    click(confirm, "Cancel")
    assert "Confirm" not in windows()
    assert windows()["Document"] is document

    assert not document.close()
    flush()
    click(windows()["Confirm"], "Discard")
    assert set(windows()) == {"Peer", "Preview"}
    assert windows()["Peer"] is peer
    assert probe["close_requests"] == 2

    assert peer.close()
    QTimer.singleShot(0, lambda: probe["set_preview_open"](False))
    watchdog = QTimer()
    watchdog.setSingleShot(True)
    watchdog.timeout.connect(lambda: root.host.app.exit(1))
    watchdog.start(2000)
    assert root.host.app.exec() == 0
    watchdog.stop()
    assert windows() == {}
finally:
    root.close()
    flush()
assert windows() == {}
'''


_STANDALONE = '''
from PySide6.QtWidgets import QApplication

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_qt6.native_host import mount_root

namespace = load_transformed_namespace(
    """
from pyrolyze.api import mount, pyrolyze, use_state
from pyrolyze.windows import Window, child_windows


@pyrolyze
def app(probe):
    guard_close, set_guard_close = use_state(True)
    min_width, set_min_width = use_state(300)
    probe["set_guard_close"] = set_guard_close
    probe["set_min_width"] = set_min_width

    def request_close():
        probe["close_requests"] += 1

    with Window(
        "Standalone", min_width=min_width, min_height=220,
        on_close_requested=request_close if guard_close else None,
    ):
        with mount(child_windows):
            Window("Owned")
""",
    module_name="qt_standalone_window",
)
probe = {"close_requests": 0}
root = mount_root(namespace["app"], probe)


def flush():
    for _ in range(6):
        root.host.app.processEvents()


def visible_titles():
    return {w.windowTitle() for w in QApplication.topLevelWidgets() if w.isVisible()}


try:
    assert root.windows == (root.widget,)
    root.host.show()
    assert visible_titles() == {"Standalone", "Owned"}
    assert (root.widget.minimumWidth(), root.widget.minimumHeight()) == (300, 220)
    probe["set_min_width"](520)
    flush()
    assert root.widget.width() >= 520
    assert (root.widget.minimumWidth(), root.widget.minimumHeight()) == (520, 220)
    probe["set_min_width"](0)
    flush()
    assert (root.widget.minimumWidth(), root.widget.minimumHeight()) == (0, 220)

    assert not root.widget.close()
    flush()
    assert probe["close_requests"] == 1

    probe["set_guard_close"](False)
    flush()
    assert root.widget.close()
    assert visible_titles() == set()
finally:
    root.close()
    flush()
assert probe["close_requests"] == 1
'''

_CAPTION_SETUP = '''
import ctypes as c
from types import SimpleNamespace

from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QWidget

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze.runtime import ExternalStoreRef
from pyrolyze_qt6.extensions.desktop import Caption, TitleMenu
from pyrolyze_qt6.native_host import mount_root

namespace = load_transformed_namespace(
    """
from pyrolyze.api import pyrolyze
from pyrolyze.windows import Window, WindowRoot
from pyrolyze_qt6.extensions.desktop import _TitleButton, _flush
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Q

@pyrolyze
def app(host):
    with WindowRoot():
        with Window("Example", width=720, height=360):
            with Q.CQWidget():
                with Q.CQVBoxLayout(on_mount=_flush):
                    _TitleButton(host)
                    Q.CQTextEdit()
        with Window("Torn out", width=480, height=320):
            with Q.CQWidget():
                with Q.CQVBoxLayout(on_mount=_flush):
                    Q.CQWidget(objectName="caption")
                    Q.CQTextEdit()
""",
    module_name="test_caption",
)
palette = SimpleNamespace(canvas="#333333", text="#ffffff", panel="#666666",
                          accent="#2277cc", on_accent="#ffffff", window="#222222")
appearance = SimpleNamespace(palette=palette, zoom=1., font_scale=10)
ref = ExternalStoreRef("appearance", lambda callback: lambda: None, lambda: appearance)
clicked = []
host = SimpleNamespace(title="Example", appearance=appearance,
                       appearance_ref=lambda: ref, popup=lambda: clicked.append(True))
bar = host.bar = SimpleNamespace(shell=host, kind="bar", detach=lambda button: None)
bar.attach = lambda button: setattr(host, "menu", TitleMenu(button, bar))
root = mount_root(namespace["app"], host)
app = root.host.app

def settle():
    for _ in range(6):
        app.processEvents()

'''


_TITLE_SIZE = _CAPTION_SETUP + '''
try:
    root.host.show()
    settle()
    menu = host.menu.widget
    drag = menu.window().findChild(QWidget, "title-drag-space")
    prefix = menu.text().removesuffix(host.title)
    for title, pixels in (("Example Design Studio", 13), ("Example Design Studio", 24), ("CAD", 12)):
        menu.setText(prefix + title)
        menu.setStyleSheet(menu.styleSheet() + f"QPushButton {{font-size:{pixels}px;}}")
        settle()
        assert menu.width() == menu.sizeHint().width(), (menu.width(), menu.sizeHint())
        assert menu.width() >= menu.fontMetrics().horizontalAdvance(menu.text()) + 22
        assert drag.width() > 100
    menu.click()
    assert clicked == [True]
finally:
    root.close()
'''


_MAC_CAPTION = _CAPTION_SETUP + '''
assert app.platformName() == "cocoa"

def drag(widget):
    win = widget.window()
    before = win.pos()
    point = QPoint(108, 14)
    delta = QPoint(34, 6)
    assert win.childAt(widget.mapTo(win, point)) == widget
    QTest.mousePress(widget, Qt.LeftButton, Qt.NoModifier, point)
    QTest.mouseMove(widget, point + delta)
    QTest.mouseRelease(widget, Qt.LeftButton, Qt.NoModifier, point)
    settle()
    assert win.pos() - before == delta, (before, win.pos())

try:
    main, floating = root.windows
    for window in root.windows:
        window.setWindowOpacity(0)
        window.setAttribute(Qt.WA_ShowWithoutActivating)
    root.host.show()
    settle()
    host.menu.refresh()
    cap = Caption(floating.findChild(QWidget, "caption"), host, None)
    cap.t, cap.header_height = palette, 32
    cap.float_header = cap.create_header()
    cap.arrange()
    settle()
    # Inspect the real Cocoa title visibility, independently of Qt's caption flags.
    objc = c.CDLL(None)
    ptr = c.c_void_p
    sel = c.CFUNCTYPE(ptr, c.c_char_p)(("sel_registerName", objc))
    get_window = c.CFUNCTYPE(ptr, ptr, ptr)(("objc_msgSend", objc))
    visibility = c.CFUNCTYPE(c.c_long, ptr, ptr)(("objc_msgSend", objc))
    button = c.CFUNCTYPE(ptr, ptr, ptr, c.c_ulong)(("objc_msgSend", objc))
    assert main.windowTitle() == "Example"
    for window in root.windows:
        native = get_window(int(window.winId()), sel(b"window"))
        assert native and visibility(native, sel(b"titleVisibility")) == (1 if window is main else 0)
        assert all(button(native, sel(b"standardWindowButton:"), i) for i in range(3))
        assert window.windowFlags() & Qt.ExpandedClientAreaHint
        assert window.windowFlags() & Qt.WindowTitleHint
        assert window.windowHandle().safeAreaMargins().top() > 0
        assert window.frameGeometry().top() == window.geometry().top()
    menu = host.menu.widget
    center = menu.mapTo(main, menu.rect().center())
    assert menu.mapTo(main, QPoint()).x() >= 72
    assert center.y() < main.windowHandle().safeAreaMargins().top()
    QTest.mouseClick(menu, Qt.LeftButton)
    assert clicked == [True]
    drag(main.findChild(QWidget, "title-drag-space"))
    drag(cap.widget)
    assert floating.childAt(cap.float_header.mapTo(floating, cap.float_header.rect().center())) == cap.float_header
    assert clicked == [True]
finally:
    root.close()
'''


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_inspection_binding_updates_and_disposes(mode):
    _run(mode, _INSPECTION, platform="cocoa" if sys.platform == "darwin" else "offscreen")


_INSPECTION = """
from dataclasses import replace
from types import SimpleNamespace
from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QPushButton, QWidget
from pyrolyze_qt6.extensions.desktop import _theme_window
from pyrolyze_qt6.extensions.inspection import Action, ImageView, Outline, Row, SurfaceBinding

app = QApplication([])
host = QWidget()
host.setAttribute(Qt.WA_DontShowOnScreen)
binding = SurfaceBinding()
actions = []
row = Row(1, None, 'Group', 'group', None, False)
outline = Outline('inspect', ('Entry', 'On'), ('Group', 'Type'), 0, actions.append,
                  Action('+', lambda: actions.append('extra')), (row,), actions.append,
                  lambda value, checked: actions.append((value, checked)), (), ())
binding.update(outline)
binding.attach(host)
host.show()
app.processEvents()
item = binding.widget.rows[1]
assert item.checkState(1) == Qt.PartiallyChecked
binding.update(replace(outline, rows=(replace(row, checked=True),)))
assert item.checkState(1) == Qt.Checked and not actions
item.setCheckState(1, Qt.Unchecked)
assert actions == [('group', False)]
binding.detach(host)
host.close()

class Renderer:
    def render(self, state, w, h):
        return bytes([255, 0, 0, 255]) * w * h, (w, h)
    def close(self):
        actions.append('closed')

host = QWidget()
binding = SurfaceBinding()
host.setAttribute(Qt.WA_DontShowOnScreen)
theme = SimpleNamespace(canvas='#e6e7ea', panel='#dcdee3', muted='#566174', text='#222222',
                        border='#b8bec9', window='#f5f6f8')
dark = SimpleNamespace(canvas='#1f2125', panel='#26282d', muted='#adb5c3', text='#d6d8dd',
                       border='#414956', window='#2c2f34')
_theme_window(host, theme)
host.resize(640, 480)
labels = ('Open', 'Models', 'Parts', 'Fit', 'Restore all', 'PNG', 'Undo', 'Redo', 'New view', 'Compare')
buttons = tuple(Action(label, lambda: actions.append('test'), label != 'Redo') for label in labels)
spec = ImageView('picture', 1, Renderer, actions.append, buttons,
                 (0, 0, True), actions.append, theme, '#ffffff', 'Image', '', 'sample.png')
binding.update(spec)
binding.attach(host)
host.show()
app.processEvents()
binding.widget.canvas.grab()
assert binding.widget.canvas.image.pixelColor(0, 0).name() == '#ff0000'
palette = binding.widget.palette_widget
controls = list(binding.widget.buttons.values())
for colors, scheme in ((theme, Qt.ColorScheme.Light), (dark, Qt.ColorScheme.Dark)):
    if app.platformName() == 'cocoa':
        app.styleHints().setColorScheme(scheme)
    _theme_window(host, colors)
    binding.update(replace(spec, theme=colors))
    app.processEvents()
    assert host.palette().color(QPalette.Window).name() == colors.canvas
    assert host.palette().color(QPalette.WindowText).name() == colors.text
    for control in [palette.toggle, *controls]:
        natural = QPushButton(control.text()).sizeHint()
        assert control.sizeHint() == natural, control.text()
        assert control.height() >= natural.height()
        assert control.width() >= natural.width()
        assert control.parentWidget().rect().contains(control.geometry())
        center = control.rect().center()
        assert palette.childAt(control.mapTo(palette, center)) == control
        assert control.hitButton(center)
    for upper, lower in zip(controls, controls[2:]):
        assert upper.geometry().bottom() < lower.y()
QTest.mouseClick(binding.widget.buttons['Redo'], Qt.LeftButton)
assert 'test' not in actions
QTest.mouseClick(binding.widget.buttons['Open'], Qt.LeftButton)
binding.detach(host)
assert actions[-2:] == ['test', 'closed']
host.close()
"""
