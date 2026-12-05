"""CRUFT-17: this repository's build backend admits only verified generated catalogs.

``pyrolyze_build_backend.py`` refuses to build while a generated directory is
pending promotion, modified, missing its inventory, or shadowed by a leftover
publication copy, and checks every built distribution against the admitted
inventories. The fixtures are tiny hand-written generations, so the tests need
neither the generator nor a real build.
"""

from __future__ import annotations

from collections.abc import Iterator
import importlib.util
import json
from pathlib import Path
import sys
import tarfile
from types import ModuleType
import zipfile

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_PATH = REPO_ROOT / "pyrolyze_build_backend.py"
GENERATION = "ab" * 32


@pytest.fixture(scope="module")
def backend() -> Iterator[ModuleType]:
    if not BACKEND_PATH.is_file():
        pytest.skip("the build backend is only in the source checkout")
    added = str(REPO_ROOT) not in sys.path
    if added:
        sys.path.insert(0, str(REPO_ROOT))
    try:
        spec = importlib.util.spec_from_file_location(f"_{__name__.replace('.', '_')}_backend", BACKEND_PATH)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module
    finally:
        if added:
            sys.path.remove(str(REPO_ROOT))


def _sources(*, facade: str = "class LazyLibraryCatalog:\n    pass\n") -> dict[str, str]:
    return {
        "__init__.py": "",
        "index.py": f'GENERATION = "{GENERATION}"\nENTRIES = dict({{"CButton": entry("controls")}})\n',
        "controls.py": f'GENERATION = "{GENERATION}"\n',
        "facade.py": facade,
        "facade.pyi": "",
    }


def _generate(directory: Path, backend: ModuleType) -> str:
    from pyrolyze_tools.generated_library_publication import (
        generation_inventory_source,
        validate_generation,
    )

    directory.mkdir(parents=True)
    sources = _sources()
    for name, text in sources.items():
        (directory / name).write_bytes(text.encode("utf-8"))
    (directory / "inventory.json").write_bytes(generation_inventory_source(sources).encode("utf-8"))
    return validate_generation(directory)


def _fixture_package(root: Path, backend: ModuleType) -> tuple[Path, str]:
    package = root / "src" / "fixture"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("")
    return package, _generate(package / "_generated", backend)


def test_the_shipped_catalog_is_admitted(backend: ModuleType) -> None:
    admitted = backend.validate_generated_sources(REPO_ROOT)
    assert admitted
    assert all(directory.endswith("/_generated") for directory in admitted)


def test_an_admitted_fixture_validates(tmp_path: Path, backend: ModuleType) -> None:
    _, identity = _fixture_package(tmp_path, backend)
    assert backend.validate_generated_sources(tmp_path) == {"fixture/_generated": identity}


@pytest.mark.parametrize("damage", ("pending", "modified", "no_inventory", "missing_tree"))
def test_build_rejects_unadmitted_sources(tmp_path: Path, backend: ModuleType, damage: str) -> None:
    package, _ = _fixture_package(tmp_path, backend)
    generated = package / "_generated"
    if damage == "pending":
        (package / "._generated.promotion.json").write_text("{}")
    elif damage == "modified":
        (generated / "facade.py").write_text("changed = True\n")
    elif damage == "no_inventory":
        (generated / "inventory.json").unlink()
    else:
        (tmp_path / "pyproject.toml").write_text(
            '[tool.pyrolyze]\ngenerated-package-directories = ["src/fixture/missing"]\n'
        )
    with pytest.raises((RuntimeError, ValueError, FileNotFoundError)):
        backend.validate_generated_sources(tmp_path)


def test_configured_directories_must_be_repository_relative(tmp_path: Path, backend: ModuleType) -> None:
    _fixture_package(tmp_path, backend)
    (tmp_path / "pyproject.toml").write_text(
        '[tool.pyrolyze]\ngenerated-package-directories = ["../elsewhere"]\n'
    )
    with pytest.raises(ValueError, match="repository-relative"):
        backend.validate_generated_sources(tmp_path)


def test_dot_directories_are_not_generated_packages(tmp_path: Path, backend: ModuleType) -> None:
    package, identity = _fixture_package(tmp_path, backend)
    _generate(package / ".cache" / "copy", backend)
    assert backend.validate_generated_sources(tmp_path) == {"fixture/_generated": identity}


@pytest.mark.parametrize("suffix", ("backup", "rejected"))
def test_a_leftover_publication_copy_is_named(tmp_path: Path, backend: ModuleType, suffix: str) -> None:
    package, _ = _fixture_package(tmp_path, backend)
    _generate(package / f"._generated.{suffix}", backend)
    with pytest.raises(RuntimeError, match=f"leftover: src.fixture.\\._generated\\.{suffix}"):
        backend.validate_generated_sources(tmp_path)


def _wheel(path: Path, generated: Path, *, extra: dict[str, bytes] | None = None,
           replace: dict[str, bytes] | None = None) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        for file in sorted(generated.iterdir()):
            payload = (replace or {}).get(file.name, file.read_bytes())
            archive.writestr(f"fixture/_generated/{file.name}", payload)
        for name, payload in (extra or {}).items():
            archive.writestr(name, payload)
    return path


def test_a_matching_wheel_and_sdist_pass(tmp_path: Path, backend: ModuleType) -> None:
    package, identity = _fixture_package(tmp_path, backend)
    generated = package / "_generated"
    expected = {"fixture/_generated": identity}
    backend.validate_distribution(_wheel(tmp_path / "fixture.whl", generated), expected)

    sdist = tmp_path / "fixture.tar.gz"
    with tarfile.open(sdist, "w:gz") as archive:
        archive.add(tmp_path / "src", arcname="fixture-0.0.0/src")
    backend.validate_distribution(sdist, expected)


@pytest.mark.parametrize(
    ("damage", "message"),
    (
        ("obsolete", "missing or obsolete files"),
        ("modified", "artifact inventory mismatch: facade.py"),
        ("mixed", "mixed inventory"),
        ("unexpected", "unexpected generated directory"),
        ("missing", "missing inventory"),
    ),
)
def test_a_mismatched_wheel_is_rejected(tmp_path: Path, backend: ModuleType, damage: str, message: str) -> None:
    package, identity = _fixture_package(tmp_path, backend)
    generated = package / "_generated"
    expected = {"fixture/_generated": identity}
    if damage == "obsolete":
        wheel = _wheel(tmp_path / "f.whl", generated, extra={"fixture/_generated/stale.py": b"old = 1\n"})
    elif damage == "modified":
        wheel = _wheel(tmp_path / "f.whl", generated, replace={"facade.py": b"changed = True\n"})
    elif damage == "mixed":
        inventory = json.loads((generated / "inventory.json").read_bytes())
        inventory["generated_with"] = {"python": "other"}
        wheel = _wheel(tmp_path / "f.whl", generated,
                       replace={"inventory.json": json.dumps(inventory).encode()})
    elif damage == "unexpected":
        wheel = _wheel(tmp_path / "f.whl", generated, extra={"fixture/old/inventory.json": b"{}"})
    else:
        wheel = tmp_path / "f.whl"
        with zipfile.ZipFile(wheel, "w") as archive:
            archive.writestr("fixture/__init__.py", b"")
    with pytest.raises(ValueError, match=message):
        backend.validate_distribution(wheel, expected)
