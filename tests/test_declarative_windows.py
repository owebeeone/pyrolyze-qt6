"""Exercise declarative Qt windows through a single mounted application root."""

from __future__ import annotations

import os
from pathlib import Path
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
from unittest.mock import patch
from PySide6.QtGui import QWindow

assert app.platformName() == "cocoa"

def drag(widget):
    win = widget.window()
    before = win.pos()
    point = QPoint(108, 14)
    delta = QPoint(34, 6)
    assert win.childAt(widget.mapTo(win, point)) == widget
    # QtTest supplies widget events, not a native Cocoa drag session.
    # Exercise both handoff decisions on the real window. If Cocoa takes
    # ownership, the widget must not also move the window itself.
    for accepted in (True, False):
        requests = []
        def start_move(handle):
            requests.append(handle)
            return accepted

        with patch.object(QWindow, "startSystemMove", start_move):
            QTest.mousePress(widget, Qt.LeftButton, Qt.NoModifier, point)
            QTest.mouseMove(widget, point + delta)
            QTest.mouseRelease(widget, Qt.LeftButton, Qt.NoModifier, point)
            settle()
        assert requests == [win.windowHandle()], requests
        expected = before if accepted else before + delta
        assert win.pos() == expected, (accepted, before, expected, win.pos())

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
from PySide6.QtWidgets import QApplication, QPushButton, QWidget, QWidgetItem
from pyrolyze_qt6.extensions.controls import DesktopButton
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
assert isinstance(host.findChild(QPushButton, 'inspect.extra'), DesktopButton)
assert binding.widget.layout().itemAt(0).layout().spacing() == 4
item = binding.widget.rows[1]
from pyrolyze_qt6.extensions.controls import DesktopGroup
for scale, base, panel, ink in [(10, '#fafafa', '#dadada', '#121212'), (14, '#151a22', '#1c232e', '#dde3ee')]:
    colors = SimpleNamespace(window=base, panel=panel, text=ink, muted='#707070', scheme='dark' if scale == 14 else 'light',
                             accent='#e2b04a', on_accent='#1a1405', border=panel)
    DesktopGroup.sync(host, SimpleNamespace(palette=colors, zoom=1, font_scale=scale))
    app.processEvents()
    tree = binding.widget.tree
    assert tree.palette().color(QPalette.Base).name() == base
    assert tree.palette().color(QPalette.AlternateBase).name() == panel
    assert tree.palette().color(QPalette.Highlight).name() == colors.accent
    assert tree.palette().color(QPalette.Disabled, QPalette.Text).name() == colors.muted
    assert tree.font().pixelSize() == binding.widget.mode.font().pixelSize() == round(1.3 * scale)
    assert tree.header().palette().color(QPalette.WindowText).name() == ink
DesktopGroup.sync(host, SimpleNamespace(theme='gyldan', palette=colors, zoom=1, font_scale=10))
app.processEvents()
assert binding.widget.palette().color(QPalette.Window).name() == '#323232'
assert tree.palette().color(QPalette.Base).name() == '#323232'
assert tree.palette().color(QPalette.AlternateBase).name() == '#3a3a3a'
assert tree.palette().color(QPalette.Highlight).name() == colors.accent
assert item.checkState(1) == Qt.PartiallyChecked
binding.update(replace(outline, rows=(replace(row, checked=True),)))
assert item.checkState(1) == Qt.Checked and not actions
def has_accent(widget):
    image = widget.grab().toImage()
    return any(image.pixelColor(x, y).name() == colors.accent
               for x in range(image.width()) for y in range(image.height()))
