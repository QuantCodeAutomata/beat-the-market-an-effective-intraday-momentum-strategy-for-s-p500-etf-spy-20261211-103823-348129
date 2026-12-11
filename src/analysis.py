"""Analyses built on the strategy output (paper Sections 3, 4.1-4.6 and FAQ).

Public signatures
-----------------
summarize(res, inputs) -> dict                         # Tables 1-4 statistics + regression + benchmark
case_study(inputs, res, date) -> dict                  # entry/exit/PnL of one session
daily_patterns(panel) -> DataFrame[bool]               # 8 patterns, index = session date
pattern_table(ret, patterns) -> DataFrame              # Table 5
weekday_table(ret) -> DataFrame                        # Table 6
vix_conditional_sharpe(ret, vix_open, thresholds) -> DataFrame
quarterly_returns(ret) -> Series
istar_slippage_fn(inputs, panel) -> Callable           # FAQ Q15
seasonality_profile(inputs, panel, res) -> DataFrame   # FAQ Q18
compound_pct(x) -> float
"""

from typing import Callable

import numpy as np
import pandas as pd

from src import config
from src.metrics import conditional_stats, market_regression, performance_stats, trade_stats
from src.panel import Panel
from src.strategy import BacktestResult, Inputs


def summarize(res: BacktestResult, inputs: Inputs) -> dict:
    """Strategy statistics, trade statistics, SPY regression and buy-and-hold benchmark."""
    daily = res.daily
    spy_close = pd.Series(inputs.day_close, index=inputs.dates)
    spy_ret = spy_close.pct_change()
    window = daily.index
    bh = spy_ret.loc[window]
    # buy-and-hold over the identical window: first strategy day open to the last close
    bh_total = spy_close.iloc[-1] / inputs.day_open[inputs.dates.get_loc(window[0])] - 1.0
    bench = performance_stats(bh)
    bench["total_return"] = float(bh_total)
    years = len(bh) / config.TRADING_DAYS_PER_YEAR
    bench["irr"] = float((1 + bh_total) ** (1 / years) - 1)
    return {
        "strategy": performance_stats(daily["ret"]),
        "trades": trade_stats(res.trades, len(daily)),
        "regression": market_regression(daily["ret"], bh),
        "buy_and_hold": bench,
    }


def case_study(inputs: Inputs, res: BacktestResult, date: str) -> dict:
    """Entry/exit minutes, prices and day return of one session."""
    ts = pd.Timestamp(date)
    tr = res.trades[res.trades["date"] == ts]
    out = {"day_return": float(res.daily["ret"].get(ts, np.nan)), "n_trades": int(len(tr))}
    for i, (_, t) in enumerate(tr.iterrows()):
        out[f"trade{i + 1}"] = {
            "side": int(t["side"]),
            "entry_time": f"{(config.OPEN_MINUTE + int(t['entry_minute'])) // 60:02d}:{(config.OPEN_MINUTE + int(t['entry_minute'])) % 60:02d}",
            "exit_time": f"{(config.OPEN_MINUTE + int(t['exit_minute'])) // 60:02d}:{(config.OPEN_MINUTE + int(t['exit_minute'])) % 60:02d}",
            "entry_price": float(t["entry_price"]), "exit_price": float(t["exit_price"]),
        }
    return out


def daily_patterns(panel: Panel) -> pd.DataFrame:
    """Boolean pattern flags of paper Section 4.2 on the daily OHLC of the regular session.

    'Percentile of the daily range' is read as the position of a price inside that day's
    high-low range, (P - Low) / (High - Low). Triangle is read as the day's high below the higher
    and its low above the lower of the previous two days' highs/lows (inside the 2-day envelope).
    """
    high, low = np.nanmax(panel.high, axis=1), np.nanmin(panel.low, axis=1)
    h, l_ = pd.Series(high, panel.dates), pd.Series(low, panel.dates)
    rng = h - l_
    pos_open = (pd.Series(panel.day_open, panel.dates) - l_) / rng
    pos_close = (pd.Series(panel.day_close, panel.dates) - l_) / rng
    h1, h2, l1, l2 = h.shift(1), h.shift(2), l_.shift(1), l_.shift(2)
    mean_range = rng.rolling(config.TREND_DAY_RANGE_WINDOW).mean().shift(1)
    bull_trend = (pos_open < config.TREND_DAY_OPEN_PCT) & (pos_close > config.TREND_DAY_CLOSE_PCT)
    bear_trend = (pos_open > 1 - config.TREND_DAY_OPEN_PCT) & (pos_close < 1 - config.TREND_DAY_CLOSE_PCT)
    hammer = (pos_open >= config.BIG_TAIL_PCT) & (pos_close >= config.BIG_TAIL_PCT)
    reverse = (pos_open <= 1 - config.BIG_TAIL_PCT) & (pos_close <= 1 - config.BIG_TAIL_PCT)
    return pd.DataFrame({
        "NR4": rng <= rng.rolling(4).min(),
        "NR7": rng <= rng.rolling(7).min(),
        "ID": (h < h1) & (l_ > l1),
        "OD": (h > h1) & (l_ < l1),
        "Triangle": (h < np.maximum(h1, h2)) & (l_ > np.minimum(l1, l2)),
        "Trend": (bull_trend | bear_trend) & (rng > mean_range),
        "BigTail": hammer | reverse,
        "StrongWeakClosure": (pos_close > config.STRONG_CLOSE_PCT) | (pos_close < config.WEAK_CLOSE_PCT),
    })


