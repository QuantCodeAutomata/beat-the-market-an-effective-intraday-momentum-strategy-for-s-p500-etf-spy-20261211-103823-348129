"""Experiment 3: final strategy (band + VWAP stop, volatility-targeted sizing) and the market regression
(paper Section 3, Tables 3-4)."""

import pandas as pd
import statsmodels.api as sm

from exp.exp1_base import flat
from src import reference
from src.analysis import summarize
from src.pipeline import load_inputs
from src.report import compare_table, save_json, save_table
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs()
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
    summary = summarize(res, inputs)
    daily = res.daily
    bh = pd.Series(inputs.day_close, inputs.dates).pct_change().loc[daily.index]
    ols = sm.OLS(daily["ret"], sm.add_constant(bh)).fit()
    reg = {"alpha_annualized": float(ols.params["const"] * 252), "alpha_t": float(ols.tvalues["const"]),
           "alpha_p": float(ols.pvalues["const"]), "beta": float(ols.params.iloc[1]),
           "beta_t": float(ols.tvalues.iloc[1]), "beta_p": float(ols.pvalues.iloc[1])}
    save_json("exp3_final", {**summary, "ols": reg, "mean_leverage": float(daily["leverage"].mean())})
    table = compare_table(flat(summary), reference.FINAL)
    save_table("exp3_final_vs_paper", table)
    print(table, "\n", reg, summary["trades"], "traded days", int((daily["n_trades"] > 0).sum()))


if __name__ == "__main__":
    main()
