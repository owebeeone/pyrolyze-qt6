# pyrolyze-qt6

The Qt 6 backend for [PyRolyze](https://github.com/owebeeone/pyrolyze), a
compile-time reactive UI framework for Python. It renders PyRolyze components
as native PySide6 widgets.

Documentation: <https://owebeeone.github.io/pyrolyze/>, including the
[Qt and Tk backends guide](https://owebeeone.github.io/pyrolyze/guide/backends/).

```sh
pip install pyrolyze pyrolyze-qt6
```

Requires PyRolyze 0.1.2 or later (below 0.2), Python 3.12 or later, and PySide6 6.8 or later (below 7).

## Two ways to author UI

- **The unified library** gives portable controls such as buttons, text fields,
  and sliders. PyRolyze finds the Qt implementation through the
  `pyrolyze.backends` entry point:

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
from pyrolyze_qt6.native_host import mount_root

from hello_ui import hello

root = mount_root(hello)
if __name__ == "__main__":
    try:
        raise SystemExit(root.host.exec())
    finally:
        root.close()
```

Run it with `python app.py`. Each click updates the counter and changes the
text of the existing button.

`mount_root(component, *args)` creates the native host and the render
context, mounts `component(*args)`, and runs every flush, followed by a
reconcile of the native widgets, on the GUI thread. A store that notifies from
a worker thread therefore re-renders on the GUI thread. `root.widget` is the
root widget; `root.close()` stops this root's flushes and closes it.

Code outside a root can reach the GUI thread through the application's shared
poster, for example a store watcher that feeds a native item model:

```python
from pyrolyze_qt6.native_host import QtUiPoster, on_ui_thread


def show_status(text: str) -> None:
    if on_ui_thread():
        status_label.setText(text)
    else:
        QtUiPoster.instance().post(lambda: status_label.setText(text))
```

`QtUiPoster.instance()` needs an existing `QApplication`. `post` is safe from
any thread and runs callbacks on the GUI thread in posting order. A callback
that raises is logged and dropped, so later callbacks and the event loop keep
running. Closing a root does not stop other callers' posts.

## The import hook and pytest

Importing `pyrolyze` installs an import hook that compiles any module whose
first or second line is `#@pyrolyze`, so `#@pyrolyze` modules import like
ordinary Python. PyRolyze also registers a pytest plugin that installs the
hook before collection, so tests can import those modules directly; disable it
with `pytest -p no:pyrolyze`.

## Financial charts example

From this repository, run the example with simulated daily prices and volumes:

```sh
uv run --no-project --with pyrolyze-qt6 --with pyqtgraph python examples/run_financial_charts.py
```

Use **Add series** to compare tickers. Enter a symbol and press **Load** or
**Enter**, then choose the color, raw values or an exponential moving average.
The chart can display closing prices or volume. The controls are PyRolyze
components and the chart is a PyQtGraph widget retained across updates.

To request one year of daily bars from Yahoo Finance, add `yfinance` and run
with `--live`:

```sh
uv run --no-project --with pyrolyze-qt6 --with pyqtgraph --with yfinance python examples/run_financial_charts.py --live
```

Inspired by the [Edifice financial charts example](https://github.com/pyedifice/pyedifice/blob/master/examples/financial_charts.py).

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
