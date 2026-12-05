# pyrolyze-qt6

The Qt 6 backend for [PyRolyze](https://github.com/owebeeone/pyrolyze), a
compile-time reactive UI framework for Python. It renders PyRolyze components
as native PySide6 widgets.

```sh
pip install pyrolyze pyrolyze-qt6
```

Requires Python 3.12 or later and PySide6 6.7 or later (below 7).

## Two ways to author UI

- **The unified library** gives portable controls (buttons, text fields,
  sliders, ...) that every PyRolyze backend implements. Get it from core,
  which finds this backend through its `pyrolyze.backends` entry point:

  ```python
  from pyrolyze.unified import get_unified_native_library

  ui = get_unified_native_library(backend="qt")
  ```

- **The native library** exposes every generated PySide6 widget, layout and
  mount point, for example `Qt.CQMainWindow`, `Qt.CQVBoxLayout` and
  `Qt.CQLabel`:

  ```python
  from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt
  ```

The two mix freely in one component tree.

## A minimal application

PyRolyze compiles modules that start with a `#@pyrolyze` line. Put the UI in
its own module, `hello_ui.py`:

```python
#@pyrolyze
from pyrolyze.api import UIElement, call_native, pyrolyze, use_state
from pyrolyze.unified import get_unified_native_library
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt

ui = get_unified_native_library(backend="qt")


@pyrolyze
def counter_button(count: int, set_count) -> None:
    button = ui.push_button(
        text=f"Clicked {count} times",
        objectName="counter",
        on_clicked=lambda: set_count(lambda current: current + 1),
    )
    call_native(UIElement)(kind=button.kind, props=dict(button.props))


@pyrolyze
def hello() -> None:
    count, set_count = use_state(0)
    with Qt.CQMainWindow(windowTitle="Hello PyRolyze", minimumWidth=320):
        with Qt.CQWidget():
            with Qt.CQVBoxLayout():
                Qt.CQLabel("Hello from PyRolyze")
                counter_button(count, set_count)
```

and host it from `app.py` with the native PySide6 host:

```python
import pyrolyze  # installs the import hook for #@pyrolyze modules
from PySide6.QtCore import QTimer
from pyrolyze.runtime import RenderContext, dirtyof
from pyrolyze_qt6.native_host import create_host, reconcile_window_content

from hello_ui import hello

host = create_host()
ctx = RenderContext()


def reconcile() -> None:
    reconcile_window_content(host, ctx.committed_ui())


ctx.set_flush_poster(lambda flush: QTimer.singleShot(0, lambda: (flush(), reconcile())))
ctx.mount(lambda: hello._pyrolyze_meta._func(ctx, dirtyof()))
reconcile()
if __name__ == "__main__":
    try:
        raise SystemExit(host.exec())
    finally:
        ctx.close_app_contexts()
```

Run it with `python app.py`. Each click updates the state, and PyRolyze
reconciles the changed label into the existing button.

## The import hook and pytest

Importing `pyrolyze` installs an import hook that compiles any module whose
first or second line is `#@pyrolyze`, so `#@pyrolyze` modules import like
ordinary Python. PyRolyze also registers a pytest plugin that installs the
hook before collection, so tests can import those modules directly; disable it
with `pytest -p no:pyrolyze`.

## Learn more

- [PyRolyze documentation](https://github.com/owebeeone/pyrolyze/tree/main/docs/user)
- [Examples for this backend](https://github.com/owebeeone/pyrolyze-qt6/tree/main/examples),
  including a reactive grid and a unified-library version of it
- [Issue tracker](https://github.com/owebeeone/pyrolyze-qt6/issues)

## Development

From a checkout, install the package with its test extra and run the suite
(set `QT_QPA_PLATFORM=offscreen` on a machine without a display):

```sh
pip install -e ".[test]"
python -m pytest -q
```

## License

LGPL-2.1-or-later. See
[LICENSE](https://github.com/owebeeone/pyrolyze-qt6/blob/main/LICENSE).
