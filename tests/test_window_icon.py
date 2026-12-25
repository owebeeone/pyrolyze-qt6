"""The portable window icon mount on native Qt windows."""

import os
import subprocess
import sys

import pytest

pytest.importorskip("PySide6")
pytest.importorskip("PIL")


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_window_icon_follows_its_mounted_node(mode: str) -> None:
    result = subprocess.run(
        [sys.executable, "-c", _ICON],
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen", "PYROLYZE_RUNTIME_MODE": mode},
        capture_output=True, text=True, timeout=25,
    )
    assert result.returncode == 0, result.stdout + result.stderr


_ICON = '''
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import dedent
from PIL import Image
from pyrolyze.compiler import load_transformed_namespace
from PySide6.QtWidgets import QApplication, QDialog
from pyrolyze_qt6.native_host import mount_root
source = """
from pyrolyze.api import advertise_mount, mount, mount_key, pyrolyze, use_state
from pyrolyze.windows import Window, WindowIcon, WindowRoot, child_windows, window_icon

SLOT = mount_key("app icon")

@pyrolyze
def shell():
    with Window("Document"):
        advertise_mount(SLOT, target=window_icon, expose=True)
        with mount(child_windows):
            Window("Inspector")

@pyrolyze
def app(probe, first):
    images, set_images = use_state(first)
    probe["images"] = set_images
    with WindowRoot():
        with shell():
            if images:
                with mount(SLOT):
                    WindowIcon(images)
"""
app = load_transformed_namespace(dedent(source), module_name="native_window_icon")["app"]
with TemporaryDirectory() as folder:
    def draw(color):
        paths = tuple(Path(folder, f"{color}-{size}.png") for size in (16, 32))
        for path, size in zip(paths, (16, 32)):
            Image.new("RGBA", (size, size), color).save(path)
        return paths
    red, blue = draw("red"), draw("blue")
    probe = {}
    root = mount_root(app, probe, red)
    try:
        root.host.show()
        def flush():
            for _ in range(6):
                root.host.app.processEvents()
        def shown():
            windows = {w.windowTitle(): w for w in QApplication.topLevelWidgets() if w.isVisible()}
            return {title: None if w.windowIcon().isNull()
                    else w.windowIcon().pixmap(16, 16).toImage().pixelColor(8, 8).name() for title, w in windows.items()}
        flush()
        document, = root.windows
        assert shown() == {"Document": "#ff0000", "Inspector": "#ff0000"}, shown()
        assert len(document.windowIcon().availableSizes()) == 2
        # Dialogs opened over the window use its icon too.
        assert not QDialog(document).windowIcon().isNull()
        probe["images"](blue)
        flush()
        assert root.windows == (document,)
        assert shown() == {"Document": "#0000ff", "Inspector": "#0000ff"}, shown()
        probe["images"](())
        flush()
        assert shown() == {"Document": None, "Inspector": None}, shown()
    finally:
        root.close()
'''
