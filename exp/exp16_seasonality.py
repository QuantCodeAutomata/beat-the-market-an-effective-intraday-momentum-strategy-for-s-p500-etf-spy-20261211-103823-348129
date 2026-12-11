"""Experiment 16: intraday time-of-day profile of the trend strategy (FAQ Q18)."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from src import reference
from src.analysis import seasonality_profile
from src.pipeline import load_inputs
from src.report import RESULTS_DIR, save_table
from src.strategy import run_backtest


def main() -> None:
    inputs, panel = load_inputs()
    res = run_backtest(inputs, stop_mode="band_vwap", sizing="dynamic")
    prof = seasonality_profile(inputs, panel, res)
    prof["paper_avg_return_pct"] = [reference.SEASONALITY.get(t) for t in prof.index]
    save_table("exp16_seasonality", prof)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(prof.index, prof["avg_return_pct_all_days"], marker="o", label="all sessions, % of position notional")
    ax.plot(prof.index, prof["avg_return_pct_of_aum_all_days"], marker="s", label="all sessions, % of AUM (leveraged)")
    ax.plot(prof.index, prof["paper_avg_return_pct"], "ro", label="paper (Q18)")
    ax.axvspan("12:30", "14:00", color="grey", alpha=0.2)
    ax.set_xticks(range(0, len(prof), 2), list(prof.index[::2]), rotation=45)
    ax.set_title("Average cumulative return of trend positions by time of day")
    ax.set_xlabel("Time of day (ET)")
    ax.set_ylabel("Average return (%)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "exp16_seasonality.png", dpi=130)
    print(prof.round(3))


if __name__ == "__main__":
    main()
