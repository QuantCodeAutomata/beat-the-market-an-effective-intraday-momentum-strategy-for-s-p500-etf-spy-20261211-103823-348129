"""Shared fixtures: synthetic one-minute bars and the market-data slice."""

import os

import numpy as np
import pandas as pd
import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "market_data: needs the live market-data APIs and keys")


def synthetic_minute_bars(n_days: int = 60, seed: int = 0, drift: float = 0.0) -> pd.DataFrame:
    """Random-walk one-minute SPY-like bars (09:30-15:59 ET) on business days."""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2021-01-04", periods=n_days)
    frames, price = [], 400.0
    for day in days:
        start = pd.Timestamp(day).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        idx = pd.date_range(start, periods=390, freq="min")
        steps = rng.normal(drift, 0.0003, 390)
        close = price * np.exp(np.cumsum(steps))
        open_ = np.concatenate([[price], close[:-1]])
        frames.append(pd.DataFrame({
            "timestamp": idx.tz_convert("UTC"), "open": open_,
            "high": np.maximum(open_, close) * 1.0001, "low": np.minimum(open_, close) * 0.9999,
            "close": close, "volume": rng.integers(1000, 5000, 390).astype(float)}))
        price = close[-1]
    return pd.concat(frames, ignore_index=True)


@pytest.fixture(scope="session")
def synth_bars() -> pd.DataFrame:
    return synthetic_minute_bars()


@pytest.fixture(scope="session")
def market_bars(request) -> pd.DataFrame:
    """Reduced real slice (SPY, 2022 H1 plus 2021 Q4 warm-up), cached between runs."""
    if not os.environ.get("DATALOADER_API_KEY"):
        pytest.skip("DATALOADER_API_KEY not set")
    from data.data_loader import load_intraday
    path = request.config.cache.mkdir("market") / "spy_slice.pkl"
    if path.exists():
        return pd.read_pickle(path)
    bars = load_intraday("SPY", "2021-12-01", "2022-03-31", adjust_dividends=False)
    bars.to_pickle(path)
    return bars
