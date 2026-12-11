"""Experiment 11: long-only, short-only and combined variants of the final strategy (FAQ Q5)."""

import pandas as pd

from src.metrics import performance_stats
from src.pipeline import load_inputs
from src.report import save_json, save_table
from src.strategy import run_backtest

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from src.report import RESULTS_DIR  # noqa: E402


def main() -> None:
    inputs, _ = load_inputs()
    runs = {d: run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic", direction=d).daily["ret"]
            for d in ("long_only", "short_only", "both")}
    table = pd.DataFrame({d: performance_stats(r) for d, r in runs.items()}).T
    corr = float(runs["long_only"].corr(runs["short_only"]))
    save_table("exp11_legs", table)
    save_json("exp11_legs_extra", {"corr_long_short_daily": corr})
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for d, r in runs.items():
        ax.plot((1 + r).cumprod(), label=d)
    ax.set_yscale("log")
    ax.set_title("Equity curves of the long-only, short-only and combined strategy (log scale)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Growth of 1 USD")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "exp11_legs_equity.png", dpi=130)
    print(table.round(3), corr)


if __name__ == "__main__":
    main()
