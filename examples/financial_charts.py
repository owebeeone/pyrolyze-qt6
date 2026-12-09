#@pyrolyze
"""A reactive Qt chart inspired by Edifice's financial_charts.py example."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from itertools import count

from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QLineEdit, QVBoxLayout, QWidget

import pyqtgraph as pg

from financial_charts_data import History, HistoryLoader, HistoryResult, exponential_average
from pyrolyze.api import keyed, pyrolyze, use_effect, use_memo, use_state
from pyrolyze_qt6.generated_library import PySide6UiLibrary as Qt
from pyrolyze_qt6.native_host import QtUiPoster


METRICS = ("Close", "Volume")
TRANSFORMS = ("Raw", "EMA")
COLORS = {
    "Blue": "#347cd2",
    "Orange": "#c66a3d",
    "Green": "#00917d",
    "Purple": "#9963ce",
    "Gold": "#ad7c0d",
}
COLOR_NAMES = tuple(COLORS)


@dataclass(frozen=True)
class Series:
    key: int
    symbol: str = ""
    color: int = 0
    transform: int = 0
    half_life: int = 30


@dataclass(frozen=True)
class Curve:
    key: int
    label: str
    color: str
    dates: tuple[float, ...]
    values: tuple[float, ...]


def chart_curves(
    selections: tuple[Series, ...], histories: dict[str, HistoryResult], metric: int,
) -> tuple[Curve, ...]:
    curves: list[Curve] = []
    for series in selections:
        history = histories.get(series.symbol)
        if not isinstance(history, History):
            continue
        values = history.close if metric == 0 else history.volume
        label = series.symbol
        if series.transform == 1:
            values = exponential_average(values, series.half_life)
            label = f"{label} EMA ({series.half_life})"
        curves.append(Curve(series.key, label, COLORS[COLOR_NAMES[series.color]], history.dates, values))
    return tuple(curves)


class ChartPanel:
    """Retain one native plot and update its curves after reconciliation."""

    def __init__(self) -> None:
        self._widget: pg.PlotWidget | None = None
        self._curves: dict[int, tuple[Curve, pg.PlotDataItem]] = {}

    def attach(self, host: QWidget) -> None:
        palette = host.palette()
        foreground = palette.color(QPalette.ColorRole.Text)
        plot = pg.PlotWidget(
            parent=host,
            axisItems={"bottom": pg.DateAxisItem(utcOffset=0)},
            background=palette.color(QPalette.ColorRole.Base),
        )
        plot.setObjectName("financial:plot")
        plot.showGrid(x=True, y=True, alpha=0.22)
        plot.addLegend(labelTextColor=foreground)
        for side in ("left", "bottom"):
            axis = plot.getAxis(side)
            axis.setTextPen(foreground)
            axis.setPen(foreground)

        layout = QVBoxLayout(host)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(plot)
        self._widget = plot

    def detach(self, _host: QWidget) -> None:
        self._curves.clear()
        self._widget = None

    def post_update(self, metric: str, curves: tuple[Curve, ...]) -> None:
        QtUiPoster.instance().post(lambda: self._update(metric, curves))

    def _update(self, metric: str, curves: tuple[Curve, ...]) -> None:
        if self._widget is None:
            return

        self._widget.setLabel("left", metric)
        keys = {curve.key for curve in curves}
        for key in self._curves.keys() - keys:
            _, item = self._curves.pop(key)
            self._widget.removeItem(item)
        for curve in curves:
            previous = self._curves.get(curve.key)
            if previous is not None and previous[0] == curve:
                continue
            x, y = list(curve.dates), list(curve.values)
            pen = pg.mkPen(curve.color, width=2)
            if previous is not None and previous[0].label == curve.label:
                item = previous[1]
                item.setData(x, y, pen=pen)
            else:
                if previous is not None:
                    self._widget.removeItem(previous[1])
                item = self._widget.plot(x, y, pen=pen, name=curve.label)
            self._curves[curve.key] = (curve, item)


def history_status(symbol: str, result: HistoryResult | None) -> str:
    if not symbol:
        return "Enter a ticker to load a series."
    if result is None:
        return f"Loading {symbol}…"
    if isinstance(result, str):
        return result
    return f"{symbol} · {len(result.dates)} daily bars"


class TickerField:
    """Keep the editable draft in Qt so Enter reads the latest keystroke."""

    def __init__(self) -> None:
        self._widget: QLineEdit | None = None

    def attach(self, widget: QLineEdit) -> None:
        self._widget = widget

    def detach(self, _widget: QLineEdit) -> None:
        self._widget = None

    def commit(self) -> str | None:
        if self._widget is None:
            return None
        symbol = self._widget.text().strip().upper()
        self._widget.setText(symbol)
        return symbol


@pyrolyze
def series_controls(
    series: Series, status: str, change: Callable[..., None], remove: Callable[[int], None],
) -> None:
    field = use_memo(TickerField, deps=())

    def submit() -> None:
        symbol = field.commit()
        if symbol is not None:
            change(series.key, symbol=symbol)

    with Qt.CQWidget():
        with Qt.CQVBoxLayout():
            with Qt.CQHBoxLayout():
                Qt.CQLineEdit(
                    text=series.symbol,
                    placeholderText="Ticker, e.g. AAPL",
                    accessibleName="Ticker",
                    maxLength=24,
                    objectName=f"series:{series.key}:ticker",
                    on_returnPressed=submit,
                    on_mount=field.attach, on_unmount=field.detach,
                )
                Qt.CQPushButton("Load", objectName=f"series:{series.key}:load", on_clicked=submit)
                Qt.CQComboBox(
                    items=COLOR_NAMES, currentIndex=series.color, accessibleName="Series color",
                    objectName=f"series:{series.key}:color",
                    on_activated=lambda index: change(series.key, color=index),
                )
                Qt.CQComboBox(
                    items=TRANSFORMS, currentIndex=series.transform, accessibleName="Transform",
                    objectName=f"series:{series.key}:transform",
                    on_activated=lambda index: change(series.key, transform=index),
                )
                if series.transform == 1:
                    Qt.CQSpinBox(
                        minimum=1, maximum=90, value=series.half_life, suffix=" bars",
                        accessibleName="EMA half-life", toolTip="Exponential moving average half-life",
                        keyboardTracking=False, objectName=f"series:{series.key}:half-life",
                        on_valueChanged=lambda value: change(series.key, half_life=value),
                    )
                Qt.CQPushButton(
                    "Remove", objectName=f"series:{series.key}:remove",
                    on_clicked=lambda: remove(series.key),
                )
            Qt.CQLabel(status, wordWrap=True, objectName=f"series:{series.key}:status")


@pyrolyze
def financial_charts(loader: HistoryLoader, source_label: str) -> None:
    selections, set_selections = use_state((Series(1, "AAPL"),))
    histories, set_histories = use_state({})
    metric, set_metric = use_state(0)
    next_key = use_memo(lambda: count(2), deps=())
    chart = use_memo(ChartPanel, deps=())

    def change(key: int, **updates: object) -> None:
        set_selections(lambda current: tuple(
            replace(series, **updates) if series.key == key else series for series in current
        ))

    def add() -> None:
        key = next(next_key)
        set_selections(lambda current: (*current, Series(key, color=(key - 1) % len(COLOR_NAMES))))

    def remove(key: int) -> None:
        set_selections(lambda current: tuple(series for series in current if series.key != key))

    def receive(symbol: str, history: HistoryResult) -> None:
        set_histories(lambda current: {**current, symbol: history})

    symbols = tuple(dict.fromkeys(series.symbol for series in selections if series.symbol))
    use_effect(lambda: loader.request(symbols, receive), deps=(loader, symbols))
    curves = use_memo(
        lambda: chart_curves(selections, histories, metric),
        deps=(selections, histories, metric),
    )
    use_effect(lambda: chart.post_update(METRICS[metric], curves), deps=(metric, curves))

    with Qt.CQMainWindow(windowTitle="Financial Charts", minimumWidth=820, minimumHeight=580):
        with Qt.CQWidget():
            with Qt.CQVBoxLayout():
                with Qt.CQHBoxLayout():
                    Qt.CQLabel(source_label)
                    Qt.CQComboBox(
                        items=METRICS, currentIndex=metric, accessibleName="Chart metric",
                        objectName="financial:metric", on_activated=set_metric,
                    )
                    Qt.CQPushButton("Add series", objectName="financial:add", on_clicked=add)
                with Qt.CQScrollArea(widgetResizable=True, maximumHeight=170):
                    with Qt.CQWidget():
                        with Qt.CQVBoxLayout():
                            for series in keyed(selections, key=lambda config: config.key):
                                series_controls(
                                    series,
                                    history_status(series.symbol, histories.get(series.symbol)),
                                    change,
                                    remove,
                                )
                Qt.CQWidget(
                    minimumHeight=350, objectName="financial:chart",
                    on_mount=chart.attach, on_unmount=chart.detach,
                )
