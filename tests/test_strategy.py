import numpy as np
import pandas as pd
import pytest

from src import config
from src.metrics import conditional_stats, market_regression, performance_stats, rsi_wilder
from src.panel import build_panel, checkpoint_prices, checkpoint_vwap
from src.strategy import (Inputs, _next_position, noise_bounds, noise_sigma, prepare_inputs, run_backtest,
                          sizing_volatility)


@pytest.fixture(scope="module")
def inputs(synth_bars) -> Inputs:
    return prepare_inputs(build_panel(synth_bars))


def test_panel_shape_and_checkpoints(synth_bars, inputs):
    panel = build_panel(synth_bars)
    assert panel.close.shape == (60, 390)
    price = checkpoint_prices(panel)
    assert price.shape == (60, 13)
    # price at 10:00 is the close of the 09:59 bar (slot 29); 16:00 is the last bar
    assert price[0, 0] == panel.close[0, 29]
    assert price[0, -1] == panel.day_close[0]


def test_vwap_between_low_and_high_of_range(synth_bars):
    panel = build_panel(synth_bars)
    vwap = checkpoint_vwap(panel)
    assert np.all(vwap[:, -1] <= panel.high.max(axis=1)) and np.all(vwap[:, -1] >= panel.low.min(axis=1))


def test_noise_sigma_has_no_lookahead(synth_bars):
    inp = prepare_inputs(build_panel(synth_bars))
    base = noise_sigma(inp, 14)
    changed = prepare_inputs(build_panel(synth_bars))
    changed.price[30:] *= 1.5  # modify the future
    after = noise_sigma(changed, 14)
    assert np.allclose(base[:31], after[:31], equal_nan=True)
    assert np.isnan(base[13]).all() or np.isnan(base[:13]).all()


def test_noise_sigma_equals_manual_mean(inputs):
    sig = noise_sigma(inputs, 14)
    t = 20
    manual = np.mean([abs(inputs.price[t - i, 3] / inputs.day_open[t - i] - 1) for i in range(1, 15)])
    assert sig[t, 3] == pytest.approx(manual)


def test_bounds_use_gap_adjustment(inputs):
    sig = noise_sigma(inputs, 14)
    ub, lb = noise_bounds(inputs, sig, 1.0)
    t = 25
    hi = max(inputs.day_open[t], inputs.day_close[t - 1])
    assert ub[t, 0] == pytest.approx(hi * (1 + sig[t, 0]))
    assert (ub[20:] > lb[20:]).all()


def test_vm_widens_bounds(inputs):
    sig = noise_sigma(inputs, 14)
    ub1, lb1 = noise_bounds(inputs, sig, 1.0)
    ub2, lb2 = noise_bounds(inputs, sig, 2.0)
    assert (ub2[20:] > ub1[20:]).all() and (lb2[20:] < lb1[20:]).all()


@pytest.mark.parametrize("stop_mode", ["opposite_band", "band_vwap", "vwap_only"])
def test_decision_rules(stop_mode):
    args = dict(ub=101.0, lb=99.0, vwap=100.0, stop_mode=stop_mode, entry_requires_vwap=False,
                reenter_same_checkpoint=True)
    assert _next_position(0, 101.5, **args) == 1
    assert _next_position(0, 98.5, **args) == -1
    assert _next_position(0, 100.0, **args) == 0


def test_opposite_band_reverses_and_band_vwap_stops():
    args = dict(ub=101.0, lb=99.0, vwap=100.5, entry_requires_vwap=False, reenter_same_checkpoint=True)
    assert _next_position(1, 98.0, stop_mode="opposite_band", **args) == -1
    assert _next_position(1, 100.9, stop_mode="opposite_band", **args) == 1  # still above lb
    assert _next_position(1, 100.9, stop_mode="band_vwap", **args) == 0  # <= max(ub, vwap)
    assert _next_position(1, 100.9, stop_mode="vwap_only", **args) == 1  # above vwap
    assert _next_position(-1, 99.2, stop_mode="band_vwap", **args) == 0  # >= min(lb, vwap)


