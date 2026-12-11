"""Intraday momentum strategy on the Noise Area (paper Section 3).

Public signatures
-----------------
prepare_inputs(panel: Panel) -> Inputs
noise_sigma(inputs: Inputs, lookback: int) -> np.ndarray              # (D, 13), Eq. sigma_t(HH:MM)
noise_bounds(inputs, sigma, vm) -> tuple[np.ndarray, np.ndarray]      # (UB, LB), each (D, 13)
sizing_volatility(inputs: Inputs, window: int) -> np.ndarray          # (D,) sigma_SPY,t
run_backtest(inputs, *, stop_mode, sizing, vm, lookback, commission, slippage,
             direction, entry_requires_vwap, reenter_same_checkpoint,
             slippage_fn, aum0) -> BacktestResult
BacktestResult.daily: DataFrame indexed by session date with columns
    ret, aum, shares, leverage, n_fills, n_trades, pnl, gross_pnl, costs
BacktestResult.trades: DataFrame with columns
    date, side, entry_minute, exit_minute, entry_price, exit_price, shares, aum_prev,
    gross_pnl, costs, pnl, ret_aum, pnl_per_share
(minutes are offsets after 09:30; side is +1 long / -1 short.)
"""

from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd

from src import config
from src.panel import Panel, checkpoint_prices, checkpoint_vwap, daily_returns

STOP_MODES = ("opposite_band", "band_only", "band_vwap", "vwap_only")
SIZINGS = ("fixed", "dynamic")
DIRECTIONS = ("both", "long_only", "short_only")


@dataclass
class Inputs:
    """Checkpoint-level arrays derived once from a Panel."""

    dates: pd.DatetimeIndex
    price: np.ndarray  # (D, 13) price at 10:00 ... 16:00
    vwap: np.ndarray  # (D, 13) cumulative VWAP at the same checkpoints
    day_open: np.ndarray  # (D,) Open_t(9:30)
    day_close: np.ndarray  # (D,) Close_t(16:00)
    exit_price: np.ndarray  # (D,) close of the last bar (forced exit price)
    exit_minute: np.ndarray  # (D,) minutes after 09:30 of the forced exit
    ret: np.ndarray  # (D,) close-to-close return


@dataclass
class BacktestResult:
    daily: pd.DataFrame
    trades: pd.DataFrame


def prepare_inputs(panel: Panel, vwap_price: str = "typical") -> Inputs:
    """Derive checkpoint prices, VWAP and daily series from a session panel."""
    return Inputs(
        dates=panel.dates,
        price=checkpoint_prices(panel),
        vwap=checkpoint_vwap(panel, vwap_price),
        day_open=panel.day_open,
        day_close=panel.day_close,
        exit_price=panel.day_close,
        exit_minute=panel.last_slot + 1,
        ret=daily_returns(panel),
    )


def noise_sigma(inputs: Inputs, lookback: int) -> np.ndarray:
    """sigma_t(HH:MM): mean over the previous ``lookback`` sessions of |P(HH:MM)/Open - 1|.

    Row t only uses sessions t-lookback ... t-1 (no look-ahead). At least lookback-1
    valid observations are required (half-day sessions lack the afternoon checkpoints).
    """
    if lookback < 1:
        raise ValueError("lookback must be >= 1")
    move = np.abs(inputs.price / inputs.day_open[:, None] - 1.0)
    rolled = pd.DataFrame(move).rolling(lookback, min_periods=max(lookback - 1, 1)).mean()
    return rolled.shift(1).to_numpy()


def noise_bounds(inputs: Inputs, sigma: np.ndarray, vm: float) -> tuple[np.ndarray, np.ndarray]:
    """Gap-adjusted Noise Area: UB = max(Open, PrevClose)(1+VM sigma), LB = min(.)(1-VM sigma)."""
    prev_close = np.concatenate([[np.nan], inputs.day_close[:-1]])
    hi = np.fmax(inputs.day_open, prev_close)[:, None]
    lo = np.fmin(inputs.day_open, prev_close)[:, None]
    hi = np.where(np.isnan(prev_close)[:, None], np.nan, hi)
    lo = np.where(np.isnan(prev_close)[:, None], np.nan, lo)
    return hi * (1.0 + vm * sigma), lo * (1.0 - vm * sigma)


def sizing_volatility(inputs: Inputs, window: int = config.SIZING_VOL_WINDOW) -> np.ndarray:
    """sigma_SPY,t: sample std (ddof=1, i.e. the 1/(n-1) formula) of the previous ``window``
    daily close-to-close returns, using sessions t-window ... t-1 only."""
    out = pd.Series(inputs.ret).rolling(window, min_periods=window).std(ddof=1).shift(1)
    return out.to_numpy()


