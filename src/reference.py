"""Values reported in the paper, used only to print/compare against the replication results."""

# Table 1/3/4: (total_return, irr, volatility, sharpe, hit_ratio, max_drawdown, skewness, worst_day, best_day)
BASE = {"total_return": 1.78, "irr": 0.062, "volatility": 0.109, "sharpe": 0.61, "hit_ratio": 0.54,
        "max_drawdown": -0.21, "skewness": -1.24, "worst_day": -0.103, "best_day": 0.061,
        "alpha_annualized": 0.071, "beta": -0.05, "n_trades": 5494, "trade_hit_ratio": 0.53,
        "avg_pnl_per_share": 0.10, "worst_trade": -0.086, "best_trade": 0.060}
BUY_AND_HOLD = {"total_return": 2.27, "irr": 0.072, "volatility": 0.202, "sharpe": 0.45, "hit_ratio": 0.54,
                "max_drawdown": -0.56, "worst_day": -0.109, "best_day": 0.145}
VWAP_FIXED = {"total_return": 3.80, "irr": 0.097, "volatility": 0.077, "sharpe": 1.24, "hit_ratio": 0.43,
              "max_drawdown": -0.12, "skewness": 1.29, "worst_day": -0.048, "best_day": 0.051,
              "alpha_annualized": 0.099, "beta": -0.03, "n_trades": 7668, "trade_hit_ratio": 0.37,
              "avg_pnl_per_share": 0.09, "worst_trade": -0.040, "best_trade": 0.046}
FINAL = {"total_return": 19.85, "irr": 0.196, "volatility": 0.143, "sharpe": 1.33, "hit_ratio": 0.43,
         "max_drawdown": -0.25, "skewness": 1.22, "worst_day": -0.045, "best_day": 0.091,
         "alpha_annualized": 0.196, "beta": -0.07, "n_trades": 7668, "trade_hit_ratio": 0.37,
         "avg_pnl_per_share": 0.09, "worst_trade": -0.029, "best_trade": 0.091}
CASE_STUDIES = {"2022-01-31": 0.0123, "2022-04-29": 0.0215, "2022-01-20_base": -0.0219}

VIX_SHARPE = {6: 1.48, 8: 1.83, 10: 1.92, 12: 1.96, 14: 2.01, 16: 2.17, 18: 2.19, 20: 2.22, 22: 2.16, 24: 2.32,
              26: 2.45, 28: 2.79, 30: 2.58, 32: 2.54, 34: 2.63, 36: 2.91, 38: 3.46, 40: 3.60, 42: 3.26,
              44: 2.75, 46: 2.81, 48: 2.72, 50: 2.04}
# Table 5: n, mean_bps, t, hit, sharpe
PATTERNS = {"Unconditional": (2620, 12, 5.34, 0.43, 1.7), "NR4": (660, 22, 5.14, 0.45, 3.2),
            "NR7": (367, 16, 3.07, 0.43, 2.5), "ID": (260, 5, 0.85, 0.41, 0.8), "OD": (260, 7, 1.05, 0.43, 1.0),
            "Triangle": (664, 14, 3.19, 0.43, 2.0), "Trend": (215, -2, -0.24, 0.40, -0.3),
            "BigTail": (85, 19, 1.17, 0.47, 2.0), "StrongWeakClosure": (422, 14, 2.04, 0.43, 1.6)}
# Table 6
WEEKDAYS = {"Unconditional": (2620, 12, 5.34, 0.43, 1.7), "Monday": (472, 9, 1.84, 0.43, 1.4),
            "Tuesday": (543, 9, 2.00, 0.42, 1.4), "Wednesday": (530, 18, 3.42, 0.45, 2.4),
            "Thursday": (588, 12, 2.39, 0.43, 1.6), "Friday": (487, 13, 2.39, 0.44, 1.7)}
VM_SHARPE = dict(zip([round(0.5 + 0.1 * i, 1) for i in range(16)],
                     [1.03, 1.11, 1.11, 1.12, 1.28, 1.32, 1.37, 1.36, 1.51, 1.45, 1.53, 1.37, 1.34, 1.20, 1.02, 0.84]))
VM_TOTAL_RETURN_PCT = dict(zip([round(0.5 + 0.1 * i, 1) for i in range(16)],
                               [1480, 1760, 1580, 1520, 2070, 1960, 1990, 1710, 2060, 1560, 1610, 1060, 880, 600, 390, 240]))
RSI_BETA = {"beta": -3.25, "p_value": 0.001}
COMMISSION_TOTAL_RETURN_PCT = dict(zip([round(0.002 * i, 3) for i in range(21)],
                                       [2820, 2310, 1880, 1540, 1250, 1020, 820, 660, 530, 420, 330, 250, 190,
                                        130, 90, 60, 30, 10, 0, -20, -40]))
# FAQ Q6: lookback -> (total_return_pct, irr, vol, sharpe, mdd)
LOOKBACK = {5: (1856, 0.191, 0.141, 1.31, -0.21), 10: (1570, 0.180, 0.143, 1.23, -0.23),
            14: (2108, 0.199, 0.143, 1.35, -0.23), 20: (2060, 0.197, 0.144, 1.33, -0.23),
            25: (2189, 0.202, 0.144, 1.35, -0.23), 30: (1941, 0.194, 0.143, 1.31, -0.23),
            60: (1842, 0.190, 0.141, 1.31, -0.25), 90: (2757, 0.217, 0.138, 1.50, -0.13)}
SHORT_VIX = {"All": 332, 15: 272, 20: 91, 25: 22, 30: 9, 35: 12, 40: 3, 45: 7, 50: 3}
SHORT_SMA = {"All": 332, "Bear": {100: 22, 150: 30, 200: 37}, "Bull": {100: 203, 150: 188, 200: 171}}
SHORT_VIX_REG_P = 0.91
WORST_QUARTERS = {"2008Q4": (-22, 16), "2020Q1": (-19, 7), "2022Q2": (-16, 12), "2011Q3": (-14, 7),
                  "2018Q4": (-14, 31), "2010Q2": (-11, 2), "2009Q1": (-11, 8), "2008Q1": (-9, 6),
                  "2008Q3": (-9, 19), "2015Q3": (-6, 9)}
# FAQ Q22 (May 2007 - Dec 2024): TR %, IRR, vol, Sharpe, hit, MDD
Q22 = {"opposite_band_fixed": (169, 0.058, 0.107, 0.58, 0.54, -0.21),
       "band_vwap_fixed": (393, 0.095, 0.076, 1.23, 0.44, -0.12),
       "band_vwap_dynamic": (2382, 0.199, 0.143, 1.35, 0.44, -0.25),
       "vwap_only_dynamic": (1846, 0.183, 0.155, 1.17, 0.46, -0.27)}
Q22_TRADES = {"band_vwap_dynamic": 7964, "vwap_only_dynamic": 6728}
ISTAR = {"sharpe_flat": 1.33, "sharpe_istar": 1.17, "alpha_flat": 0.20, "alpha_istar_min": 0.15}
SEASONALITY = {"10:15": 0.03, "11:00": 0.07, "12:00": 0.12, "13:00": 0.15, "14:15": 0.18, "15:00": 0.22,
               "15:45": 0.27, "16:00": 0.33}
