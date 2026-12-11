"""Experiment 2: current band + VWAP trailing stop, 100% fixed sizing (paper Table 2, Section 3)."""

from exp.exp1_base import flat
from src import reference
from src.analysis import case_study, summarize
from src.pipeline import load_inputs
from src.report import compare_table, save_json, save_table
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs()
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
    print(table, "\n", cases)


if __name__ == "__main__":
    main()
