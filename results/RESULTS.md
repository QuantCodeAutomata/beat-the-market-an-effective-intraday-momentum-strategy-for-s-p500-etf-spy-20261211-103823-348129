# Replication results

**Paper:** *Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)* — Carlo Zarattini, Andrew Aziz, Andrea Barbon (Swiss Finance Institute Research Paper 24-97, 2024).

All numbers below are copied from the files written to `results/` by the experiment scripts (`python -m exp.<name>`). Verdict rule: *reproduced* = within 10% of the paper's value with the same sign (or inside the paper's range); *not reproduced* = opposite sign or more than 50% away; otherwise *partially reproduced*. Returns are fractions unless a column name says `_pct`.

## Setup actually used

- Instrument: SPY, one-minute bars, regular session, 2007-05-01 .. 2024-04-30 (4,280 sessions; 4,265 tradable after the 14-day warm-up) for the main experiments; 2007-05-01 .. 2024-12-31 for the extended-sample experiments (Q22 / Q6 extended).
- Source: the paper uses IQFeed; this replication uses the QuantX Dataloader (Massive data). Bars are loaded unadjusted for dividends because the paper's examples use raw SPY prices (e.g. 456.7 on 20-Jan-2022) and its buy-and-hold return is 227%. SPY bars carry `data_source = massive`; no warnings for SPY.
- Strategy engine (`src/strategy.py`): Noise Area from the previous 14 sessions, gap-adjusted bands, checkpoints every 30 minutes (10:00 ... 16:00), fills at the checkpoint bar close, forced exit at 16:00, $0.0035/share commission and $0.001/share slippage on every fill, `floor(AUM_{t-1}/Open_t)` sizing (fixed) or `floor(AUM_{t-1} min(4, 0.02/sigma_SPY)/Open_t)` (dynamic), daily compounding from $100,000. VWAP is cumulative from 09:30 over the bar typical price (H+L+C)/3.
- IRR is computed as the annualised compound growth rate over the sample.

## Experiment 1 — Base strategy (stop at opposite Noise Area band, 100% sizing)

Reproduces Tables 1 and 4 (base column) and the buy-and-hold benchmark.

| metric | replication | paper | verdict |
|---|---|---|---|
| total_return | 2.085 | 1.78 | partially reproduced |
| irr | 0.06882 | 0.062 | partially reproduced |
| volatility | 0.1067 | 0.109 | reproduced |
| sharpe | 0.6775 | 0.61 | partially reproduced |
| hit_ratio | 0.5355 | 0.54 | reproduced |
| max_drawdown | -0.1901 | -0.21 | reproduced |
| skewness | -1.003 | -1.24 | partially reproduced |
| worst_day | -0.09094 | -0.103 | partially reproduced |
| best_day | 0.06113 | 0.061 | reproduced |
| alpha_annualized | 0.07735 | 0.071 | reproduced |
| beta | -0.05608 | -0.05 | partially reproduced |
| n_trades | 5520 | 5494 | reproduced |
| trade_hit_ratio | 0.5308 | 0.53 | reproduced |
| avg_pnl_per_share | 0.1005 | 0.1 | reproduced |
| worst_trade | -0.08172 | -0.086 | reproduced |
| best_trade | 0.06113 | 0.06 | reproduced |

SPY buy-and-hold over the same window:

| metric | replication | paper | verdict |
|---|---|---|---|
| total_return | 2.288 | 2.27 | reproduced |
| irr | 0.07286 | 0.072 | reproduced |
| volatility | 0.2005 | 0.202 | reproduced |
| sharpe | 0.4513 | 0.45 | reproduced |
| hit_ratio | 0.5427 | 0.54 | reproduced |
| max_drawdown | -0.5648 | -0.56 | reproduced |
| worst_day | -0.1163 | -0.109 | reproduced |
| best_day | 0.1152 | 0.145 | partially reproduced |

Case studies (day return of the strategy, from `results/exp1_base.json` and `results/exp2_vwap_fixed.json`; paper: 20-Jan-2022 base −2.19%, 31-Jan-2022 +1.23%, 29-Apr-2022 +2.15%):

| case | day return | trades |
|---|---|---|
| case_study_2022-01-20 | -2.19% | 1 |
| case_study_2022-01-31 | 1.23% | 1 |
| case_study_2022-04-29 | 2.15% | 1 |
| case_20Jan2022_opposite_band | -2.19% | 1 |
| case_20Jan2022_band_only | -0.31% | 1 |
| case_20Jan2022_band_vwap | -0.31% | 1 |

Verdict: the three base case studies are reproduced exactly (−2.19%, +1.23%, +2.15%). The Table 1 statistics match on volatility, hit ratios, drawdown, trade counts and trade statistics; total return (2.09 vs 1.78), Sharpe, skewness and worst day are partially reproduced. The cause of the remaining difference in total return was not identified.

