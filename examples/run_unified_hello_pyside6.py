"""Run ``unified_hello_pyside6`` with the stock PySide6 native host."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_qt6.native_host import QtRoot, mount_root

SOURCE_PATH = Path(__file__).with_name("unified_hello_pyside6.py")


def _load_component() -> Any:
    source = SOURCE_PATH.read_text(encoding="utf-8")
    namespace = load_transformed_namespace(
        source,
        module_name="examples.unified_hello_pyside6",
        filename=str(SOURCE_PATH),
    )
    return namespace["unified_hello_pyside6"]


def build_app_root() -> QtRoot:
    return mount_root(_load_component())


def main() -> int:
    root = build_app_root()
    try:
        return root.host.exec()
    finally:
        root.close()


if __name__ == "__main__":
    raise SystemExit(main())
