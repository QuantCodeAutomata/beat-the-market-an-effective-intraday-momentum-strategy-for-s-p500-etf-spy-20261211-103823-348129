"""Experiment 2: current band + VWAP trailing stop, 100% fixed sizing (paper Table 2, Section 3)."""

from exp.exp1_base import flat
from src import reference
from src.analysis import case_study, summarize
import pandas as pd

from src.pipeline import load_inputs
from src.report import compare_table, save_json, save_table
from src.strategy import prepare_inputs, run_backtest


def sensitivity(panel) -> pd.DataFrame:
    """VWAP price (typical vs close) and same-checkpoint re-entry after a stop-out."""
    rows = {}
    for vwap_price in ("typical", "close"):
        inp = prepare_inputs(panel, vwap_price)
        for reenter in (True, False):
            res = run_backtest(inp, stop_mode="band_vwap", sizing="fixed", reenter_same_checkpoint=reenter)
            s = summarize(res, inp)
            case = case_study(inp, res, "2022-01-20")
            rows[f"vwap_{vwap_price}_reenter_{reenter}"] = {
                **{k: s["strategy"][k] for k in ("total_return", "sharpe", "skewness", "max_drawdown")},
                "n_fills": 2 * len(res.trades), "case_20Jan2022_return": case["day_return"],
                "case_20Jan2022_first_exit": case["trade1"]["exit_time"]}
    return pd.DataFrame(rows).T


def main() -> None:
    inputs, panel = load_inputs()
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="fixed")
    summary = summarize(res, inputs)
    cases = {
        "case_20Jan2022_opposite_band": case_study(inputs, run_backtest(inputs, stop_mode="opposite_band", sizing="fixed"), "2022-01-20"),
        "case_20Jan2022_band_only": case_study(inputs, run_backtest(inputs, stop_mode="band_only", sizing="fixed"), "2022-01-20"),
        "case_20Jan2022_band_vwap": case_study(inputs, res, "2022-01-20"),
    }
    save_json("exp2_vwap_fixed", {**summary, **cases})
    table = compare_table(flat(summary), reference.VWAP_FIXED)
    save_table("exp2_vwap_fixed_vs_paper", table)
    sens = sensitivity(panel)
    save_table("exp2_vwap_sensitivity", sens)
    print(table, "\n", cases, "\n", sens)


if __name__ == "__main__":
    main()
