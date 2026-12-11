"""Experiment 13: strategy returns in the worst S&P 500 quarters and the quarterly scatter (FAQ Q7-Q8)."""

import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from src import reference
from src.analysis import quarterly_returns
from src.pipeline import load_inputs
from src.report import RESULTS_DIR, save_json, save_table
from src.strategy import run_backtest


def main() -> None:
    inputs, _ = load_inputs()
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
    strat = quarterly_returns(res.daily["ret"])
    spy_close = pd.Series(inputs.day_close, inputs.dates)
    mkt = (1 + spy_close.pct_change().loc[res.daily.index]).groupby(res.daily.index.to_period("Q")).prod() - 1
    both = pd.DataFrame({"sp500_pct": mkt * 100, "strategy_pct": strat * 100})
    worst = both.nsmallest(10, "sp500_pct").copy()
    worst["paper_sp500_pct"] = [reference.WORST_QUARTERS.get(f"{p.year}Q{p.quarter}", (float("nan"),) * 2)[0] for p in worst.index]
    worst["paper_strategy_pct"] = [reference.WORST_QUARTERS.get(f"{p.year}Q{p.quarter}", (float("nan"),) * 2)[1] for p in worst.index]
    worst.index = pd.RangeIndex(1, len(worst) + 1, name="rank_by_sp500_return")
    save_table("exp13_worst_quarters", worst)
    neg = both[both["sp500_pct"] < 0]
    save_json("exp13_summary", {"n_quarters": len(both), "n_sp500_negative": len(neg),
                                "n_negative_with_positive_strategy": int((neg["strategy_pct"] > 0).sum()),
                                "worst10_all_positive": bool((worst["strategy_pct"] > 0).all()),
                                "corr_quarterly": float(both["sp500_pct"].corr(both["strategy_pct"])),
                                "corr_quarterly_negative_market": float(neg["sp500_pct"].corr(neg["strategy_pct"]))})
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(both["sp500_pct"], both["strategy_pct"], s=18)
    ax.axhline(0, color="k", lw=0.5)
    ax.axvline(0, color="k", lw=0.5)
    ax.set_title("Quarterly returns: strategy vs S&P 500 (SPY)")
    ax.set_xlabel("SPY quarterly return (%)")
    ax.set_ylabel("Strategy quarterly return (%)")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "exp13_quarterly_scatter.png", dpi=130)
    print(worst.round(1))


if __name__ == "__main__":
    main()
