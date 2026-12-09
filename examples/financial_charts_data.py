"""Data sources and background loading for the financial charts example."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import isfinite
from random import Random

from pyrolyze_qt6.native_host import QtUiPoster


@dataclass(frozen=True)
class History:
    dates: tuple[float, ...]
    close: tuple[float, ...]
    volume: tuple[float, ...]


type HistoryResult = History | str
type HistorySource = Callable[[str], History]


def sample_history(symbol: str) -> History:
    """Generate repeatable example values for any symbol."""
    random = Random(symbol)
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    dates: list[float] = []
    close: list[float] = []
    volume: list[float] = []
    price = random.uniform(70, 130)
    for offset in range(365):
        day = start + timedelta(days=offset)
        if day.weekday() >= 5:
            continue
        price *= 1 + random.gauss(0.0006, 0.014)
        dates.append(day.timestamp())
        close.append(price)
        volume.append(random.uniform(1_000_000, 15_000_000))
    return History(tuple(dates), tuple(close), tuple(volume))


def yahoo_history(symbol: str) -> History:
    import yfinance

    frame = yfinance.Ticker(symbol).history(
        period="1y", auto_adjust=False, actions=False, timeout=8, raise_errors=True,
    )
    if frame.empty:
        return History((), (), ())
    dates: list[float] = []
    close: list[float] = []
    volume: list[float] = []
    for stamp, raw_close, raw_volume in zip(
        frame.index, frame["Close"], frame["Volume"], strict=True,
    ):
        closing_price = float(raw_close)
        traded_volume = float(raw_volume)
        if isfinite(closing_price) and isfinite(traded_volume):
            dates.append(stamp.timestamp())
            close.append(closing_price)
            volume.append(traded_volume)
    return History(tuple(dates), tuple(close), tuple(volume))


def exponential_average(values: tuple[float, ...], half_life: int) -> tuple[float, ...]:
    """Return a normalized exponential average with the given half-life in bars."""
    decay = 0.5 ** (1 / half_life)
    total = weight = 0.0
    averaged: list[float] = []
    for value in values:
        total = value + decay * total
        weight = 1 + decay * weight
        averaged.append(total / weight)
    return tuple(averaged)


class HistoryLoader:
    """Fetch each requested symbol once and return results on the GUI thread."""

    def __init__(self, source: HistorySource) -> None:
        self._source = source
        self._executor = ThreadPoolExecutor(max_workers=3)
        self._requested: set[str] = set()
        self._closed = False

    def request(
        self, symbols: tuple[str, ...], receive: Callable[[str, HistoryResult], None],
    ) -> None:
        poster = QtUiPoster.instance()
        for symbol in symbols:
            if symbol in self._requested:
                continue
            self._requested.add(symbol)
            future = self._executor.submit(self._fetch, symbol)
            future.add_done_callback(
                lambda completed, symbol=symbol: self._post(poster, symbol, completed, receive),
            )

    def close(self) -> None:
        self._closed = True
        self._executor.shutdown(wait=False, cancel_futures=True)

    def _fetch(self, symbol: str) -> HistoryResult:
        try:
            history = self._source(symbol)
        except Exception as error:
            return f"Could not load {symbol}: {error}"
        return history if history.dates else f"No data for {symbol}"

    def _post(
        self,
        poster: QtUiPoster,
        symbol: str,
        future: Future[HistoryResult],
        receive: Callable[[str, HistoryResult], None],
    ) -> None:
        if self._closed or future.cancelled():
            return
        result = future.result()

        def deliver() -> None:
            if not self._closed:
                receive(symbol, result)

        poster.post(deliver)
