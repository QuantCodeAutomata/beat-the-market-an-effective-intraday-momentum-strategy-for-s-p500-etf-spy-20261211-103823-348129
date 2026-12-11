# Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)

Paper: Carlo Zarattini, Andrew Aziz, Andrea Barbon, *Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)*, Swiss Finance Institute Research Paper 24-97 (2024).

The repository replicates the paper's intraday momentum strategy on SPY: a time-of-day dependent Noise Area built from the 14-day average absolute move from the open (gap-adjusted), semi-hourly entries outside the area, exits at the opposite band or at a trailing stop at the current band combined with VWAP, forced close at 16:00, and volatility-targeted sizing (2% target, 4x cap). It covers the base, VWAP and final models (Tables 1–4), the further investigations of Section 4 (VIX regimes, daily patterns, weekday effect, Volatility Multiplier, RSI/gamma, commissions) and the FAQ analyses (lookback, long/short legs, short-trade regimes, worst quarters, VWAP-only stop, I-Star impact, time-of-day profile, cross-asset runs).

Findings, deviations and non-reproduced items are in `results/RESULTS.md`.

## Layout

- `src/` – strategy engine, panel construction, metrics, analyses, parameters (`src/config.py`).
- `data/data_loader.py` – the only market-data loader (QuantX Dataloader REST API; VIX as documented in `results/RESULTS.md`). Downloads are cached outside version control.
- `exp/` – one script per experiment, run from the repository root.
- `tests/` – pytest suite (`market_data` tests need API keys and are skipped without them).
- `results/` – aggregate metric tables, static plots and `RESULTS.md`.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in DATALOADER_API_KEY and MASSIVE_API_KEY
```

## Run

```bash
python -m pytest -m "not market_data"     # tests on synthetic inputs
python -m pytest                          # adds tests on a reduced real SPY slice
python -m exp.exp1_base                   # Experiment 1; likewise exp2_vwap, exp3_final, exp4_vix,
                                          # exp5_patterns, exp6_weekday, exp7_vm, exp8_rsi, exp9_costs,
                                          # exp10_lookback, exp11_legs, exp12_shorts, exp13_quarters,
                                          # exp14_vwap_only, exp15_istar, exp16_seasonality,
                                          # exp17_cross_asset
bash reproduce.sh                         # tests and all experiments
```

All experiments use the paper's full configuration (SPY one-minute bars, May 2007 – April 2024; December 2024 for the FAQ extended-sample runs). Experiments overwrite the files in `results/`.
