"""Exercise generated components against actual native layouts in both modes."""
import inspect
import os
from pathlib import Path
import subprocess
import sys

import pytest

from pyrolyze_qt6 import PySide6UiLibrary as Qt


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
