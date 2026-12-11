"""Experiment 12: conditional profitability of short trades (FAQ Q19-Q21)."""

import pandas as pd
import statsmodels.api as sm

from src import config, reference
from src.analysis import compound_pct
from src.pipeline import load_daily, load_inputs
from src.report import save_json, save_table
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs(end=config.SAMPLE_END_EXTENDED)
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
    shorts = res.trades[res.trades["side"] == -1].copy()
    shorts["date"] = pd.to_datetime(shorts["date"])
    vix = load_daily(config.VIX_TICKER, config.SAMPLE_START, config.SAMPLE_END_EXTENDED, source="yahoo")
    vix_open = vix["open"]
    vix_avg = vix[["open", "high", "low", "close"]].mean(axis=1)
    shorts["vix_open"] = vix_open.reindex(shorts["date"]).to_numpy()
    shorts["vix_avg"] = vix_avg.reindex(shorts["date"]).to_numpy()
    shorts["pnl_bps"] = shorts["ret_aum"] * 1e4
    frame = shorts.dropna(subset=["vix_avg"])
    fit = sm.OLS(frame["pnl_bps"], sm.add_constant(frame["vix_avg"])).fit()
    reg = {"beta": float(fit.params["vix_avg"]), "p_value": float(fit.pvalues["vix_avg"]),
           "paper_p_value": reference.SHORT_VIX_REG_P, "n_short_trades": int(fit.nobs)}

    rows = {"All": {"total_return_pct": compound_pct(shorts["ret_aum"]), "paper_pct": reference.SHORT_VIX["All"]}}
    for v in config.VIX_SHORT_THRESHOLDS:
        sub = shorts[shorts["vix_open"] > v]
        rows[f">{v}"] = {"total_return_pct": compound_pct(sub["ret_aum"]), "paper_pct": reference.SHORT_VIX[v],
                         "n_trades": len(sub)}
    save_table("exp12_short_vix_thresholds", pd.DataFrame(rows).T)

    close = pd.Series(inputs.day_close, inputs.dates)
    sma_rows = {"All": {"total_return_pct": compound_pct(shorts["ret_aum"]), "paper_pct": reference.SHORT_SMA["All"]}}
    for w in config.SMA_WINDOWS:
        sma = close.rolling(w).mean().shift(1)  # SMA as of the previous close
        below = (close.shift(1) < sma).reindex(shorts["date"]).to_numpy()
        valid = sma.reindex(shorts["date"]).notna().to_numpy()
        for name, mask in (("Bear", below & valid), ("Bull", ~below & valid)):
            sub = shorts[mask]
            sma_rows[f"{name} SMA{w}"] = {"total_return_pct": compound_pct(sub["ret_aum"]),
                                          "paper_pct": reference.SHORT_SMA[name][w], "n_trades": len(sub)}
    save_table("exp12_short_sma_regimes", pd.DataFrame(sma_rows).T)
    save_json("exp12_short_vix_regression", reg)
    print(reg, pd.DataFrame(rows).T.round(1), pd.DataFrame(sma_rows).T.round(1), sep="\n")


if __name__ == "__main__":
    main()
