"""Experiment 5: final strategy PnL conditional on eight daily patterns (paper Section 4.2, Table 5)."""

import pandas as pd

from src import reference
from src.analysis import daily_patterns, pattern_table
from src.pipeline import load_inputs
from src.report import save_table, verdict
from src.strategy import run_backtest


def main() -> None:
    inputs, panel = load_inputs()
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
    patterns = daily_patterns(panel)
    out = {}
    for lag in (1, 0):
        table = pattern_table(res.daily["ret"], patterns, res.daily["n_trades"], lag=lag)
        ref = pd.DataFrame(reference.PATTERNS, index=["paper_n", "paper_mean_bps", "paper_t", "paper_hit", "paper_sharpe"]).T
        table = table.join(ref)
        table["verdict_mean_bps"] = [verdict(a, b) for a, b in zip(table["mean_bps"], table["paper_mean_bps"])]
        save_table(f"exp5_patterns_lag{lag}", table)
        out[lag] = table
        print(f"pattern on day d, PnL on day d+{lag}\n", table.round(2))


if __name__ == "__main__":
    main()