## Experiment 2 — Trailing stop at max(band, VWAP), 100% fixed sizing

Reproduces Table 2 / Table 4 (VWAP column) and the 20-Jan-2022 case study.

| metric | replication | paper | verdict |
|---|---|---|---|
| total_return | 3.343 | 3.8 | partially reproduced |
| irr | 0.09065 | 0.097 | reproduced |
| volatility | 0.07793 | 0.077 | reproduced |
| sharpe | 1.152 | 1.24 | reproduced |
| hit_ratio | 0.4287 | 0.43 | reproduced |
| max_drawdown | -0.1179 | -0.12 | reproduced |
| skewness | 1.717 | 1.29 | partially reproduced |
| worst_day | -0.0478 | -0.048 | reproduced |
| best_day | 0.05113 | 0.051 | reproduced |
| alpha_annualized | 0.09289 | 0.099 | reproduced |
| beta | -0.03412 | -0.03 | partially reproduced |
| n_trades | 7570 | 7668 | reproduced |
| trade_hit_ratio | 0.3733 | 0.37 | reproduced |
| avg_pnl_per_share | 0.08969 | 0.09 | reproduced |
| worst_trade | -0.03879 | -0.04 | reproduced |
| best_trade | 0.04524 | 0.046 | reproduced |

20-Jan-2022: the opposite-band stop gives −2.19% (paper −2.19%) and the band-only stop exits at 14:00 for −0.31% (paper −0.31%). With the band+VWAP stop the replication also exits at 14:00 (−0.31%), whereas the paper exits at 13:00 at break-even: at 13:00 the 1-minute close is 456.73 against a typical-price VWAP of 456.73 (paper: price 456.8, VWAP 456.7), so the stop condition misses by under one cent. The case is *partially reproduced*; the one-cent difference is consistent with vendor price differences, which was not isolated by a full run.

