"""Experiment 6: day-of-the-week effect of the final strategy (paper Section 4.3, Table 6)."""

import pandas as pd

from src import reference
from src.analysis import weekday_table
from src.pipeline import load_inputs
from src.report import save_table, verdict
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs()
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
    table = weekday_table(res.daily["ret"], res.daily["n_trades"])
    ref = pd.DataFrame(reference.WEEKDAYS, index=["paper_n", "paper_mean_bps", "paper_t", "paper_hit", "paper_sharpe"]).T
    table = table.join(ref)
    table["verdict_mean_bps"] = [verdict(a, b) for a, b in zip(table["mean_bps"], table["paper_mean_bps"])]
    save_table("exp6_weekday", table)
    print(table.round(2))


if __name__ == "__main__":
    main()
