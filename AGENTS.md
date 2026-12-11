# Guide for coding agents

Implements the paper *Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)* (Zarattini, Aziz, Barbon, SFI Research Paper 24-97, 2024) on SPY one-minute bars.

## Layout
- `src/config.py` – all parameters as module-level variables (comment: meaning, unit, paper source). `src/strategy.py` – Noise Area, checkpoint simulation (`run_backtest`, `prepare_inputs`); `src/panel.py` – minute-bar panel, VWAP; `src/pipeline.py` – `load_inputs`; `src/analysis.py`, `src/metrics.py`, `src/reference.py` (paper values), `src/report.py` (writers for `results/`).
- `data/data_loader.py` – the only place market data is loaded (QuantX Dataloader). Unit tests build synthetic inputs in `tests/`.
- `exp/exp<N>_*.py` – experiments, run as `python -m exp.<name>` from the repository root.
- `results/` – aggregate tables, static `.png` plots, `RESULTS.md`.

## Commands
- Setup: `pip install -r requirements.txt`; put `DATALOADER_API_KEY` and `MASSIVE_API_KEY` in an uncommitted `.env` (template: `.env.example`).
- Tests: `python -m pytest -m "not market_data"` (offline); `python -m pytest` (adds real-data tests, skipped without keys).
- Experiments: `bash reproduce.sh` or one `python -m exp.<name>`; they run the paper's full configuration and overwrite the files in `results/`. After a rerun, check the numbers and verdicts in `results/RESULTS.md` against the new files and update them by hand.

## Conventions
- Parameters only in `src/config.py`; data only through `data/`; no sys.path edits.
- Never commit downloaded data, caches or date-indexed series (prices, returns, equity curves, signals); `results/` holds only aggregate tables and static images.
- API keys only in the environment / `.env`.
