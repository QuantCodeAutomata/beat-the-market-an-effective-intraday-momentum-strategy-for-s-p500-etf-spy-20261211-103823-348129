"""Experiment 1: base Noise Area strategy (opposite-band stop, 100% fixed sizing), paper Table 1 and Section 3."""

from src import reference
from src.analysis import case_study, summarize
from src.pipeline import load_inputs
from src.report import compare_table, save_json, save_table
from src.strategy import run_backtest


def flat(summary: dict) -> dict:
    """Flatten summarize() output into one metric dict."""
    out = dict(summary["strategy"])
    out.update({k: summary["trades"][k] for k in ("n_trades", "trades_per_day", "trade_hit_ratio",
                                                   "avg_pnl_per_share", "worst_trade", "best_trade")})
    out["alpha_annualized"] = summary["regression"]["alpha_annualized"]
    out["beta"] = summary["regression"]["beta"]
    return out


def main() -> None:
    inputs, _ = load_inputs()
    res = run_backtest(inputs, stop_mode="opposite_band", sizing="fixed")
    summary = summarize(res, inputs)
    cases = {f"case_study_{d}": case_study(inputs, res, d) for d in ("2022-01-20", "2022-01-31", "2022-04-29")}
    save_json("exp1_base", {**summary, **cases})
    table = compare_table(flat(summary), reference.BASE)
    bench = compare_table(summary["buy_and_hold"], reference.BUY_AND_HOLD)
    save_table("exp1_base_vs_paper", table)
    save_table("exp1_buy_and_hold_vs_paper", bench)
    print(table, "\n", bench, "\n", summary["trades"], "\n", cases)


if __name__ == "__main__":
    main()
