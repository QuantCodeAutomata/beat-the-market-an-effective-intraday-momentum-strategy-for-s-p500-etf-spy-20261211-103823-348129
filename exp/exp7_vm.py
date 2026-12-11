"""Experiment 7: Volatility Multiplier sweep of the final strategy (paper Section 4.4, Figure 9)."""

import pandas as pd

from src import config, reference
from src.metrics import performance_stats
from src.pipeline import load_inputs
from src.report import save_bar, save_table, verdict
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs()
    rows = {}
    for vm in config.VM_GRID:
        st = performance_stats(run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic", vm=vm).daily["ret"])
        rows[vm] = {"sharpe": st["sharpe"], "total_return_pct": st["total_return"] * 100,
                    "paper_sharpe": reference.VM_SHARPE[vm], "paper_total_return_pct": reference.VM_TOTAL_RETURN_PCT[vm]}
    table = pd.DataFrame(rows).T
    table["verdict_sharpe"] = [verdict(a, b) for a, b in zip(table["sharpe"], table["paper_sharpe"])]
    table["verdict_total_return"] = [verdict(a, b) for a, b in zip(table["total_return_pct"], table["paper_total_return_pct"])]
    save_table("exp7_vm_sweep", table)
    save_bar("exp7_vm_sharpe", list(table.index), list(table["sharpe"]), "Sharpe ratio vs Volatility Multiplier",
             "VM", "Sharpe ratio", list(table["paper_sharpe"]))
    save_bar("exp7_vm_total_return", list(table.index), list(table["total_return_pct"]),
             "Total return vs Volatility Multiplier", "VM", "Total return (%)", list(table["paper_total_return_pct"]))
    print(table.round(2))


if __name__ == "__main__":
    main()
