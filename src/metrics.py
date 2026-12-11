"""Performance statistics of paper Tables 1-4 and the regressions of Sections 3 / 4.5.

Public signatures
-----------------
performance_stats(ret: Series, benchmark: Series | None = None) -> dict
trade_stats(trades: DataFrame, n_days: int) -> dict
market_regression(ret: Series, spy_ret: Series) -> dict          # alpha (annualised), beta, t, p
conditional_stats(ret_bps: Series) -> dict                       # n, mean_bps, t_stat, hit, sharpe
spy_buy_and_hold(day_open, day_close, dates) -> Series           # daily returns of the benchmark
rsi_wilder(close: Series, period: int) -> Series
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from src import config


def performance_stats(ret: pd.Series) -> dict:
    """Total return, IRR (CAGR), annualised volatility, Sharpe, hit ratio, MDD, skew, best/worst day.

    Sharpe = mean/std * sqrt(252) of daily returns (zero risk-free rate, as in the paper's tables).
    IRR is the compound annual growth rate over the sample (paper does not define it further).
    """
    ret = ret.dropna()
    if len(ret) < 2:
        raise ValueError("need at least two daily returns")
    equity = (1.0 + ret).cumprod()
    years = len(ret) / config.TRADING_DAYS_PER_YEAR
    std = ret.std(ddof=1)
    peak = np.maximum.accumulate(np.concatenate([[1.0], equity.to_numpy()]))[1:]
    return {
        "total_return": float(equity.iloc[-1] - 1.0),
        "irr": float(equity.iloc[-1] ** (1.0 / years) - 1.0),
        "volatility": float(std * np.sqrt(config.TRADING_DAYS_PER_YEAR)),
        "sharpe": float(ret.mean() / std * np.sqrt(config.TRADING_DAYS_PER_YEAR)) if std > 0 else float("nan"),
        "hit_ratio": float((ret > 0).sum() / max(int((ret != 0).sum()), 1)),  # share of days with a non-zero PnL
        "hit_ratio_all_days": float((ret > 0).mean()),
        "max_drawdown": float(((equity.to_numpy() - peak) / peak).min()),
        "skewness": float(stats.skew(ret, bias=False)),
        "worst_day": float(ret.min()),
        "best_day": float(ret.max()),
        "n_days": int(len(ret)),
    }


def trade_stats(trades: pd.DataFrame, n_days: int) -> dict:
    """Trade count, trades/day, hit ratio, average PnL per share, worst/best trade (return on AUM)."""
    if trades.empty:
        return {"n_trades": 0}
    worst, best = trades.loc[trades["ret_aum"].idxmin()], trades.loc[trades["ret_aum"].idxmax()]
    return {
        "n_trades": int(2 * len(trades)),  # entry and exit fills, the paper's trade count convention
        "n_round_trips": int(len(trades)),
        "trades_per_day": float(2 * len(trades) / n_days),
        "trade_hit_ratio": float((trades["pnl"] > 0).mean()),
        "avg_pnl_per_share": float(trades["pnl_per_share"].mean()),
        "worst_trade": float(worst["ret_aum"]),
        "worst_trade_date": str(pd.Timestamp(worst["date"]).date()),
        "best_trade": float(best["ret_aum"]),
        "best_trade_date": str(pd.Timestamp(best["date"]).date()),
    }


def market_regression(ret: pd.Series, spy_ret: pd.Series) -> dict:
    """OLS Ret_Mom,t = alpha + beta Ret_SPY,t + eps; alpha annualised by x252 (Section 3)."""
    frame = pd.concat([ret, spy_ret], axis=1, keys=["y", "x"]).dropna()
    fit = sm.OLS(frame["y"], sm.add_constant(frame["x"])).fit()
    return {
        "alpha_annualized": float(fit.params["const"] * config.TRADING_DAYS_PER_YEAR),
        "alpha_t": float(fit.tvalues["const"]),
        "alpha_p": float(fit.pvalues["const"]),
        "beta": float(fit.params["x"]),
        "beta_t": float(fit.tvalues["x"]),
        "beta_p": float(fit.pvalues["x"]),
        "r_squared": float(fit.rsquared),
        "n_obs": int(fit.nobs),
    }


def conditional_stats(ret: pd.Series) -> dict:
    """Subset statistics of Tables 5-6 (returns in decimal; PnL reported in bps).

    t-stat = mean / (std / sqrt(n)); Sharpe = mean/std * sqrt(252) on the subset.
    """
    ret = ret.dropna()
    n = len(ret)
    if n < 2:
        return {"n": n, "mean_bps": np.nan, "t_stat": np.nan, "hit_ratio": np.nan, "sharpe": np.nan}
    std = ret.std(ddof=1)
    return {
        "n": n,
        "mean_bps": float(ret.mean() * 1e4),
        "t_stat": float(ret.mean() / (std / np.sqrt(n))) if std > 0 else np.nan,
        "hit_ratio": float((ret > 0).mean()),
        "sharpe": float(ret.mean() / std * np.sqrt(config.TRADING_DAYS_PER_YEAR)) if std > 0 else np.nan,
    }


def spy_buy_and_hold(close: pd.Series) -> pd.Series:
    """Daily close-to-close returns of SPY buy-and-hold (benchmark of Table 1)."""
    return close.pct_change()


def rsi_wilder(close: pd.Series, period: int = config.RSI_PERIOD) -> pd.Series:
    """Wilder RSI on daily closes (exponential smoothing with alpha = 1/period)."""
    delta = close.diff()
    gain = delta.clip(lower=0.0).ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
    loss = (-delta.clip(upper=0.0)).ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
    rs = gain / loss
    return 100.0 - 100.0 / (1.0 + rs)
