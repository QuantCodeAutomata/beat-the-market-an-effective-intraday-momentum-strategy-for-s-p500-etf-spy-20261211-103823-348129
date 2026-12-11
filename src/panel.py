"""Session panel: one-minute regular-hours bars arranged as a (day x minute) grid.

Signature summary
-----------------
build_panel(bars: DataFrame) -> Panel
    ``bars`` has columns timestamp (UTC), open, high, low, close, volume (one ticker).
Panel fields (numpy arrays, D sessions x 390 minute slots; slot k is the bar that
starts at 09:30 + k minutes, so the price "at HH:MM" is the close of slot
minutes(HH:MM - 09:30) - 1):
    dates, open, high, low, close, volume, last_slot, day_open, day_close
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src import config


@dataclass
class Panel:
    """Regular-hours minute grid of one instrument."""

    dates: pd.DatetimeIndex  # session dates (New York)
    open: np.ndarray  # (D, 390) bar open, NaN where no trade occurred
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    volume: np.ndarray
    last_slot: np.ndarray  # (D,) index of the last bar of each session (389 on a full day)
    day_open: np.ndarray  # (D,) Open_t(9:30): open of the first bar of the session
    day_close: np.ndarray  # (D,) Close_t(16:00): close of the last bar of the session

    @property
    def n_days(self) -> int:
        return len(self.dates)


def build_panel(bars: pd.DataFrame) -> Panel:
    """Arrange one-minute bars of a single ticker into a session grid.

    Only bars starting in [09:30, 16:00) New York time are kept. Sessions with fewer than
    ``config.MIN_BARS_PER_SESSION`` bars are dropped.
    """
    required = {"timestamp", "open", "high", "low", "close", "volume"}
    if not required.issubset(bars.columns):
        raise ValueError(f"bars lack columns {required - set(bars.columns)}")
    ts = pd.DatetimeIndex(pd.to_datetime(bars["timestamp"], utc=True)).tz_convert("America/New_York")
    slot = ts.hour * 60 + ts.minute - config.OPEN_MINUTE
    keep = (slot >= 0) & (slot < config.SESSION_MINUTES)
    bars, ts, slot = bars.loc[keep], ts[keep], np.asarray(slot[keep])
    if len(bars) == 0:
        raise ValueError("no regular-hours bars")
    day = ts.normalize().tz_localize(None)
    uniq, inv = np.unique(np.asarray(day.values), return_inverse=True)
    counts = np.bincount(inv, minlength=len(uniq))
    good = counts >= config.MIN_BARS_PER_SESSION
    remap = np.cumsum(good) - 1
    sel = good[inv]
    inv, slot, bars = remap[inv[sel]], slot[sel], bars.loc[sel]
    n_days = int(good.sum())
    grids = {}
    for name in ("open", "high", "low", "close", "volume"):
        g = np.full((n_days, config.SESSION_MINUTES), np.nan)
        g[inv, slot] = bars[name].to_numpy(dtype=float)
        grids[name] = g
    present = ~np.isnan(grids["close"])
    last_slot = config.SESSION_MINUTES - 1 - np.argmax(present[:, ::-1], axis=1)
    first_slot = np.argmax(present, axis=1)
    rows = np.arange(n_days)
    return Panel(
        dates=pd.DatetimeIndex(uniq[good]),
        last_slot=last_slot,
        day_open=grids["open"][rows, first_slot],
        day_close=grids["close"][rows, last_slot],
        **grids,
    )


def checkpoint_prices(panel: Panel) -> np.ndarray:
    """Price at each checkpoint 10:00, 10:30, ..., 16:00 (shape D x 13).

    The price at HH:MM is the close of the bar that starts one minute earlier. Missing
    minutes carry the last traded close forward within the day; checkpoints after the
    session's last bar are NaN (early-close days).
    """
    filled = pd.DataFrame(panel.close.T).ffill().to_numpy().T
    idx = np.arange(1, config.N_CHECKPOINTS + 1) * config.CHECKPOINT_MINUTES - 1
    prices = filled[:, idx].copy()
    prices[idx[None, :] > panel.last_slot[:, None]] = np.nan
    return prices


def checkpoint_valid(panel: Panel) -> np.ndarray:
    """Boolean (D x 13): checkpoint exists in the session (early-close days lose the tail)."""
    idx = np.arange(1, config.N_CHECKPOINTS + 1) * config.CHECKPOINT_MINUTES - 1
    return idx[None, :] <= panel.last_slot[:, None]


def checkpoint_vwap(panel: Panel, price: str = "typical") -> np.ndarray:
    """Cumulative market-hours VWAP from 09:30 up to each checkpoint (D x 13).

    VWAP uses the bar typical price (H+L+C)/3 weighted by volume, as in the authors'
    reference implementation (Concretum Group Python backtest, Step 2). ``price='close'``
    weights the bar close instead (sensitivity check; the paper does not state the price).
    """
    if price not in ("typical", "close"):
        raise ValueError("price must be 'typical' or 'close'")
    typical = (panel.high + panel.low + panel.close) / 3.0 if price == "typical" else panel.close
    vol = np.nan_to_num(panel.volume, nan=0.0)
    pv = np.nan_to_num(typical * panel.volume, nan=0.0)
    cum_pv, cum_v = np.cumsum(pv, axis=1), np.cumsum(vol, axis=1)
    idx = np.arange(1, config.N_CHECKPOINTS + 1) * config.CHECKPOINT_MINUTES - 1
    with np.errstate(invalid="ignore", divide="ignore"):
        vwap = cum_pv[:, idx] / cum_v[:, idx]
    vwap[idx[None, :] > panel.last_slot[:, None]] = np.nan
    return vwap


def daily_returns(panel: Panel) -> np.ndarray:
    """Close-to-close daily returns of the regular session; element 0 is NaN."""
    ret = np.full(panel.n_days, np.nan)
    ret[1:] = panel.day_close[1:] / panel.day_close[:-1] - 1.0
    return ret
