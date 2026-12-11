"""Experiment 4: final strategy Sharpe ratio conditional on the VIX at the open (paper Section 4.1, Figure 8)."""

import pandas as pd

from src import config, reference
from src.analysis import vix_conditional_sharpe
from src.pipeline import load_daily, load_inputs
from src.report import save_bar, save_table, verdict
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs()
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
    vix = load_daily("^VIX", config.SAMPLE_START, config.SAMPLE_END_MAIN, source="yahoo")["open"]
    table = vix_conditional_sharpe(res.daily["ret"], vix, config.VIX_THRESHOLDS)
    traded = vix_conditional_sharpe(res.daily["ret"][res.daily["n_trades"] > 0], vix, config.VIX_THRESHOLDS)
    table["n_traded_days"] = traded["n"]
    table["sharpe_traded_days"] = traded["sharpe"]
    table["paper_sharpe"] = pd.Series(reference.VIX_SHARPE)
    table["verdict"] = [verdict(s, p) for s, p in zip(table["sharpe"], table["paper_sharpe"])]
    save_table("exp4_vix_conditional_sharpe", table)
    save_bar("exp4_vix_conditional_sharpe", list(table.index), list(table["sharpe"]),
             "Final strategy Sharpe ratio conditional on VIX at the open", "VIX open >", "Sharpe ratio",
             list(table["paper_sharpe"]))
    print(table)


if __name__ == "__main__":
    main()
