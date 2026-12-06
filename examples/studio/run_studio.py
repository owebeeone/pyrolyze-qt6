from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_qt6.native_host import QtRoot, mount_root

_STUDIO_DIR = Path(__file__).resolve().parent
SOURCE_PATH = _STUDIO_DIR / "studio_shell.py"


def _load_component() -> Any:
    source = SOURCE_PATH.read_text(encoding="utf-8")
    namespace = load_transformed_namespace(
        source,
        module_name="examples.studio.studio_shell",
        filename=str(SOURCE_PATH),
    )
    return namespace["studio_phase1_shell"]


def build_app_root() -> QtRoot:
    return mount_root(_load_component())


def main() -> int:
    # Local imports: keep ``examples/studio`` self-contained.
    import studio_native  # noqa: PLC0415 — same directory as this script
    import studio_theme  # noqa: PLC0415

    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("PyRolyze Studio")
    app.setOrganizationName("PyRolyze")

    base = QFont()
    app.setFont(QFont(base.family(), 10))

    root = build_app_root()
    host = root.host

    root_widget = root.widget
    if root_widget is not None:
        root_widget.setStyleSheet(studio_theme.VS_CODE_STUDIO_STYLESHEET)

    studio_native.apply_frameless_root_hints(host)
    studio_native.wire_title_bar_controls(host)
    studio_native.attach_explorer_model(host)
    studio_native.show_status_message(host)

    try:
        return host.exec()
    finally:
        root.close()


if __name__ == "__main__":
    # Ensure sibling modules resolve when run as ``python run_studio.py``.
    sd = str(_STUDIO_DIR)
    if sd not in sys.path:
        sys.path.insert(0, sd)
    raise SystemExit(main())