assert has_accent(tree.viewport())
if app.platformName() == 'cocoa':
    assert has_accent(binding.widget.mode)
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
assert palette.layout().spacing() == 5
assert palette.grid.horizontalSpacing() == 4
assert palette.grid.verticalSpacing() >= 4
for colors, scheme in ((theme, Qt.ColorScheme.Light), (dark, Qt.ColorScheme.Dark)):
    if app.platformName() == 'cocoa':
        app.styleHints().setColorScheme(scheme)
    _theme_window(host, colors)
    for expanded in (False, True):
        binding.update(replace(spec, theme=colors, position=(0, 0, expanded)))
        app.processEvents()
        frame = palette.outline.boundingRect()
        assert frame.top() >= 1 and frame.bottom() + 2 <= palette.height()
        assert frame.left() >= 1 and frame.right() + 1 <= palette.width()
        # Compare the layout bezels, excluding the native transparent margins.
        header = QWidgetItem(palette.toggle).geometry()
        assert header.top() - frame.top() - 0.5 == 5
        assert header.left() - frame.left() - 14.5 == 5
        assert frame.right() - header.right() - 1.5 == 5
        last = QWidgetItem(controls[-1]).geometry().translated(palette.body.pos()) if expanded else header
        lower = frame.bottom() - 0.5 - (last.bottom() + 1)
        if expanded:
            first, second, third = [QWidgetItem(c).geometry() for c in controls[:3]]
            assert second.left() - first.right() - 1 == 4
            assert third.top() - first.bottom() - 1 == max(2, first.top()) + 2
            assert palette.body.y() - header.bottom() - 1 == 5
            assert lower == collapsed_lower
        else:
            collapsed_lower = lower
            assert lower >= 5
        # Sample the lower grip edge where the collapsed outline used to clip.
        image = palette.grab().toImage()
        scale = image.devicePixelRatio()
        x = round(9 * scale)
        y = int(palette.grip.bottom() * scale)
        assert image.pixelColor(x, y).name() == colors.muted
        assert palette.mask().contains(palette.grip.center().toPoint())
        QTest.mouseClick(palette.toggle, Qt.LeftButton)
        assert actions.pop() == (0, 0, not expanded)
    assert host.palette().color(QPalette.Window).name() == colors.canvas
    assert host.palette().color(QPalette.WindowText).name() == colors.text
    for control in [palette.toggle, *controls]:
        assert isinstance(control, DesktopButton)
        natural = QPushButton(control.text()).sizeHint()
        assert control.sizeHint() == natural, control.text()
        assert control.height() >= natural.height()
        assert control.width() >= natural.width()
        assert control.parentWidget().rect().contains(control.geometry())
        center = control.rect().center()
        assert palette.childAt(control.mapTo(palette, center)) == control
        assert control.hitButton(center)
        # Native button rectangles can overlap in their transparent margins.
        # Every clickable row must still belong to this button.
        point = control.rect().center()
        for y in range(control.height()):
            point.setY(y)
            if control.hitButton(point):
                assert palette.childAt(control.mapTo(palette, point)) == control, control.text()
# Theme switches and changing both desktop scales must reach the children
# of the styled palette as well as the palette container.
from pyrolyze_qt6.extensions.controls import ControlSpacing, text_size
for scheme, base in [('dark', dark), ('light', theme)]:
    colors = SimpleNamespace(**vars(base), scheme=scheme, accent='#e2b04a', on_accent='#191919')
    for zoom, font in [(1, 10.5), (1, 12.5), (1, 13), (1, 15), (1.5, 15), (.7, 10), (1, 10)]:
        appearance = SimpleNamespace(palette=colors, zoom=zoom, font_scale=font)
        DesktopGroup.sync(host, appearance)
        for expanded in [False, True]:
            binding.update(replace(spec, theme=colors, position=(0, 0, expanded)))
            app.processEvents()
            assert palette.grid.horizontalSpacing() == ControlSpacing(zoom).button_gap
            assert palette.mask().contains(palette.grip.center().toPoint())
            assert palette.outline.boundingRect().bottom() + 2 <= palette.height()
            for b in [palette.toggle, *controls]:
                assert b.font().pixelSize() == text_size(appearance)
                if b.isVisible():
                    area = QWidgetItem(b).geometry()
                    assert b.parentWidget().rect().contains(area), (zoom, font, b.text(), area)
                    assert area.width() >= b.fontMetrics().horizontalAdvance(b.text()), b.text()
                    assert area.height() >= b.fontMetrics().height(), (b.text(), area)
                    center = b.mapTo(palette, b.rect().center())
                    assert palette.childAt(center) == b and palette.mask().contains(center)
            QTest.mouseClick(palette.toggle, Qt.LeftButton)
            assert actions.pop() == (0, 0, not expanded)
