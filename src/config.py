"""All experiment parameters (module-level variables).

Source column: P = paper section named in the comment, NS = not specified in the paper.
"""

# ---------------------------------------------------------------- data
TICKER = "SPY"  # traded instrument (Section 2)
SAMPLE_START = "2007-05-01"  # first day of the sample (Section 2: May 2007)
SAMPLE_END_MAIN = "2024-04-30"  # last day of the main sample (Section 2: April 2024; exact day NS)
SAMPLE_END_EXTENDED = "2024-12-31"  # end of the extended sample used by the FAQ tables (FAQ Q22)
OPEN_MINUTE = 9 * 60 + 30  # regular session open, minutes after midnight ET (Section 2)
SESSION_MINUTES = 390  # regular session length in one-minute bars, 09:30-16:00 (Section 2)
CHECKPOINT_MINUTES = 30  # signals/stops are evaluated every 30 minutes (Section 3)
N_CHECKPOINTS = SESSION_MINUTES // CHECKPOINT_MINUTES  # 13 checkpoints: 10:00 ... 16:00
MIN_BARS_PER_SESSION = 100  # sessions with fewer 1-minute bars are dropped as incomplete data (NS)
VIX_TICKER = "^VIX"  # CBOE volatility index, daily bars (Section 4.1)

# ---------------------------------------------------------------- strategy (Section 3)
LOOKBACK_DAYS = 14  # Noise Area lookback L, trading days (Section 3)
VOLATILITY_MULTIPLIER = 1.0  # VM scaling the Noise Area width (Section 3 / 4.4)
AUM_0 = 100_000.0  # initial capital, USD (Section 3)
COMMISSION_PER_SHARE = 0.0035  # USD per share and fill (Section 3)
SLIPPAGE_PER_SHARE = 0.001  # USD per share and fill, adverse (Section 3 / 4.6)
TARGET_VOLATILITY = 0.02  # daily volatility target of the dynamic sizing (Section 3)
MAX_LEVERAGE = 4.0  # leverage cap of the dynamic sizing (Section 3)
SIZING_VOL_WINDOW = 14  # days of SPY close-to-close returns for sigma_SPY (Section 3)
TRADING_DAYS_PER_YEAR = 252  # annualisation factor (Section 3)

# ---------------------------------------------------------------- exp_7 (Section 4.4)
VM_GRID = [round(0.5 + 0.1 * i, 1) for i in range(16)]  # 0.5 ... 2.0

# ---------------------------------------------------------------- exp_4 (Section 4.1)
VIX_THRESHOLDS = list(range(6, 51, 2))  # even thresholds 6 ... 50 read off Figure 8

# ---------------------------------------------------------------- exp_5 (Section 4.2)
TREND_DAY_OPEN_PCT = 0.15  # open below this quantile of the day's range, bullish trend day (NS: reading of Section 4.2)
TREND_DAY_CLOSE_PCT = 0.85  # close above this quantile of the day's range
TREND_DAY_RANGE_WINDOW = 14  # range must exceed the mean range of the last 14 days
BIG_TAIL_PCT = 0.75  # open and close within the top 75% of the range
STRONG_CLOSE_PCT = 0.90  # strong closure above the 90th percentile of the range
WEAK_CLOSE_PCT = 0.10  # weak closure below the 10th percentile of the range

# ---------------------------------------------------------------- exp_8 (Section 4.5)
RSI_PERIOD = 5  # days (Section 4.5)

# ---------------------------------------------------------------- exp_9 (Section 4.6)
COMMISSION_GRID = [round(0.002 * i, 3) for i in range(21)]  # 0 ... 0.04 USD/share
COMMISSION_TIER_LOW = 0.0020  # IBKR tier above 300,000 shares/month (Section 4.6)
COMMISSION_TIER_MONTHLY_SHARES = 300_000  # monthly volume threshold of the lower tier (Section 4.6)

# ---------------------------------------------------------------- exp_10 (FAQ Q6)
LOOKBACK_GRID = [5, 10, 14, 20, 25, 30, 60, 90]  # Noise Area lookbacks

# ---------------------------------------------------------------- exp_12 (FAQ Q19-Q21)
VIX_SHORT_THRESHOLDS = [15, 20, 25, 30, 35, 40, 45, 50]
SMA_WINDOWS = [100, 150, 200]  # days

# ---------------------------------------------------------------- exp_15 (FAQ Q15)
ISTAR_A1 = 687.0  # I-Star parameter a1, large-cap (FAQ Q15)
ISTAR_A2 = 0.70  # I-Star exponent on Q/ADV (FAQ Q15)
ISTAR_A3 = 0.72  # I-Star exponent on sigma (FAQ Q15)
ISTAR_WINDOW = 30  # trading days for ADV and sigma (FAQ Q15)
ISTAR_SIGMA_UNITS = "annual_decimal"  # unit of sigma in I-Star: annualised decimal volatility (NS: convention)

# ---------------------------------------------------------------- exp_16 (FAQ Q18)
SEASONALITY_STEP_MINUTES = 15  # grid of the time-of-day profile (FAQ Q18)

# ---------------------------------------------------------------- exp_17 (FAQ Q12-Q13)
CROSS_ASSET_TICKERS = ["SPY", "QQQ", "BITO", "SOXX", "GLD", "AAPL", "NVDA", "TSLA", "AMD"]
CROSS_ASSET_START = "2018-01-01"  # FAQ Q12
CROSS_ASSET_END = "2024-08-31"  # FAQ Q12

# Price convention: the paper reports raw SPY prices (e.g. 456.7 on 20-Jan-2022) and a buy-and-hold
# return of 227%, i.e. prices not adjusted for dividends (Section 3 case studies, Table 1).
ADJUST_DIVIDENDS = False
