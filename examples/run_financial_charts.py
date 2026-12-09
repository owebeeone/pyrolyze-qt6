"""Launch the PyRolyze Qt financial charts example."""

from argparse import ArgumentParser
from importlib.util import find_spec

from pyrolyze_qt6.native_host import mount_root

from financial_charts import financial_charts
from financial_charts_data import HistoryLoader, sample_history, yahoo_history


def main() -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="load one year of daily bars from Yahoo Finance")
    args = parser.parse_args()
    if args.live and find_spec("yfinance") is None:
        parser.error("--live requires yfinance")

    source = yahoo_history if args.live else sample_history
    label = "Yahoo Finance · one year of daily bars" if args.live else "Simulated data · enter any ticker"
    loader = HistoryLoader(source)
    try:
        root = mount_root(financial_charts, loader, label)
        try:
            return root.host.exec()
        finally:
            root.close()
    finally:
        loader.close()


if __name__ == "__main__":
    raise SystemExit(main())