QTest.mouseClick(binding.widget.buttons['Redo'], Qt.LeftButton)
assert 'test' not in actions
QTest.mouseClick(binding.widget.buttons['Open'], Qt.LeftButton)
binding.detach(host)
assert actions[-2:] == ['test', 'closed']
host.close()
"""


def test_panel_and_studio_preserve_native_controls():
    studio = Path(__file__).resolve().parents[1] / "examples" / "studio"
    _run("transactional", f"import sys\nsys.path.insert(0, {str(studio)!r})\n" + _NATIVE_CONTROLS,
         platform="cocoa" if sys.platform == "darwin" else "offscreen")


_NATIVE_CONTROLS = """
from types import SimpleNamespace
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMessageBox, QPushButton, QWidget
from pyrolyze.desktop import PanelItem
from pyrolyze_qt6.extensions import desktop
from pyrolyze_qt6.extensions.controls import DesktopButton, DesktopLabel
import run_studio
import studio_theme

app = QApplication([])
host = QWidget()
host.setAttribute(Qt.WA_DontShowOnScreen)
surface = desktop.Surface(host, SimpleNamespace(kind='page', shell=None, accessible=lambda item: item.label))
surface.t = SimpleNamespace(text='#222222', muted='#555555', window='#ffffff', panel='#eeeeee', accent='#225588')
surface.bg = surface.t.window
for kind in ('button', 'check', 'input'):
    item = PanelItem(kind, kind, 'Apply', value='value' if kind == 'input' else True)
    for height in (22, 48):
        surface.put(item, (0, 0, 200, height), 12)
    control = surface.controls[kind]
    assert not control.styleSheet(), kind
    assert control.font().pixelSize() == 12
surface.put(PanelItem('file', 'heading', 'SpacerStack.3mf'), (0, 48, 220, 32), 16)
surface.put(PanelItem('path', 'hint', 'A long path to a model file'), (0, 80, 96, 80), 12)
assert isinstance(surface.controls['button'], DesktopButton)
assert isinstance(surface.controls['file'], DesktopLabel)
assert surface.controls['file'].font().bold()
assert surface.controls['path'].wordWrap()
assert surface.controls['check'].isChecked()
assert surface.controls['input'].text() == 'value'

class MenuProbe(desktop.QMenu):
    def exec(self, point):
        assert not self.styleSheet()
        assert [action.isEnabled() for action in self.actions()] == [True, False]
        return self.actions()[0]

desktop.QMenu = MenuProbe
surface.controls['menu'] = surface.controls['button']
chosen = []
surface.menu([PanelItem('open', 'button', 'Open', lambda: chosen.append('open')),
              PanelItem('reset', 'button', 'Reset', enabled=False)])
assert chosen == ['open']

root = run_studio.build_app_root()
try:
    window = root.widget
    window.setAttribute(Qt.WA_DontShowOnScreen)
    window.setStyleSheet(studio_theme.VS_CODE_STUDIO_STYLESHEET)
    root.host.show()
    dialog = QMessageBox(window)
    dialog.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
    tab = window.findChild(QPushButton, 'studio:editor:tab:1')
    for scheme in (Qt.ColorScheme.Light, Qt.ColorScheme.Dark):
        if app.platformName() == 'cocoa':
            app.styleHints().setColorScheme(scheme)
        app.processEvents()
        for button in (tab, dialog.button(QMessageBox.Ok)):
            native = QPushButton(button.text())
            native.setFont(button.font())
            assert button.sizeHint() == native.sizeHint()
        assert tab.height() >= tab.sizeHint().height()
finally:
    root.close()
"""


def test_settings_choices_keep_visible_edges_and_wrap_narrow_rows():
    _run("transactional", _CHOICES, platform="cocoa" if sys.platform == "darwin" else "offscreen")


_CHOICES = """
from types import SimpleNamespace
from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication, QWidget
from pyrolyze.desktop import PanelItem
from pyrolyze_qt6.extensions.controls import DesktopButton
from pyrolyze_qt6.extensions.desktop import Surface

app = QApplication([])
host = QWidget()
host.setAttribute(Qt.WA_DontShowOnScreen)
host.show()
items = [PanelItem(name, 'choice', name, value=name == 'System', row=row)
         for row, names in [('auto', ('System', 'Off')), ('speeds', ('Fast', 'Medium', 'Slow'))]
         for name in names]
swatch = Image.new('RGB', (18, 16), '#4488ff')
items.extend([PanelItem('selected', 'card', 'Light', image=swatch, value=True),
              PanelItem('other', 'card', 'Dark', image=swatch)])