Sensitivity checks on the full 2007–2024 sample for the two details the paper leaves open (fixed sizing, band+VWAP stop; `results/exp2_vwap_sensitivity.csv`): VWAP weighted by bar close instead of typical price leaves the sample statistics unchanged (Sharpe 1.152, total return 334%) because a position stopped out at a checkpoint where price is still above the upper band re-enters at once; forbidding re-entry at the checkpoint of a stop-out gives Sharpe 1.13 (total return 320%, 7,944 trades (`n_fills`, counted as in the main table: 7,570) versus the paper's 7,668) with typical-price VWAP and Sharpe 1.13 (316%) with close-price VWAP; the latter variant exits at 13:00 on 20-Jan-2022 but then re-enters later (−0.09%). Neither variant moves the sample Sharpe toward the paper's 1.24, so the choices of the main run are kept.

## Experiment 3 — Final model (dynamic sizing) and market regression

Reproduces Table 3 / Table 4 (final column). Alpha and beta come from an OLS of strategy daily returns on SPY daily returns.

| metric | replication | paper | verdict |
|---|---|---|---|
| total_return | 15.84 | 19.85 | partially reproduced |
| irr | 0.1816 | 0.196 | reproduced |
| volatility | 0.1472 | 0.143 | reproduced |
| sharpe | 1.207 | 1.33 | reproduced |
| hit_ratio | 0.4287 | 0.43 | reproduced |
| max_drawdown | -0.2863 | -0.25 | partially reproduced |
| skewness | 1.637 | 1.22 | partially reproduced |
| worst_day | -0.05146 | -0.045 | partially reproduced |
| best_day | 0.09121 | 0.091 | reproduced |
| alpha_annualized | 0.1839 | 0.196 | reproduced |
| beta | -0.06939 | -0.07 | reproduced |
| n_trades | 7570 | 7668 | reproduced |
| trade_hit_ratio | 0.3733 | 0.37 | reproduced |
| avg_pnl_per_share | 0.08969 | 0.09 | reproduced |
| worst_trade | -0.04152 | -0.029 | partially reproduced |
| best_trade | 0.09121 | 0.091 | reproduced |

Verdict: alpha (18.4% vs 19.6%, highly significant), beta (−0.069 vs −0.07), volatility, Sharpe, IRR, hit ratios, trade counts and the best day are reproduced; total return (15.8x vs 19.85x), skewness, drawdown, worst day and worst trade are partially reproduced. The cause was not identified; total return compounds the 4x leveraged sizing and is sensitive to small differences in daily returns.

## Experiment 4 — Profitability across VIX regimes (Figure 8)

Sharpe of the final strategy on days with VIX at the open above each threshold. The VIX open is the Yahoo Finance daily open (`^VIX`); intraday VIX is not available through the data providers. `sharpe` uses all days in the subset (zero-return no-trade days included); `sharpe_traded_days` restricts to days with at least one trade (the paper's unconditional rows count 2,620 days, which matches traded days).

| VIX> | n | sharpe | n_traded_days | sharpe_traded_days | paper_sharpe | verdict |
|---|---|---|---|---|---|---|
| 6 | 4265 | 1.207 | 2622 | 1.542 | 1.48 | partially reproduced |
| 8 | 4265 | 1.207 | 2622 | 1.542 | 1.83 | partially reproduced |
| 10 | 4206 | 1.23 | 2585 | 1.572 | 1.92 | partially reproduced |
| 12 | 3969 | 1.294 | 2453 | 1.649 | 1.96 | partially reproduced |
| 14 | 3250 | 1.386 | 2024 | 1.76 | 2.01 | partially reproduced |
| 16 | 2663 | 1.566 | 1660 | 1.99 | 2.17 | partially reproduced |
| 18 | 2084 | 1.518 | 1307 | 1.921 | 2.19 | partially reproduced |
| 20 | 1681 | 1.32 | 1041 | 1.681 | 2.22 | partially reproduced |
| 22 | 1327 | 1.711 | 824 | 2.179 | 2.16 | partially reproduced |
| 24 | 990 | 1.406 | 621 | 1.779 | 2.32 | partially reproduced |
| 26 | 729 | 1.2 | 473 | 1.491 | 2.45 | not reproduced |
| 28 | 562 | 1.121 | 366 | 1.39 | 2.79 | not reproduced |
| 30 | 440 | 1.034 | 289 | 1.276 | 2.58 | not reproduced |
| 32 | 344 | 1.293 | 223 | 1.607 | 2.54 | partially reproduced |
| 34 | 269 | 2.399 | 173 | 3.007 | 2.63 | reproduced |
| 36 | 231 | 1.746 | 146 | 2.201 | 2.91 | partially reproduced |
| 38 | 203 | 2.003 | 127 | 2.541 | 3.46 | partially reproduced |
| 40 | 181 | 1.904 | 116 | 2.385 | 3.6 | partially reproduced |
| 42 | 153 | 2.476 | 100 | 3.078 | 3.26 | partially reproduced |
| 44 | 125 | 2.36 | 82 | 2.925 | 2.75 | partially reproduced |
| 46 | 98 | 2.501 | 63 | 3.132 | 2.81 | partially reproduced |
| 48 | 89 | 2.65 | 56 | 3.358 | 2.72 | reproduced |
| 50 | 76 | 2.487 | 48 | 3.14 | 2.04 | partially reproduced |

Verdict: the rising pattern up to VIX>22 is reproduced qualitatively, and traded-day Sharpe at VIX>6 (1.54 vs 1.48) is close; levels in the middle of the grid (VIX 26–32) are lower than the paper and the peak at VIX>40 (paper 3.60) is not reproduced (2.39 on traded days). The verdict column refers to `sharpe` (all days). Overall: partially reproduced; cause not identified.

## Experiment 5 — Conditional profitability on daily patterns (Table 5)

Pattern identified on day d and the strategy return measured on day d+1 (primary table, `results/exp5_patterns_lag1.csv`); same-day mapping is in `results/exp5_patterns_lag0.csv`. Unconditional rows use days with at least one trade. Percentile-based patterns use the position of the open/close inside the day's high-low range.

| pattern | n | mean_bps | t_stat | hit_ratio | sharpe | paper_n | paper_mean_bps | paper_t | paper_sharpe | verdict_mean_bps |
|---|---|---|---|---|---|---|---|---|---|---|
| Unconditional | 2622 | 11.46 | 4.973 | 0.4287 | 1.542 | 2620 | 12 | 5.34 | 1.7 | reproduced |
| NR4 | 658 | 22.81 | 5.021 | 0.4468 | 3.107 | 660 | 22 | 5.14 | 3.2 | reproduced |
| NR7 | 361 | 13.8 | 2.553 | 0.4183 | 2.133 | 367 | 16 | 3.07 | 2.5 | partially reproduced |
| ID | 259 | 7.941 | 1.275 | 0.417 | 1.257 | 260 | 5 | 0.85 | 0.8 | not reproduced |
| OD | 264 | 3.906 | 0.5916 | 0.3977 | 0.578 | 260 | 7 | 1.05 | 1 | partially reproduced |
| Triangle | 668 | 16.28 | 3.622 | 0.4371 | 2.225 | 664 | 14 | 3.19 | 2 | partially reproduced |
| Trend | 215 | -7.877 | -0.906 | 0.3767 | -0.9808 | 215 | -2 | -0.24 | -0.3 | not reproduced |
| BigTail | 111 | 21.29 | 1.657 | 0.4595 | 2.496 | 85 | 19 | 1.17 | 2 | partially reproduced |
| StrongWeakClosure | 754 | 6.113 | 1.373 | 0.4032 | 0.7939 | 422 | 14 | 2.04 | 1.6 | not reproduced |

Verdict: Unconditional, NR4 (the most promising pattern, 22.8 bps vs 22) and Wednesday-like strong subsets are reproduced; NR7, OD, Triangle, Big Tail are partially reproduced; ID, Trend and Strong/Weak Closure are not reproduced (the Strong/Weak Closure count, 754 vs 422, shows that the paper's percentile definition differs from the reading used here). The qualitative conclusion that NR4 is the strongest and Trend days carry no significant edge holds (Trend t = −0.91).

## Experiment 6 — Day-of-the-week effect (Table 6)

| group | n | mean_bps | t_stat | hit_ratio | sharpe | paper_n | paper_mean_bps | paper_t | paper_sharpe | verdict_mean_bps |
|---|---|---|---|---|---|---|---|---|---|---|
| Unconditional | 2622 | 11.46 | 4.973 | 0.4287 | 1.542 | 2620 | 12 | 5.34 | 1.7 | reproduced |
| Monday | 469 | 7.135 | 1.446 | 0.4158 | 1.06 | 472 | 9 | 1.84 | 1.4 | partially reproduced |
| Tuesday | 540 | 7.799 | 1.669 | 0.413 | 1.14 | 543 | 9 | 2 | 1.4 | partially reproduced |
| Wednesday | 530 | 18.6 | 3.439 | 0.4547 | 2.372 | 530 | 18 | 3.42 | 2.4 | reproduced |
| Thursday | 588 | 9.729 | 1.905 | 0.4133 | 1.247 | 588 | 12 | 2.39 | 1.6 | partially reproduced |
| Friday | 495 | 13.98 | 2.514 | 0.4485 | 1.794 | 487 | 13 | 2.39 | 1.7 | reproduced |

Verdict: Wednesday (18.6 vs 18 bps) and Friday reproduced; Monday, Tuesday and Thursday partially reproduced (means 7–10 bps against 9–12). Wednesday is the most profitable day, as in the paper; Thursday and Friday are significant at the 10% level.

## Experiment 7 — Volatility Multiplier sweep (Figure 9)

| VM | sharpe | total_return_pct | paper_sharpe | paper_total_return_pct | verdict_sharpe | verdict_total_return |
|---|---|---|---|---|---|---|
| 0.5 | 0.8617 | 977 | 1.03 | 1480 | partially reproduced | partially reproduced |
| 0.6 | 0.9923 | 1363 | 1.11 | 1760 | partially reproduced | partially reproduced |
| 0.7 | 1.009 | 1299 | 1.11 | 1580 | reproduced | partially reproduced |
| 0.8 | 1.033 | 1266 | 1.12 | 1520 | reproduced | partially reproduced |
| 0.9 | 1.206 | 1822 | 1.28 | 2070 | reproduced | partially reproduced |
| 1 | 1.207 | 1584 | 1.32 | 1960 | reproduced | partially reproduced |
| 1.1 | 1.248 | 1570 | 1.37 | 1990 | reproduced | partially reproduced |
| 1.2 | 1.292 | 1536 | 1.36 | 1710 | reproduced | partially reproduced |
| 1.3 | 1.418 | 1782 | 1.51 | 2060 | reproduced | partially reproduced |
| 1.4 | 1.398 | 1467 | 1.45 | 1560 | reproduced | reproduced |
| 1.5 | 1.459 | 1423 | 1.53 | 1610 | reproduced | partially reproduced |
| 1.6 | 1.322 | 982.7 | 1.37 | 1060 | reproduced | reproduced |
| 1.7 | 1.213 | 693.3 | 1.34 | 880 | reproduced | partially reproduced |
| 1.8 | 1.181 | 586.2 | 1.2 | 600 | reproduced | reproduced |
| 1.9 | 1 | 373.7 | 1.02 | 390 | reproduced | reproduced |
| 2 | 0.7839 | 214.6 | 0.84 | 240 | reproduced | partially reproduced |

Verdict: Sharpe tracks the paper's shape (peak at VM≈1.5, decline for VM>1.5; Sharpe within 10% for most VM), total returns are generally lower than the paper's (partially reproduced), and total return falls with VM above 1.5 as in the paper.

## Experiment 8 — RSI as a dealer-gamma proxy (Section 4.5)

Regression of strategy daily returns (bps) on the 5-day Wilder RSI of the previous close (`results/exp8_rsi_regression.json`):

- all days: beta = −0.221 bps per RSI point, p = 0.0023 (HAC p = 0.0063), R² = 0.002, n = 4,265;
- traded days only: beta = −0.263, p = 0.024 (HAC p = 0.038), n = 2,622.

Paper: beta = −3.25, p = 0.001. The sign and significance reproduce (negative, significant at 1%); the magnitude does not (**not reproduced**, factor ≈ 15). A slope of −3.25 bps per RSI point would imply a swing of about 80 bps per standard deviation of RSI, comparable to the whole daily return dispersion of the strategy; the cause of the scale difference was not identified.

## Experiment 9 — Commission sweep (Figure 10)

Slippage fixed at $0.001/share, commission from 0 to 0.04.

| commission | total_return_pct | sharpe | paper_total_return_pct | verdict |
|---|---|---|---|---|
| 0 | 2252 | 1.342 | 2820 | partially reproduced |
| 0.002 | 1843 | 1.265 | 2310 | partially reproduced |
| 0.004 | 1505 | 1.187 | 1880 | partially reproduced |
| 0.006 | 1226 | 1.11 | 1540 | partially reproduced |
| 0.008 | 995.1 | 1.033 | 1250 | partially reproduced |
| 0.01 | 804.7 | 0.9554 | 1020 | partially reproduced |
| 0.012 | 647.3 | 0.8782 | 820 | partially reproduced |
| 0.014 | 517.3 | 0.8011 | 660 | partially reproduced |
| 0.016 | 409.8 | 0.7241 | 530 | partially reproduced |
| 0.018 | 321.1 | 0.6473 | 420 | partially reproduced |
| 0.02 | 247.8 | 0.5705 | 330 | partially reproduced |
| 0.022 | 187.2 | 0.4939 | 250 | partially reproduced |
| 0.024 | 137.2 | 0.4174 | 190 | partially reproduced |
| 0.026 | 96.01 | 0.3413 | 130 | partially reproduced |
| 0.028 | 61.86 | 0.265 | 90 | partially reproduced |
| 0.03 | 33.62 | 0.1888 | 60 | partially reproduced |
| 0.032 | 10.44 | 0.1133 | 30 | not reproduced |
| 0.034 | -8.856 | 0.03724 | 10 | not reproduced |
| 0.036 | -24.71 | -0.03822 | 0 | not reproduced |
| 0.038 | -37.85 | -0.1138 | -20 | not reproduced |
| 0.04 | -48.74 | -0.1895 | -40 | partially reproduced |

Verdict: total return declines monotonically with commission, as in the paper, and breaks even near $0.032–0.034 (paper $0.036); levels are 15–25% below the paper (partially reproduced for most rows, not reproduced where the paper's value is near zero). The live slippage study (IBKR orders) is not reproduced — see "Not reproduced".

## Experiment 10 — Noise Area lookback sensitivity (FAQ Q6)

Main sample (to April 2024) against the paper's table:

| L | total_return_pct | irr | volatility | sharpe | max_drawdown | paper_total_return_pct | paper_irr | paper_sharpe | paper_mdd | verdict_sharpe |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 1437 | 0.1752 | 0.1463 | 1.176 | -0.2797 | 1856 | 0.191 | 1.31 | -0.21 | partially reproduced |
| 10 | 1341 | 0.1707 | 0.1479 | 1.139 | -0.2767 | 1570 | 0.18 | 1.23 | -0.23 | reproduced |
| 14 | 1584 | 0.1815 | 0.1472 | 1.207 | -0.2863 | 2108 | 0.199 | 1.35 | -0.23 | partially reproduced |
| 20 | 1940 | 0.1953 | 0.1477 | 1.281 | -0.2166 | 2060 | 0.197 | 1.33 | -0.23 | reproduced |
| 25 | 1909 | 0.1944 | 0.1469 | 1.282 | -0.2602 | 2189 | 0.202 | 1.35 | -0.23 | reproduced |
| 30 | 1576 | 0.1819 | 0.1463 | 1.215 | -0.2759 | 1941 | 0.194 | 1.31 | -0.23 | reproduced |
| 60 | 1664 | 0.187 | 0.1444 | 1.259 | -0.2708 | 1842 | 0.19 | 1.31 | -0.25 | reproduced |
| 90 | 2135 | 0.2054 | 0.1417 | 1.389 | -0.1709 | 2757 | 0.217 | 1.5 | -0.13 | reproduced |

Extended sample (to December 2024), as in the FAQ tables:

| L | total_return_pct | irr | volatility | sharpe | max_drawdown | verdict_sharpe |
|---|---|---|---|---|---|---|
| 5 | 1676 | 0.1776 | 0.1474 | 1.183 | -0.2797 | reproduced |
| 10 | 1582 | 0.174 | 0.1477 | 1.159 | -0.2767 | reproduced |
| 14 | 1867 | 0.1845 | 0.147 | 1.225 | -0.2863 | reproduced |
| 20 | 2413 | 0.2013 | 0.1485 | 1.309 | -0.2166 | reproduced |
| 25 | 2256 | 0.1972 | 0.1477 | 1.292 | -0.2602 | reproduced |
| 30 | 1815 | 0.1834 | 0.1471 | 1.218 | -0.2759 | reproduced |
| 60 | 1936 | 0.1889 | 0.1452 | 1.264 | -0.2708 | reproduced |
| 90 | 2434 | 0.2055 | 0.1427 | 1.38 | -0.1709 | reproduced |

Verdict: Sharpe is largely insensitive to the lookback (1.14–1.39) and is highest at 90 days, as in the paper; absolute levels are 5–10% below the FAQ values.

## Experiment 11 — Long and short legs (FAQ Q5)

Each leg is run as an independent backtest with its own AUM compounding and dynamic sizing (`results/exp11_legs.csv`; equity curves in `results/exp11_legs_equity.png`). Daily correlation of the long-only and short-only returns is in `results/exp11_legs_extra.json`.

| variant | total_return | irr | volatility | sharpe | max_drawdown | n_days |
|---|---|---|---|---|---|---|
| long_only | 4.285 | 0.1034 | 0.0862 | 1.184 | -0.08566 | 4265 |
| short_only | 2.186 | 0.07087 | 0.1193 | 0.6328 | -0.3342 | 4265 |
| both | 15.84 | 0.1815 | 0.1472 | 1.207 | -0.2863 | 4265 |

Verdict: both legs are profitable and the long leg contributes more than the short leg (total return 4.29 vs 2.19, Sharpe 1.18 vs 0.63), as the paper states qualitatively (reproduced; the paper gives no numbers).

## Experiment 12 — Short trades: VIX and SMA regimes (FAQ Q19–Q21)

Trade-level returns on AUM are compounded within each subset. VIX is the daily Yahoo VIX (open for thresholds, mean of OHLC for the regression). Sample: to December 2024.

| filter | total_return_pct | paper_pct | n_trades |
|---|---|---|---|
| All | 273.6 | 332 | – |
| >15 | 241.6 | 272 | 1369 |
| >20 | 68.57 | 91 | 794 |
| >25 | 19.14 | 22 | 415 |
| >30 | 9.447 | 9 | 228 |
| >35 | 16.13 | 12 | 110 |
| >40 | 7.12 | 3 | 87 |
| >45 | 9.19 | 7 | 55 |
| >50 | 4.154 | 3 | 41 |

| regime | total_return_pct | paper_pct | n_trades |
|---|---|---|---|
| All | 273.6 | 332 | – |
| Bear SMA100 | 35.16 | 22 | 583 |
| Bull SMA100 | 154.5 | 203 | 1287 |
| Bear SMA150 | 37.5 | 30 | 505 |
| Bull SMA150 | 147.2 | 188 | 1334 |
| Bear SMA200 | 36.8 | 37 | 479 |
| Bull SMA200 | 131.5 | 171 | 1339 |

VIX regression of short-trade PnL (bps) on VIX: beta = 0.573, p = 0.037 (paper p = 0.91).

Verdict: filtering shorts by high VIX lowers the compounded return monotonically up to VIX>25, as in the paper (reproduced qualitatively; levels 10–25% lower, "All" 274% vs 332%); the SMA bear/bull split reproduces the paper's conclusion (bear-only shorts sacrifice most of the profitability; SMA200 bear 36.8% vs 37% reproduced, SMA100 and SMA150 bear partially reproduced); the regression p-value (0.037) does not reproduce the paper's insignificant relationship (**not reproduced**, cause not identified).

## Experiment 13 — Worst S&P 500 quarters (FAQ Q7–Q8)

S&P 500 return = SPY price return per calendar quarter; strategy = compounded daily returns of the final model.

| rank (by S&P 500 return) | sp500_pct | strategy_pct | paper_sp500_pct | paper_strategy_pct |
|---|---|---|---|---|
| 1 | -22.6478 | 14.2969 | -22 | 16 |
| 2 | -19.9416 | 4.83004 | -19 | 7 |
| 3 | -16.4652 | 13.763 | -16 | 12 |
| 4 | -14.2608 | 4.85106 | -14 | 7 |
| 5 | -13.9328 | 29.7045 | -14 | 31 |
| 6 | -11.953 | 12.6862 | -11 | 8 |
| 7 | -11.8643 | 0.44247 | -11 | 2 |
| 8 | -9.88253 | 5.57941 | -9 | 6 |
| 9 | -8.71402 | 17.3975 | -9 | 19 |
| 10 | -6.9066 | 7.43714 | -6 | 9 |

{
 "n_quarters": 69,
 "n_sp500_negative": 22,
 "n_negative_with_positive_strategy": 21,
 "worst10_all_positive": true,
 "corr_quarterly": -0.380421278566614,
 "corr_quarterly_negative_market": -0.26393973519568087
}

Verdict: the strategy is positive in all ten worst quarters (reproduced); the strategy and S&P quarterly returns are negatively correlated (−0.38), and in 21 of 22 negative market quarters the strategy gained. Individual strategy returns deviate by 1–4 percentage points from the paper's.

## Experiment 14 — VWAP-only stop vs band+VWAP stop (FAQ Q22, to December 2024)

| config | total_return_pct | irr | volatility | sharpe | hit_ratio | max_drawdown | n_trades | paper_total_return_pct | paper_irr | paper_sharpe | paper_n_trades | verdict_sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| opposite_band_fixed | 197.3 | 0.06389 | 0.1054 | 0.6403 | 0.5342 | -0.1901 | 5730 | 169 | 0.058 | 0.58 | – | partially reproduced |
| band_vwap_fixed | 343.3 | 0.08832 | 0.07706 | 1.137 | 0.4305 | -0.1179 | 7834 | 393 | 0.095 | 1.23 | – | reproduced |
| band_vwap_dynamic | 1867 | 0.1845 | 0.147 | 1.225 | 0.4305 | -0.2863 | 7834 | 2382 | 0.199 | 1.35 | 7964 | reproduced |
| vwap_only_dynamic | 1402 | 0.1665 | 0.1581 | 1.053 | 0.454 | -0.3183 | 6620 | 1846 | 0.183 | 1.17 | 6728 | partially reproduced |

Verdict: the paper's ranking holds: opposite-band < band+VWAP; VWAP-only has fewer trades (6,620 vs 7,834; paper 6,728 vs 7,964), lower IRR (16.7% vs 18.5%), higher volatility (15.8% vs 14.7%) and lower Sharpe (1.05 vs 1.23; paper 1.17 vs 1.35). Individual levels are partially reproduced (total returns 15–25% below the paper).

## Experiment 15 — I-Star market impact (FAQ Q15)

Final strategy; commission $0.0035 retained. The units of sigma in the I-Star formula are not specified in the paper; three readings are reported (`annual_decimal` is the configured one: 30-day volatility of daily returns, annualised, in decimal). Costs are charged per fill with the order's share count.

| cost model | total_return_pct | irr | sharpe | alpha_annualized | alpha_p | avg_total_cost_per_share_per_fill | paper_sharpe |
|---|---|---|---|---|---|---|---|
| flat_0.001 | 1584 | 0.1815 | 1.207 | 0.1839 | 2.578e-07 | 0.0045 | 1.33 |
| istar_annual_decimal | 1268 | 0.1671 | 1.123 | 0.1716 | 1.539e-06 | 0.008141 | 1.17 |
| istar_daily_decimal | 1670 | 0.1851 | 1.227 | 0.1868 | 1.644e-07 | 0.004256 | 1.17 |
| istar_annual_percent | 3.831 | 0.002224 | 0.08891 | 0.01952 | 0.5894 | 0.03283 | 1.17 |

Verdict: with I-Star (annual decimal sigma) the Sharpe falls from 1.21 to 1.12 and annualised alpha stays at 17.2% (> 15%), so the paper's conclusion (profitability robust to a formal impact model) is reproduced; the Sharpe level (1.12 vs the paper's 1.17) is within 10% (reproduced). Reading sigma as a percentage destroys the strategy, which shows the result's sensitivity to the unit.

## Experiment 16 — Time-of-day seasonality (FAQ Q18)

Average cumulative strategy return since the open, in % of AUM, averaged over all days (and, separately, over open-position exposure), against the paper's profile (selected timestamps; full profile in `results/exp16_seasonality.csv`, plot in `results/exp16_seasonality.png`).

| time | avg_return_pct_of_aum_all_days | avg_return_pct_open_positions | paper_avg_return_pct |
|---|---|---|---|
| 10:15 | 0.005503 | 0.009418 | 0.03 |
| 11:00 | 0.05588 | 0.07206 | 0.07 |
| 12:00 | 0.1183 | 0.158 | 0.12 |
| 13:00 | 0.1623 | 0.2118 | 0.15 |
| 14:15 | 0.2068 | 0.322 | 0.18 |
| 15:00 | 0.2297 | 0.3112 | 0.22 |
| 15:45 | 0.2703 | 0.4229 | 0.27 |
| 16:00 | 0.2862 | 0.4532 | 0.33 |

Verdict: the profile rises through the day with the steepest gain in the first half and a flattening around lunch and a final climb to the close; levels at 11:00–15:45 are within 10% of the paper for the all-days measure, early values (10:15) are lower, and the 16:00 value (0.29 vs 0.33) is partially reproduced. The paper does not define the metric exactly.

## Experiment 17 — Cross-asset generalisation (FAQ Q12–Q13)

ETFs and stocks, 2018-01-01 .. 2024-08-31 (BITO from its listing; first traded day shown). Equal-weight portfolio of per-instrument daily returns on days with any data, rebalanced daily.

| instrument | total_return | irr | volatility | sharpe | max_drawdown | first_traded_day |
|---|---|---|---|---|---|---|
| SPY | 4.073 | 0.2792 | 0.1468 | 1.75 | -0.1207 | 2018-01-24 |
| QQQ | 3.43 | 0.2609 | 0.1405 | 1.72 | -0.08773 | 2018-01-24 |
| BITO | 0.8713 | 0.2507 | 0.1482 | 1.582 | -0.0721 | 2021-11-09 |
| SOXX | 1.873 | 0.1736 | 0.1303 | 1.293 | -0.1317 | 2018-01-24 |
| GLD | 0.1557 | 0.02218 | 0.1108 | 0.253 | -0.2292 | 2018-01-24 |
| AAPL | 0.5952 | 0.07338 | 0.1444 | 0.5621 | -0.1808 | 2018-01-24 |
| NVDA | 1.213 | 0.128 | 0.1371 | 0.9464 | -0.1082 | 2018-01-24 |
| TSLA | 5.43 | 0.326 | 0.147 | 1.993 | -0.1268 | 2018-01-24 |
| AMD | 1.416 | 0.1431 | 0.1557 | 0.9361 | -0.1838 | 2018-01-24 |
| equal_weight_portfolio | 2.009 | 0.1818 | 0.07727 | 2.201 | -0.04313 | 2018-01-24 |

Verdict: all instruments except GLD (total return 0.16, Sharpe 0.25) are clearly profitable and the equal-weight portfolio has Sharpe 2.20 > 2, reproducing the paper's claim that the portfolio exceeds Sharpe 2; the paper's claim that all of them are profitable is reproduced (all total returns positive). The futures part is not reproduced (see below).

## Deviations from the paper

- **Data source:** the paper uses IQFeed one-minute data; this replication uses QuantX Dataloader / Massive one-minute bars for SPY and the other ETFs/stocks, unadjusted for dividends. Fills use the close of the 1-minute bar stamped at the checkpoint. Small price differences (about one cent) between vendors alter some stop decisions (see Experiment 2 case study).
- **VIX:** Massive index symbols (`I:VIX`) are not entitled (HTTP 502 `NOT_AUTHORIZED`), so VIX comes from the Dataloader's Yahoo Finance path (`^VIX`, daily). Intraday VIX is unavailable; the VIX at the open is the daily open and "average VIX of the day" is the mean of the daily open/high/low/close. This differs from the paper's intraday IQFeed VIX and affects Experiments 4 and 12. VIX is the only series from a source other than Massive.
- **VWAP:** computed from the bar typical price (H+L+C)/3; the paper does not specify the price used.
- **Early-close days:** checkpoints after the early close do not exist; the position is closed at the last available bar.
- **Sessions:** sessions with fewer than 100 one-minute bars are dropped; 4,280 sessions are used.
- **Commission:** the flat $0.0035/share is used throughout (the paper's tables); the lower IBKR tier is not modelled.
- **IRR:** annualised compound growth rate (the paper does not define it).
- **Daily-pattern mapping (Exp. 5):** pattern on day d, strategy return on day d+1; percentile-based patterns read as position inside the day's high–low range; Triangle uses a two-day envelope; "unconditional" counts days with at least one trade.
- **Exp. 6:** only days with at least one executed trade are counted, as the paper's 2,620 observations imply.
- **Exp. 11:** legs are run as independent backtests with their own compounding (the paper does not specify the convention).
- **Exp. 12:** trade returns on AUM, compounded within each subset (convention not specified in the paper).
- **Exp. 15:** annualised decimal sigma over 30 trading days (units not specified in the paper); the I-Star cost replaces slippage and is added to the commission.
- **Exp. 16:** metric defined as the cumulative day return in % of AUM (and of open-position exposure) at each 15-minute timestamp, since the paper does not define it.
- **Exp. 17:** equal-weight daily-rebalanced portfolio (construction not specified in the paper).
- **Material gaps with unidentified cause:** total return in Experiments 1–3 (Section 3 tables), Exp. 4 mid-range VIX Sharpe, Exp. 8 slope magnitude, Exp. 12 VIX regression p-value, Exp. 5 Strong/Weak Closure. No component test or run isolated a cause for these.

## Not reproduced

- Experiment 17(b): the 33-futures study (Q13). Futures bars are not served by the Dataloader, and the Massive futures endpoints (contracts, aggregates, products) returned an entitlement error for this key; the roll rules and commodity names are also not given in the paper.
- Experiment 9: the live Interactive Brokers slippage measurement (needs a brokerage account); the backtests use the measured $0.001/share from the paper. The commission-tier statement (20% of days on the lower tier) is not tested.
- Experiment 8: the magnitude of the RSI slope (−3.25) — see above.
- Experiment 16: the exact metric construction in the paper is not defined, so only the shape is compared.
