"""Shared entry points used by every experiment: load bars through data/, build strategy inputs."""

import os
import pickle
from pathlib import Path

import pandas as pd

from data.data_loader import load_intraday, load_ohlcv
from src import config
from src.panel import Panel, build_panel
from src.strategy import Inputs, prepare_inputs

PANEL_CACHE = Path(os.environ.get("QCA_CACHE_DIR", "/tmp/qca_cache"))  # outside the repository


def load_inputs(ticker: str = config.TICKER, start: str = config.SAMPLE_START,
                end: str = config.SAMPLE_END_MAIN, window_end: str = config.SAMPLE_END_EXTENDED,
                adjust_dividends: bool = config.ADJUST_DIVIDENDS) -> tuple[Inputs, Panel]:
    """Strategy inputs for ``ticker`` over [start, end].

    Bars are loaded over [start, window_end] so that the dividend adjustment of every study
    shares one window end, then cut at ``end``. Returns (Inputs, Panel).
    """
    key = PANEL_CACHE / f"panel_{ticker}_{start}_{end}_{window_end}_{int(adjust_dividends)}.pkl"
    if key.exists():
        panel = pickle.loads(key.read_bytes())
    else:
        bars = load_intraday(ticker, start, window_end, adjust_dividends=adjust_dividends)
        bars = bars[bars["date"] <= pd.Timestamp(end)]
        panel = build_panel(bars)
        PANEL_CACHE.mkdir(parents=True, exist_ok=True)
        key.write_bytes(pickle.dumps(panel))
    print(f"[data] {ticker}: {panel.n_days} sessions {panel.dates[0].date()} .. {panel.dates[-1].date()}")
    return prepare_inputs(panel), panel


def load_daily(ticker: str, start: str, end: str, source: str = "massive") -> pd.DataFrame:
    """Daily bars (date-indexed) of ``ticker``; ``source='yahoo'`` is used for the VIX index."""
    bars, _ = load_ohlcv([ticker], start, end, "1d", source=source)
    return bars.set_index("date")
