#!/usr/bin/env bash
set -euo pipefail
python -m pytest
for e in exp1_base exp2_vwap exp3_final exp4_vix exp5_patterns exp6_weekday exp7_vm exp8_rsi exp9_costs \
         exp10_lookback exp11_legs exp12_shorts exp13_quarters exp14_vwap_only exp15_istar \
         exp16_seasonality exp17_cross_asset; do
  python -m "exp.$e"
done
