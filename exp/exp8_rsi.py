"""Experiment 8: lagged 5-day RSI of SPY as a dealer-gamma proxy (paper Section 4.5)."""

import pandas as pd
import statsmodels.api as sm

from src import config, reference
from src.metrics import rsi_wilder
from src.pipeline import load_inputs
from src.report import save_json, verdict
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs()
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
    close = pd.Series(inputs.day_close, inputs.dates)
    rsi_lag = rsi_wilder(close, config.RSI_PERIOD).shift(1)
    out = {}
    for label, mask in (("all_days", slice(None)), ("traded_days", res.daily["n_trades"] > 0)):
        y = res.daily["ret"][mask] * 1e4
        frame = pd.concat([y, rsi_lag.reindex(y.index)], axis=1, keys=["y", "x"]).dropna()
        fit = sm.OLS(frame["y"], sm.add_constant(frame["x"])).fit()
        hac = sm.OLS(frame["y"], sm.add_constant(frame["x"])).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
        out[label] = {"alpha_bps": float(fit.params["const"]), "beta": float(fit.params["x"]),
                      "p_value": float(fit.pvalues["x"]), "p_value_hac": float(hac.pvalues["x"]),
                      "r_squared": float(fit.rsquared), "n_obs": int(fit.nobs),
                      "beta_verdict": verdict(float(fit.params["x"]), reference.RSI_BETA["beta"])}
    out["paper"] = reference.RSI_BETA
    save_json("exp8_rsi_regression", out)
    print(out)


if __name__ == "__main__":
    main()