appearance = SimpleNamespace(zoom=1, font_scale=10)
def contrast(first, second):
    def luminance(color):
        def linear(channel):
            return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        return sum(linear(c) * w for c, w in zip(color.getRgbF(), (0.2126, 0.7152, 0.0722)))
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)

shell = SimpleNamespace(appearance=appearance, views={}, revision=0, image_version=0)
panel = Surface(host, SimpleNamespace(kind='page', shell=shell, accessible=lambda i: i.label,
                                      items=lambda: items))
for scheme, text, bg, muted in [('light', '#2b2e33', '#f5f6f8', '#566174'),
                                ('dark', '#d6d8dd', '#2c2f34', '#adb5c3')]:
    appearance.palette = SimpleNamespace(scheme=scheme, text=text, window=bg, panel=bg,
                                         muted=muted, border=muted, accent='#6f9bff', on_accent='#111827')
    for width in (132, 290):
        host.resize(width, 450)
        panel.refresh()
        app.processEvents()
        controls = list(panel.controls.values())
        assert all(isinstance(c, DesktopButton) for c in controls)
        for i, control in enumerate(controls):
            assert all(not control.geometry().intersects(other.geometry()) for other in controls[:i])
            assert panel.body.rect().contains(control.geometry())
        selected, other = controls[:2]
        assert (selected.y() == other.y()) == (width == 290)
        if width == 290:
            assert other.x() - selected.geometry().right() - 1 == 4
        assert controls[2].y() - other.geometry().bottom() - 1 == 6
        assert controls[-1].y() - controls[-2].geometry().bottom() - 1 == 6
        assert all(not c.icon().isNull() for c in controls[-2:])
        edges = set()
        for control in controls:
            assert control.width() >= control.fontMetrics().horizontalAdvance(control.text()) + 10
            image = control.grab().toImage()
            y = image.height() // 2
            edge = image.pixelColor(0, y)
            face = image.pixelColor(round(2 * image.devicePixelRatio()), y)
            if control.isChecked():
                assert face.name() == (appearance.palette.accent if scheme == "dark" else text)
            else:
                edges.add(edge.name())
                assert contrast(edge, QColor(bg)) >= 3
                assert contrast(edge, face) >= 3
                assert contrast(face, QColor("#ffffff" if scheme == "dark" else text)) >= 4.5
        assert len(edges) == 1
for theme, expected in [('gyldan', '#323232'), ('dark', bg)]:
    shell.appearance = SimpleNamespace(theme=theme, palette=appearance.palette, zoom=1, font_scale=10)
    panel.refresh()
    app.processEvents()
    viewport = panel.scroll.viewport()
    assert viewport.grab().toImage().pixelColor(2, 2).name() == expected
shell.appearance = appearance
calls = []
shell.views[id(host)] = panel
panel.mount.invoke = lambda item: calls.append(item.id)
for key in ('Off', 'other'):
    panel.items[key] = PanelItem(key, panel.items[key].kind, key, lambda: None)
    panel.controls[key].click()
assert calls == ['Off', 'other']

from pyrolyze_qt6.extensions.controls import DesktopLabel
from PySide6.QtWidgets import QWidgetItem
shell.rail_width = lambda: 200
host.resize(200, 480)
overlay = QWidget(host)
overlay.resize(host.size())
overlay.show()
title = "Parts / " + "Long title " * 5 + " · 5"
items[:] = [PanelItem('title', 'heading', 'Windows'), PanelItem('show', 'button', 'Models'),
            PanelItem('current', 'choice', title, value=True)]
drawer = Surface(overlay, SimpleNamespace(kind='rail', shell=shell, accessible=lambda i: i.label,
                                       items=lambda: items))
