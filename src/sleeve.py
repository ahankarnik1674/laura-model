"""Builds the growth sleeve's monthly return history from the 8 holdings."""

import pandas as pd

from loaders import monthly_returns, TICKERS, load_french
from extend import extend_returns
from growth import cost_weights


def build_sleeve():
    """Return (sleeve returns, cash returns) by month, using each holding's full history."""
    weights = cost_weights()
    table = pd.DataFrame({t: extend_returns(monthly_returns(t)) for t in TICKERS})
    factors = load_french("F-F_Research_Data_Factors.csv")
    table = table.join(factors["RF"], how="inner")        # keep months the factor file covers
    sleeve = sum(table[t] * weights[t] for t in TICKERS)  # fixed cost weights each month
    return sleeve, table["RF"]