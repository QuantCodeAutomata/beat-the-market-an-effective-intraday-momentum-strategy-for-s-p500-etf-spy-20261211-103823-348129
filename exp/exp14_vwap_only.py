"""Experiment 14: stop-rule variants over the extended sample, May 2007 - Dec 2024 (FAQ Q22)."""

import pandas as pd

from src import config, reference
from src.metrics import performance_stats
from src.pipeline import load_inputs
from src.report import save_table, verdict
from src.strategy import run_backtest

CONFIGS = {"opposite_band_fixed": ("opposite_band", "fixed"), "band_vwap_fixed": ("band_vwap", "fixed"),
           "band_vwap_dynamic": ("band_vwap", "dynamic"), "vwap_only_dynamic": ("vwap_only", "dynamic")}


def main() -> None:
    inputs, _ = load_inputs(end=config.SAMPLE_END_EXTENDED)
    rows = {}
    for name, (stop, sizing) in CONFIGS.items():
        res = run_backtest(inputs, stop_mode=stop, sizing=sizing)
        st = performance_stats(res.daily["ret"])
        ref = reference.Q22[name]
        rows[name] = {"total_return_pct": st["total_return"] * 100, "irr": st["irr"], "volatility": st["volatility"],
                      "sharpe": st["sharpe"], "hit_ratio": st["hit_ratio"], "max_drawdown": st["max_drawdown"],
                      "n_trades": int(res.daily["n_fills"].sum()), "paper_total_return_pct": ref[0],
                      "paper_irr": ref[1], "paper_vol": ref[2], "paper_sharpe": ref[3], "paper_hit": ref[4],
                      "paper_mdd": ref[5], "paper_n_trades": reference.Q22_TRADES.get(name)}
    table = pd.DataFrame(rows).T
    table["verdict_sharpe"] = [verdict(a, b) for a, b in zip(table["sharpe"], table["paper_sharpe"])]
    save_table("exp14_stop_variants", table)
    print(table.round(3).T)


if __name__ == "__main__":
    main()
