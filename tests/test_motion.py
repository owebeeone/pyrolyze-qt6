"""Exercise generated components against actual native layouts in both modes."""
import inspect
import os
from pathlib import Path
import subprocess
import sys

import pytest

from pyrolyze_qt6 import PySide6UiLibrary as Qt


@pytest.mark.parametrize("reduce", [True, False])
def test_old_qt_macos_uses_reduce_motion_instead_of_combo_effects(monkeypatch, reduce):
    from types import SimpleNamespace
    from pyrolyze_qt6 import motion

    hints = SimpleNamespace(accessibility=lambda: object())
    app = SimpleNamespace(styleHints=lambda: hints, isEffectEnabled=lambda _: reduce)
    monkeypatch.setattr(motion, "QApplication", app)
    monkeypatch.setattr(motion, "sys", SimpleNamespace(platform="darwin"))
    settings = SimpleNamespace(value=lambda key, default, type: reduce if key == "reduceMotion" else default)
    monkeypatch.setattr(motion, "_mac_accessibility", lambda: settings)
    assert motion.reduced_motion() is reduce


def test_generated_motion():
    for kind, spec in Qt.WIDGET_SPECS.items():
        supported = "palette" in spec.props or kind in {
            "QBoxLayout", "QHBoxLayout", "QVBoxLayout", "QGridLayout", "QFormLayout"
        }
        params = inspect.signature(getattr(Qt, "C" + kind)).parameters
        assert ("motion" in params) == supported, kind
        if supported:
            assert params["motion"].kind is inspect.Parameter.KEYWORD_ONLY
            assert "Motion" in params["motion"].annotation
            assert "motion" in spec.props


@pytest.mark.parametrize("mode", ["transactional", "direct"])
def test_native_motion(mode):
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", PYROLYZE_RUNTIME_MODE=mode)
    script = "import pyrolyze; import motion_scenario as m; m.exercise()"
    subprocess.run([sys.executable, "-c", script], cwd=Path(__file__).parent,
                   env=env, check=True, timeout=75)
