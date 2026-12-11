"""Experiment 17: the final strategy on other ETFs and liquid stocks, 2018 - Aug 2024 (FAQ Q12)."""

import pandas as pd

from src import config
from src.metrics import performance_stats
from src.pipeline import load_inputs
from src.report import save_table
from src.strategy import run_backtest


def main() -> None:
    rets, rows = {}, {}
    for ticker in config.CROSS_ASSET_TICKERS:
        inputs, _ = load_inputs(ticker, config.CROSS_ASSET_START, config.CROSS_ASSET_END, config.CROSS_ASSET_END)
        res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
        rets[ticker] = res.daily["ret"]
        rows[ticker] = {**performance_stats(res.daily["ret"]), "first_traded_day": str(res.daily.index[0].date()),
                        "n_fills": int(res.daily["n_fills"].sum())}
    panel = pd.DataFrame(rets)
    # equal-weight portfolio, daily rebalanced; days before an instrument's first tradable day carry weight on the others
    port = panel.mean(axis=1, skipna=True)
    rows["equal_weight_portfolio"] = {**performance_stats(port), "first_traded_day": str(port.index[0].date()),
                                      "n_fills": int(sum(rows[t]["n_fills"] for t in rets))}
    table = pd.DataFrame(rows).T
    save_table("exp17_cross_asset", table)
    print(table[["total_return", "irr", "volatility", "sharpe", "max_drawdown", "first_traded_day"]].round(3))


if __name__ == "__main__":
    main()
