"""Checks of the shared pipeline on a reduced real SPY slice (needs DATALOADER_API_KEY)."""

import numpy as np
import pytest

from src.panel import build_panel
from src.strategy import noise_bounds, noise_sigma, prepare_inputs, run_backtest

pytestmark = pytest.mark.market_data


@pytest.fixture(scope="module")
def real_inputs(market_bars):
    return prepare_inputs(build_panel(market_bars))


def test_real_bars_cover_regular_session(market_bars):
    assert len(market_bars) > 10_000
    assert (market_bars[["open", "high", "low", "close"]] > 0).all().all()
    assert (market_bars["volume"] >= 0).all()
    local = market_bars["timestamp"].dt.tz_convert("America/New_York")
    minutes = local.dt.hour * 60 + local.dt.minute
    regular = market_bars[(minutes >= 9 * 60 + 30) & (minutes < 16 * 60)]
    per_day = regular.groupby(local[regular.index].dt.date).size()
    assert per_day.median() > 380 and per_day.max() <= 390


def test_real_noise_area_brackets_the_open(real_inputs):
    sigma = noise_sigma(real_inputs, 14)
    upper, lower = noise_bounds(real_inputs, sigma, 1.0)
    ok = ~np.isnan(upper)
    assert ok.any()
    assert (upper[ok] > lower[ok]).all()


@pytest.mark.parametrize("stop_mode", ["opposite_band", "band_vwap"])
def test_real_backtest_trades_and_closes_flat(real_inputs, stop_mode):
    res = run_backtest(real_inputs, stop_mode=stop_mode, sizing="dynamic")
    assert res.daily["n_fills"].sum() > 0
    assert (res.daily["n_fills"] % 2 == 0).all()
    assert np.isfinite(res.daily["ret"]).all()
