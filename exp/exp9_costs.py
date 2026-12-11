"""Experiment 9: commission sweep of the final strategy (paper Section 4.6, Figure 10)."""

import pandas as pd

from src import config, reference
from src.metrics import performance_stats
from src.pipeline import load_inputs
from src.report import save_bar, save_table, verdict
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs()
    rows = {}
    for c in config.COMMISSION_GRID:
        st = performance_stats(run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic", commission=c).daily["ret"])
        rows[c] = {"total_return_pct": st["total_return"] * 100, "sharpe": st["sharpe"],
                   "paper_total_return_pct": reference.COMMISSION_TOTAL_RETURN_PCT[c]}
    table = pd.DataFrame(rows).T
    table["verdict"] = [verdict(a, b) for a, b in zip(table["total_return_pct"], table["paper_total_return_pct"])]
    save_table("exp9_commission_sweep", table)
    save_bar("exp9_commission_sweep", list(table.index), list(table["total_return_pct"]),
             "Total return vs commission per share (slippage $0.001)", "Commission per share (USD)",
             "Total return (%)", list(table["paper_total_return_pct"]))
    print(table.round(2))


if __name__ == "__main__":
    main()