def test_sizing_volatility_is_sample_std_of_prior_returns(inputs):
    sig = sizing_volatility(inputs, 14)
    t = 30
    assert sig[t] == pytest.approx(np.std(inputs.ret[t - 14:t], ddof=1))
    assert np.isnan(sig[:14]).all()


def test_backtest_accounting_and_costs(inputs):
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="fixed")
    d, tr = res.daily, res.trades
    assert len(d) == 60 - 15
    # AUM compounds exactly with the daily return
    assert np.allclose(d["aum"].to_numpy()[1:], d["aum"].to_numpy()[:-1] * (1 + d["ret"].to_numpy()[1:]))
    # cost per fill is commission + slippage per share
    assert tr["costs"].to_numpy() == pytest.approx(2 * (0.0035 + 0.001) * tr["shares"].to_numpy())
    assert (tr["shares"] == np.floor(tr["aum_prev"] / inputs.day_open[inputs.dates.get_indexer(tr["date"])])).all()


def test_zero_costs_raise_returns(inputs):
    cost = run_backtest(inputs, sizing="fixed").daily["ret"].sum()
    free = run_backtest(inputs, sizing="fixed", commission=0.0, slippage=0.0).daily["ret"].sum()
    assert free > cost


def test_trades_are_flat_at_close_and_ordered(inputs):
    tr = run_backtest(inputs, stop_mode="opposite_band", sizing="fixed").trades
    assert (tr["entry_minute"] < tr["exit_minute"]).all()
    assert tr["entry_minute"].min() >= 30


def test_long_only_and_short_only_partition_signals(inputs):
    both = run_backtest(inputs, sizing="fixed").trades
    long_ = run_backtest(inputs, sizing="fixed", direction="long_only").trades
    short = run_backtest(inputs, sizing="fixed", direction="short_only").trades
    assert (long_["side"] == 1).all() and (short["side"] == -1).all()
    assert len(long_) + len(short) >= len(both) * 0.8


def test_dynamic_leverage_cap(inputs):
    d = run_backtest(inputs, sizing="dynamic").daily
    assert (d["leverage"] <= config.MAX_LEVERAGE + 1e-12).all()


def test_wider_noise_area_reduces_trades(inputs):
    n1 = len(run_backtest(inputs, vm=0.5).trades)
    n2 = len(run_backtest(inputs, vm=2.0).trades)
    assert n2 <= n1


def test_metrics_known_values():
    ret = pd.Series([0.01, -0.01, 0.02, 0.0, -0.005] * 20)
    st = performance_stats(ret)
    assert st["total_return"] == pytest.approx((1 + ret).prod() - 1)
    assert st["max_drawdown"] <= 0 and 0 <= st["hit_ratio"] <= 1
    cs = conditional_stats(ret * 1)
    assert cs["t_stat"] == pytest.approx(ret.mean() / (ret.std() / np.sqrt(100)))


def test_market_regression_recovers_alpha_beta():
    rng = np.random.default_rng(1)
    x = pd.Series(rng.normal(0, 0.01, 2000))
    y = 0.0005 - 0.05 * x + rng.normal(0, 0.001, 2000)
    out = market_regression(y, x)
    assert out["beta"] == pytest.approx(-0.05, abs=0.01)
    assert out["alpha_annualized"] == pytest.approx(0.0005 * 252, abs=0.02)


def test_rsi_bounds_and_direction():
    up = pd.Series(np.arange(1.0, 30.0))
    assert rsi_wilder(up, 5).dropna().iloc[-1] == pytest.approx(100.0)
    assert (rsi_wilder(pd.Series(np.random.default_rng(0).normal(100, 1, 100)), 5).dropna().between(0, 100)).all()
