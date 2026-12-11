"""Experiment 10: Noise Area lookback sweep of the final strategy (FAQ Q6)."""

import pandas as pd

from src import config, reference
from src.metrics import performance_stats
from src.pipeline import load_inputs
from src.report import save_table, verdict
from src.strategy import run_backtest


def main() -> None:
    frames = {}
    for label, end in (("main", config.SAMPLE_END_MAIN), ("extended", config.SAMPLE_END_EXTENDED)):
        inputs, _ = load_inputs(end=end)
        rows = {}
        for lb in config.LOOKBACK_GRID:
            st = performance_stats(run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic", lookback=lb).daily["ret"])
            ref = reference.LOOKBACK[lb]
            rows[lb] = {"total_return_pct": st["total_return"] * 100, "irr": st["irr"], "volatility": st["volatility"],
                        "sharpe": st["sharpe"], "max_drawdown": st["max_drawdown"],
                        "paper_total_return_pct": ref[0], "paper_irr": ref[1], "paper_vol": ref[2],
                        "paper_sharpe": ref[3], "paper_mdd": ref[4]}
        table = pd.DataFrame(rows).T
        table["verdict_sharpe"] = [verdict(a, b) for a, b in zip(table["sharpe"], table["paper_sharpe"])]
        save_table(f"exp10_lookback_{label}", table)
        frames[label] = table
        print(label, "\n", table.round(3))


if __name__ == "__main__":
    main()