def _next_position(pos: int, p: float, ub: float, lb: float, vwap: float, stop_mode: str,
                   entry_requires_vwap: bool, reenter_same_checkpoint: bool) -> int:
    """Position held after the checkpoint decision (Section 3)."""
    long_ok = p > ub and (p > vwap if entry_requires_vwap else True)
    short_ok = p < lb and (p < vwap if entry_requires_vwap else True)
    if stop_mode == "opposite_band":
        if pos == 0:
            return 1 if long_ok else (-1 if short_ok else 0)
        if pos == 1 and p < lb:
            return -1
        if pos == -1 and p > ub:
            return 1
        return pos
    if stop_mode == "band_vwap":
        stop_long, stop_short = max(ub, vwap), min(lb, vwap)
    elif stop_mode == "band_only":
        stop_long, stop_short = ub, lb
    else:
        stop_long, stop_short = vwap, vwap
    if pos == 1:
        if p > stop_long:
            return 1
        pos = 0
        if not reenter_same_checkpoint:
            return 0
    elif pos == -1:
        if p < stop_short:
            return -1
        pos = 0
        if not reenter_same_checkpoint:
            return 0
    return 1 if long_ok else (-1 if short_ok else 0)


def run_backtest(
    inputs: Inputs,
    *,
    stop_mode: str = "band_vwap",
    sizing: str = "dynamic",
    vm: float = config.VOLATILITY_MULTIPLIER,
    lookback: int = config.LOOKBACK_DAYS,
    commission: float = config.COMMISSION_PER_SHARE,
    slippage: float = config.SLIPPAGE_PER_SHARE,
    direction: str = "both",
    entry_requires_vwap: bool = False,
    reenter_same_checkpoint: bool = True,
    slippage_fn: Callable[[float, float, int], float] | None = None,
    aum0: float = config.AUM_0,
) -> BacktestResult:
    """Day-by-day simulation with daily AUM compounding.

    Signals and stops are evaluated only at the semi-hourly checkpoints; every position is
    closed at the session close. ``slippage_fn(shares, price, day_index)`` returns the adverse
    slippage per share of one fill and replaces the flat ``slippage`` when given.
    """
    if stop_mode not in STOP_MODES or sizing not in SIZINGS or direction not in DIRECTIONS:
        raise ValueError("invalid stop_mode, sizing or direction")
    n_days = len(inputs.dates)
    sigma = noise_sigma(inputs, lookback)
    ub, lb = noise_bounds(inputs, sigma, vm)
    sig_spy = sizing_volatility(inputs)
    first_day = max(lookback, config.SIZING_VOL_WINDOW + 1)
    n_dec = config.N_CHECKPOINTS - 1  # decisions at 10:00 ... 15:30; 16:00 is the forced close
    cp_minutes = np.arange(1, config.N_CHECKPOINTS + 1) * config.CHECKPOINT_MINUTES
    aum = aum0
    rows, trades = [], []
    for d in range(n_days):
        if d < first_day:
            rows.append((np.nan, aum, 0.0, 0.0, 0, 0, 0.0, 0.0, 0.0))
            continue
        lev = 1.0 if sizing == "fixed" else min(config.MAX_LEVERAGE, config.TARGET_VOLATILITY / sig_spy[d])
        shares = float(np.floor(aum * lev / inputs.day_open[d]))
        pos, entry_px, entry_min = 0, 0.0, 0
        day_trades = []
        for c in range(n_dec):
            p = inputs.price[d, c]
            if np.isnan(p) or np.isnan(ub[d, c]) or np.isnan(inputs.vwap[d, c]):
                break
            new = _next_position(pos, p, ub[d, c], lb[d, c], inputs.vwap[d, c], stop_mode,
                                 entry_requires_vwap, reenter_same_checkpoint)
            if direction == "long_only" and new == -1:
                new = 0
            elif direction == "short_only" and new == 1:
                new = 0
            if new != pos:
                if pos != 0:
                    day_trades.append((pos, entry_min, int(cp_minutes[c]), entry_px, p))
                pos, entry_px, entry_min = new, p, int(cp_minutes[c])
        if pos != 0:
            day_trades.append((pos, entry_min, int(inputs.exit_minute[d]), entry_px, inputs.exit_price[d]))
        gross = costs = 0.0
        for side, m0, m1, p0, p1 in day_trades:
            g = side * (p1 - p0) * shares
            if slippage_fn is None:
                cst = 2.0 * (commission + slippage) * shares
            else:
                cst = 2.0 * commission * shares + shares * (slippage_fn(shares, p0, d) + slippage_fn(shares, p1, d))
            gross += g
            costs += cst
            trades.append((inputs.dates[d], side, m0, m1, p0, p1, shares, aum, g, cst, g - cst, (g - cst) / aum,
                           (g - cst) / shares if shares else np.nan))
        pnl = gross - costs
        ret = pnl / aum
        rows.append((ret, aum + pnl, shares, lev, 2 * len(day_trades), len(day_trades), pnl, gross, costs))
        aum += pnl
    daily = pd.DataFrame(rows, index=inputs.dates,
                         columns=["ret", "aum", "shares", "leverage", "n_fills", "n_trades", "pnl", "gross_pnl", "costs"])
    trade_df = pd.DataFrame(trades, columns=[
        "date", "side", "entry_minute", "exit_minute", "entry_price", "exit_price", "shares", "aum_prev",
        "gross_pnl", "costs", "pnl", "ret_aum", "pnl_per_share"])
    return BacktestResult(daily=daily.iloc[first_day:], trades=trade_df)