def pattern_table(ret: pd.Series, patterns: pd.DataFrame, n_trades: pd.Series, lag: int = 1) -> pd.DataFrame:
    """Table 5: strategy PnL on the session following (lag=1) a pattern day, traded days only."""
    traded = ret[n_trades.reindex(ret.index) > 0]
    rows = {"Unconditional": conditional_stats(traded)}
    for name in patterns.columns:
        flag = patterns[name].shift(lag).reindex(traded.index).eq(True)
        rows[name] = conditional_stats(traded[flag])
    return pd.DataFrame(rows).T


def weekday_table(ret: pd.Series, n_trades: pd.Series) -> pd.DataFrame:
    """Table 6: daily PnL statistics by weekday, traded days only."""
    traded = ret[n_trades.reindex(ret.index) > 0]
    rows = {"Unconditional": conditional_stats(traded)}
    for i, name in enumerate(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]):
        rows[name] = conditional_stats(traded[traded.index.dayofweek == i])
    return pd.DataFrame(rows).T


def vix_conditional_sharpe(ret: pd.Series, vix_open: pd.Series, thresholds: list[int]) -> pd.DataFrame:
    """Sharpe ratio and observation count on days with VIX_open > v (Figure 8)."""
    vix = vix_open.reindex(ret.index)
    rows = {}
    for v in thresholds:
        sub = ret[vix > v]
        st = conditional_stats(sub)
        rows[v] = {"n": st["n"], "sharpe": st["sharpe"]}
    return pd.DataFrame(rows).T


def quarterly_returns(ret: pd.Series) -> pd.Series:
    """Compounded return per calendar quarter."""
    return (1.0 + ret).groupby(ret.index.to_period("Q")).prod() - 1.0


def compound_pct(x: pd.Series) -> float:
    """Compounded return of a series of per-trade returns, in percent."""
    return float(((1.0 + x).prod() - 1.0) * 100.0)


def istar_slippage_fn(inputs: Inputs, panel: Panel, sigma_units: str = config.ISTAR_SIGMA_UNITS) -> Callable[[float, float, int], float]:
    """I-Star market impact (FAQ Q15): I*_bp = a1 (Q/ADV)^a2 sigma^a3, cost = price * I*_bp / 1e4.

    ADV and sigma use the previous ISTAR_WINDOW sessions only. ``sigma_units`` selects the unit of
    sigma (the paper does not specify it): 'annual_decimal', 'daily_decimal' or 'annual_percent'.
    """
    daily_volume = pd.Series(np.nansum(panel.volume, axis=1), panel.dates)
    adv = daily_volume.rolling(config.ISTAR_WINDOW).mean().shift(1).to_numpy()
    vol = pd.Series(inputs.ret).rolling(config.ISTAR_WINDOW).std().shift(1).to_numpy()
    if sigma_units == "annual_decimal":
        vol = vol * np.sqrt(config.TRADING_DAYS_PER_YEAR)
    elif sigma_units == "annual_percent":
        vol = vol * np.sqrt(config.TRADING_DAYS_PER_YEAR) * 100.0
    elif sigma_units != "daily_decimal":
        raise ValueError(f"unknown sigma_units {sigma_units}")

    def fn(shares: float, price: float, day: int) -> float:
        if not np.isfinite(adv[day]) or not np.isfinite(vol[day]) or shares <= 0:
            return 0.0
        bp = config.ISTAR_A1 * (shares / adv[day]) ** config.ISTAR_A2 * vol[day] ** config.ISTAR_A3
        return price * bp / 1e4

    return fn


def seasonality_profile(inputs: Inputs, panel: Panel, res: BacktestResult) -> pd.DataFrame:
    """Average cumulative return (in % of position notional) of open trend positions at each
    15-minute timestamp (FAQ Q18): signed (price(t)/entry - 1) while a position is held, averaged
    over all positions held through that timestamp, zero otherwise (before entry)."""
    step = config.SEASONALITY_STEP_MINUTES
    grid = np.arange(0, config.SESSION_MINUTES + 1, step)
    close = pd.DataFrame(panel.close.T).ffill().to_numpy().T
    day_index = {d: i for i, d in enumerate(inputs.dates)}
    sums, counts, aum_sums = np.zeros(len(grid)), np.zeros(len(grid)), np.zeros(len(grid))
    trades = res.trades
    n_days = len(res.daily)
    for _, t in trades.iterrows():
        d = day_index[pd.Timestamp(t["date"])]
        for k, m in enumerate(grid):
            if m < t["entry_minute"]:
                continue
            if m > t["exit_minute"]:
                break
            px = t["entry_price"] if m == t["entry_minute"] else (
                t["exit_price"] if m >= t["exit_minute"] else close[d, m - 1])
            sums[k] += t["side"] * (px / t["entry_price"] - 1.0) * 100.0
            aum_sums[k] += t["side"] * (px - t["entry_price"]) * t["shares"] / t["aum_prev"] * 100.0
            counts[k] += 1
    labels = [f"{(config.OPEN_MINUTE + int(m)) // 60:02d}:{(config.OPEN_MINUTE + int(m)) % 60:02d}" for m in grid]
    # every session counts in the denominator: flat sessions contribute zero return
    return pd.DataFrame({"avg_return_pct_all_days": sums / n_days,
                         "avg_return_pct_of_aum_all_days": aum_sums / n_days,
                         "avg_return_pct_open_positions": np.divide(sums, counts, out=np.zeros_like(sums), where=counts > 0),
                         "n_position_observations": counts}, index=labels)