drawer.refresh()
app.processEvents()
heading, command, current = drawer.controls.values()
assert isinstance(heading, DesktopLabel)
assert drawer.bg != appearance.palette.panel
assert current.isChecked() and current.text().endswith('5')
assert current.toolTip().endswith(title) and current.accessibleName() == title
assert not command.styleSheet() and not current.styleSheet()
assert current.font() == command.font()
def button_fill(control):
    image = control.grab().toImage()
    return image.pixelColor(image.width() - round(6 * image.devicePixelRatio()), image.height() // 2)
assert button_fill(current).name() == appearance.palette.accent
current.setDown(True)
assert button_fill(current).name() != appearance.palette.accent
current.setDown(False)
current.setEnabled(False)
assert button_fill(current).name() != appearance.palette.accent
current.setEnabled(True)
before = drawer.bg
gyldan = SimpleNamespace(scheme='dark', window='#151a22', panel='#1c232e', text='#dde3ee',
                         accent='#e2b04a', on_accent='#1a1405', muted='#8b96aa',
                         selection='#243347', link='#89b6ff', border='#262f3d')
shell.appearance = SimpleNamespace(theme='gyldan', palette=gyldan, zoom=1, font_scale=10)
drawer.refresh()
app.processEvents()
assert drawer.bg == "#282828" and drawer.bg != before
assert drawer.scroll.viewport().grab().toImage().pixelColor(1, 1).name() == drawer.bg
assert button_fill(current).name() == gyldan.accent
if app.platformName() == 'cocoa':
    app.styleHints().setColorScheme(Qt.ColorScheme.Dark)
    app.processEvents()
    panel.refresh()
    drawer.refresh()
    app.processEvents()
    assert button_fill(panel.controls['show']) == button_fill(command)
    if app.style().name() == "macos":
        from PySide6.QtWidgets import QStyle, QStyleOptionButton
        for scale, pixels in [(10.5, 14), (12.5, 16), (13, 17), (15, 20), (10, 13)]:
            shell.appearance = SimpleNamespace(theme='gyldan', palette=gyldan, zoom=1, font_scale=scale)
            panel.refresh()
            drawer.refresh()
            app.processEvents()
            assert current.isChecked() and not command.isChecked()
            for control in (panel.controls['show'], command, current):
                assert control.font().pixelSize() == pixels
                assert not control.styleSheet()
                if pixels >= 17:
                    assert control.height() > 32
                    face = QWidgetItem(control).geometry().translated(-control.pos())
                    assert face.height() >= control.fontMetrics().height()
                    image = control.grab().toImage()
                    ratio = image.devicePixelRatio()
                    y = round((face.top() + 1) * ratio)
                    # Large commands use a rounded face. The outside corner
                    # must expose a different color from the interior.
                    assert image.pixelColor(0, y) != image.pixelColor(round(9 * ratio), y)
                else:
                    assert control.height() == 32
                    option = QStyleOptionButton()
                    control.initStyleOption(option)
                    contents = control.style().subElementRect(QStyle.SE_PushButtonContents, option, control)
                    assert contents.height() >= control.fontMetrics().height()
                assert control.hitButton(control.rect().center())

# Measure after reflow at the test width and current theme. The previous
# compact layout can have extra wrapped rows.
host.resize(200, 480)
panel.refresh()
app.processEvents()
full = panel.body.height()
for height in (full, full - 1, full, full + 50, 52, full):
    host.resize(200, height)
    panel.refresh()
    app.processEvents()
    bar = panel.scroll.verticalScrollBar()
    assert bar.isVisible() == (height < full)
    assert panel.body.width() == panel.scroll.viewport().width()
    button = panel.controls["show"]
    assert button.x() == panel.body.width() - button.geometry().right() - 1
    assert panel.scroll.width() - panel.body.width() == (bar.width() if bar.isVisible() else 0)
    if bar.isVisible():
        bar.setValue(bar.maximum())
        last = panel.controls["current"]
        assert last.mapTo(panel.scroll.viewport(), last.rect().center()).y() < height
host.resize(200, 480)
assert QWidgetItem(current).geometry().top() - QWidgetItem(command).geometry().bottom() - 1 == 6
for height, scrolling in [(480, False), (54, True), (480, False)]:
    overlay.resize(200, height)
    drawer.refresh()
    app.processEvents()
    bar = drawer.scroll.verticalScrollBar()
    assert bar.isVisible() == scrolling
    assert drawer.body.width() == drawer.scroll.viewport().width()
    assert command.x() == drawer.body.width() - command.geometry().right() - 1
    assert drawer.handle.x() == drawer.scroll.width()
    if scrolling:
        image = host.grab(overlay.geometry()).toImage()
        x = round((drawer.scroll.viewport().width() + 1) * image.devicePixelRatio())
        assert image.pixelColor(x, image.height() // 2).name() == drawer.bg
        bar.setValue(bar.maximum())
        assert current.mapTo(drawer.scroll.viewport(), current.rect().center()).y() < height
for control in (current, command):
    for y in range(control.height()):
        point = control.rect().center()
        point.setY(y)
        if control.hitButton(point):
            assert drawer.body.childAt(control.mapTo(drawer.body, point)) == control
host.close()
"""


def test_stationary_slider_keeps_screen_track_and_releases_capture():
    _run("transactional", _SLIDER, platform="cocoa" if sys.platform == "darwin" else "offscreen")


_SLIDER = """
from types import SimpleNamespace
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent, QWheelEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QWidget
from pyrolyze_qt6.extensions._slider import DesktopSlider, SliderRow

app = QApplication([])
host = QWidget()
host.setAttribute(Qt.WA_DontShowOnScreen)
host.resize(500, 300)
host.move(app.primaryScreen().availableGeometry().center() - host.rect().center())
changes = []
slider = DesktopSlider(host, changes.append)
slider.setGeometry(10, 50, 220, 28)
slider.setAccessibleName('Scale')
appearance = SimpleNamespace(palette=SimpleNamespace(window='#333333', panel='#222222',
                                                     text='#eeeeee', accent='#ffe181'))
item = SimpleNamespace(minimum=.7, maximum=1.5, step=.05, value=1, stationary=True, value_format='.0%')
slider.present(item, appearance)
host.show()
app.processEvents()

def send(kind, x):
    point = origin + QPoint(x, 14)
    app.sendEvent(slider, QMouseEvent(kind, QPointF(slider.mapFromGlobal(point)), QPointF(point),
                  Qt.NoButton if kind == QEvent.MouseMove else Qt.LeftButton,
                  Qt.NoButton if kind == QEvent.MouseButtonRelease else Qt.LeftButton, Qt.NoModifier))

def released():
    assert slider._overlay is None and QWidget.mouseGrabber() is None

assert not changes
wheel = QWheelEvent(QPointF(110, 14), QPointF(slider.mapToGlobal(QPoint(110, 14))), QPoint(),
                    QPoint(0, 120), Qt.NoButton, Qt.NoModifier, Qt.NoScrollPhase, False)
app.sendEvent(slider, wheel)
assert not changes and not wheel.isAccepted()
origin = slider.mapToGlobal(QPoint())
send(QEvent.MouseButtonPress, 110)
track = slider._overlay.track
slider.setGeometry(107, 130, 320, 40)
slider.present(item, appearance)
app.processEvents()
assert track.mapToGlobal(QPoint()) == origin, (track.mapToGlobal(QPoint()), origin)
assert track.width() == 220
assert QWidget.mouseGrabber() is slider
send(QEvent.MouseMove, 250)
assert changes[-1] == 1.5 and track.value() == slider.maximum()
assert '150%' in slider._overlay.readout.text()
send(QEvent.MouseButtonRelease, -30)
released()
assert slider.value() == 0 and changes[-1] == .7
origin = slider.mapToGlobal(QPoint())
send(QEvent.MouseButtonPress, 300)
QTest.keyClick(slider, Qt.Key_Escape)
released()
assert changes[-1] == .7
QTest.keyClick(slider, Qt.Key_Right)
assert changes[-1] == .75
for interrupt in (lambda: slider.setEnabled(False), slider.hide,
                  lambda: app.sendEvent(host, QEvent(QEvent.WindowDeactivate))):
    send(QEvent.MouseButtonPress, 150)
    interrupt()
    released()
    slider.setEnabled(True)
    slider.show()
item.stationary = False
slider.present(item, appearance)
send(QEvent.MouseButtonPress, 160)
assert slider._overlay is None
send(QEvent.MouseButtonRelease, 160)
changes.clear()
row = SliderRow(host, changes.append)
row.setAccessibleName("Font scale")
row.show()
appearance.zoom = 1.5
item.id = "font_scale-slider"
item.value_format = "g"
item.stationary = True
item.minimum, item.maximum, item.step, item.value = 5, 15, .5, 10
for scheme in ("light", "dark"):
    appearance.palette.scheme = scheme
    row.present(item, appearance)
    row.resize(104, row.sizeHint().height())
    app.processEvents()
    assert row.width() == 104, (row.size(), row.minimumSizeHint())
    assert row.rect().contains(row.more.geometry())
    assert row.less.geometry().right() < row.track.x()
    assert row.more.x() > row.track.geometry().right()
    assert row.less.accessibleName() == 'Decrease font scale'
    assert row.more.accessibleName() == 'Increase font scale'
assert not changes
QTest.mouseClick(row.more, Qt.LeftButton)
item.value = 10.5
row.present(item, appearance)
QTest.mouseClick(row.less, Qt.LeftButton)
assert changes == [10.5, 10]
for limit, button in [(5, row.less), (15, row.more)]:
    item.value = limit
    row.present(item, appearance)
    assert not button.isEnabled()
    QTest.mouseClick(button, Qt.LeftButton)
row.setEnabled(False)
row.present(item, appearance)
assert not any(c.isEnabled() for c in (row.less, row.track, row.more))
assert changes == [10.5, 10]
host.close()
"""


def test_inspection_drag_cursors_follow_button_chords():
    _run("transactional", _CURSORS, platform="cocoa" if sys.platform == "darwin" else "offscreen")


_CURSORS = """
from types import SimpleNamespace
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent, QWheelEvent
from PySide6.QtWidgets import QApplication
from pyrolyze_qt6.extensions.inspection import Canvas, ImageView
from pyrolyze_qt6.extensions._inspection_cursor import drag_cursor

app = QApplication([])
actions = []
spec = ImageView("viewer", None, None, lambda *args: actions.append(args), (), (0, 0, True),
                 None, None, "#ffffff", "", "", "sample.png")
assert not spec.cursor_zoom
canvas = Canvas(None, spec)
canvas.renderer = SimpleNamespace(pick=lambda x, y: (x, y))
for scale in (1, 2):
    images = []
    for mode in ('orbit', 'pan', 'zoom'):
        cursor = drag_cursor(mode, scale)
        assert cursor.hotSpot() == QPoint(18, 18)
        image = cursor.pixmap().toImage()
        assert image.width() == image.height() == 36 * scale
        assert image.devicePixelRatio() == scale
        assert image not in images
        images.append(image)

left, right, middle = Qt.LeftButton, Qt.RightButton, Qt.MiddleButton
held = Qt.NoButton
def toggle(button, expected, x=30, y=40):
    global held
    held ^= button
    kind = QEvent.MouseButtonPress if button & held else QEvent.MouseButtonRelease
    point = QPointF(x, y)
    app.sendEvent(canvas, QMouseEvent(kind, point, point, button, held, Qt.NoModifier))
    if expected:
        cursor = drag_cursor(expected, canvas.devicePixelRatioF())
        assert canvas.cursor().pixmap().toImage() == cursor.pixmap().toImage()
    else:
        assert canvas.cursor().shape() == Qt.OpenHandCursor

def move(x=37, y=64):
    point = QPointF(x, y)
    app.sendEvent(canvas, QMouseEvent(QEvent.MouseMove, point, point, Qt.NoButton, held, Qt.NoModifier))

toggle(left, 'orbit')
move()
assert actions[-1][0] == 'move' and not actions[-1][1][-1]
toggle(right, 'zoom')
move()
assert actions[-1] == ('zoom', 1)
toggle(left, 'pan')
move()
assert actions[-1][0] == 'move' and actions[-1][1][-1]
toggle(left, 'zoom')
toggle(right, 'orbit')
toggle(left, None)
toggle(middle, 'zoom')
toggle(middle, None)
assert not any(action[0] == 'select' for action in actions)
toggle(left, 'orbit')
toggle(left, None)
assert actions[-1] == ('select', (30, 40))

def wheel(x, y, angle):
    point = QPointF(x, y)
    event = QWheelEvent(point, point, QPoint(), QPoint(0, angle), held, Qt.NoModifier, Qt.NoScrollPhase, False)
    app.sendEvent(canvas, event)
    assert event.isAccepted()

wheel(11, 22, -60)
assert actions[-1] == ('wheel', -.5)
from dataclasses import replace
canvas.present(replace(spec, cursor_zoom=True))
canvas.resize(600, 300)
wheel(450, 75, 120)
wheel(0, 225, -60)
assert actions[-2:] == [('wheel', (1, .5, .25)), ('wheel', (-.5, -1, -.25))]
toggle(middle, 'zoom', 337.5, 75)
move(100, 99)
assert actions[-1] == ('zoom', (1, .125, .25))
# Wheel input does not replace a held drag anchor.
wheel(300, 150, 60)
move(500, 138)
assert actions[-2:] == [('wheel', (.5, 0, 0)), ('zoom', (-.5, .125, .25))]
toggle(middle, None)

canvas.resize(300, 600)
toggle(right, 'pan', 75, 225)
toggle(left, 'zoom', 225, 450)
move(150, 498)
assert actions[-1] == ('zoom', (2, .25, -.5))
# Retain the anchor while a chord changes but stays in zoom mode.
toggle(middle, 'zoom', 155, 500)
toggle(right, 'zoom', 160, 505)
move(165, 481)
assert actions[-1] == ('zoom', (-1, .25, -.5))
toggle(middle, 'orbit', 75, 300)
toggle(right, 'zoom', 0, 75)
move(215, 99)
assert actions[-1] == ('zoom', (1, -.5, .75))
toggle(left, 'pan')
toggle(right, None)
assert [a for a in actions if a[0] == 'select'] == [('select', (30, 40))]
"""


def test_panel_close_and_copy_marks_stay_with_their_rows():
    _run("transactional", _MARKS, platform="offscreen")


_MARKS = """
from dataclasses import dataclass
from types import SimpleNamespace
from unittest.mock import patch
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QWidget
from pyrolyze.desktop import PanelItem
from pyrolyze_qt6.extensions.desktop import Surface

@dataclass(frozen=True)
class Row(PanelItem):
    close_action: object = None
    copy_text: str = ''

app = QApplication([])
host = QWidget()
host.setAttribute(Qt.WA_DontShowOnScreen)
host.show()
calls = []
def rows(closable=True, name='first'):
    return [Row('model', 'button', 'A long model name / default', lambda: calls.append(('show', name)),
                close_action=(lambda: calls.append(('close', name))) if closable else None),
            Row('path', 'hint', '/some/folder/model.py', copy_text='/some/folder/model.py'),
            PanelItem('plain', 'hint', 'No copy')]
items = rows()
theme = SimpleNamespace(scheme='light', text='#2b2e33', window='#f5f6f8', panel='#f5f6f8',
                        muted='#566174', border='#566174', accent='#6f9bff', on_accent='#111827')
shell = SimpleNamespace(appearance=SimpleNamespace(zoom=1, font_scale=10, palette=theme),
                        views={}, revision=0, image_version=0)
panel = Surface(host, SimpleNamespace(kind='page', shell=shell, accessible=lambda i: i.label,
                                      items=lambda: items, invoke=lambda i, *a: i.action(*a)))
shell.views[id(host)] = panel
def refresh():
    shell.revision += 1
    panel.refresh()
    app.processEvents()

for width in (110, 200, 420):
    host.resize(width, 300)
    refresh()
    button, path = panel.controls['model'], panel.controls['path']
    for owner, mark in ((button, button._close), (path, path._copy)):
        assert mark.isVisible() and mark.parentWidget() is owner
        assert owner.rect().contains(mark.geometry())
    assert button.fontMetrics().horizontalAdvance(button.text()) <= button.width() - button._close.width()
    button.grab(), path.grab()

# Clicking the mark must not also press the button beneath it.
QTest.mouseClick(button._close, Qt.LeftButton)
assert calls == [('close', 'first')]
QTest.mouseClick(button, Qt.LeftButton, pos=button.rect().center())
assert calls[1:] == [('show', 'first')]

# The mark follows the latest row, by mouse or keyboard.
items = rows(name='second')
refresh()
QTest.keyClick(button._close, Qt.Key_Space)
assert calls[2:] == [('close', 'second')]
items = rows(closable=False)
refresh()
assert button._close.isHidden() and button.close_width() == 0
button.grab()

assert path.textInteractionFlags() & Qt.TextSelectableByMouse
assert panel.controls['plain']._copy is None
assert not panel.controls['plain'].textInteractionFlags() & Qt.TextSelectableByMouse
with patch.object(QApplication, 'clipboard') as clipboard:
    QTest.mouseClick(path._copy, Qt.LeftButton)
clipboard().setText.assert_called_once_with('/some/folder/model.py')
assert path._copy.done.isActive()
path.grab()
"""
