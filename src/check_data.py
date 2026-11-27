"""Scratch driver: extends every holding back in time and sanity-checks it."""

from loaders import monthly_returns, TICKERS
from extend import extend_returns

for ticker in TICKERS:
    real = monthly_returns(ticker)
    full = extend_returns(real)
    filled = full.iloc[: len(full) - len(real)]
    ann_real = ((1 + real).prod() ** (12 / len(real)) - 1) * 100
    ann_fill = ((1 + filled).prod() ** (12 / max(len(filled), 1)) - 1) * 100 if len(filled) else 0
    print(f"{ticker:6} real {len(real):4}  filled {len(filled):4}  total {len(full):4}  "
          f"ann. return real {ann_real:5.1f}%  filled {ann_fill:5.1f}%  worst filled month {filled.min() if len(filled) else 0:6.1%}")