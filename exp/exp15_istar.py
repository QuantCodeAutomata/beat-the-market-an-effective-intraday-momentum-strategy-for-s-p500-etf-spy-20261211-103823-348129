"""Experiment 15: flat slippage vs I-Star market impact for the final strategy (FAQ Q15)."""

import pandas as pd

from src import config, reference
from src.metrics import market_regression, performance_stats
from src.analysis import istar_slippage_fn
from src.pipeline import load_inputs
from src.report import save_table
from src.strategy import run_backtest


def main() -> None:
    inputs, panel = load_inputs()
    bh = pd.Series(inputs.day_close, inputs.dates).pct_change()
    rows = {}
    runs = {"flat_0.001": None, "istar_annual_decimal": istar_slippage_fn(inputs, panel, "annual_decimal"),
            "istar_daily_decimal": istar_slippage_fn(inputs, panel, "daily_decimal"),
            "istar_annual_percent": istar_slippage_fn(inputs, panel, "annual_percent")}
    for name, fn in runs.items():
        res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic", slippage_fn=fn)
        st = performance_stats(res.daily["ret"])
        reg = market_regression(res.daily["ret"], bh)
        cost_per_share = float(res.trades["costs"].sum() / (2 * res.trades["shares"].sum()))
        rows[name] = {"total_return_pct": st["total_return"] * 100, "irr": st["irr"], "sharpe": st["sharpe"],
                      "alpha_annualized": reg["alpha_annualized"], "alpha_p": reg["alpha_p"],
                      "avg_total_cost_per_share_per_fill": cost_per_share}
    table = pd.DataFrame(rows).T
    table["paper_sharpe"] = [reference.ISTAR["sharpe_flat"]] + [reference.ISTAR["sharpe_istar"]] * (len(table) - 1)
    save_table("exp15_istar", table)
    print(table.round(4))


if __name__ == "__main__":
    main()
