"""Builds the holdings table at the original $300,000 for the report."""

import pandas as pd

from reserve import load_bonds
from growth import load_equities

PORTFOLIO = 300_000
NAMES = {
    "RSP": ("Invesco S&P 500 Equal Weight ETF", "ETF"),
    "VXUS": ("Vanguard Total International Stock ETF", "ETF"),
    "TSM": ("Taiwan Semiconductor Manufacturing Co. (ADR)", "Stock"),
    "GOOGL": ("Alphabet Inc. (Class A)", "Stock"),
    "TEAM": ("Atlassian Corporation", "Stock"),
    "MAR": ("Marriott International, Inc.", "Stock"),
    "SPOT": ("Spotify Technology S.A.", "Stock"),
    "EDU": ("New Oriental Education & Technology Group", "Stock"),
}


def holdings_table():
    """One row per holding at the price paid, plus a cash line so the table totals $300,000."""
    rows = []
    for _, bond in load_bonds().sort_values("maturity").iterrows():
        name = f"U.S. Treasury {bond['coupon'] * 100:.3f}% due {bond['maturity']:%b %d, %Y}"
        rows.append({"identifier": bond["symbol"], "name": name,
                     "type": "Treasury bond", "amount": bond["cost"]})
    for _, stock in load_equities().sort_values("cost", ascending=False).iterrows():
        name, kind = NAMES[stock["ticker"]]
        rows.append({"identifier": stock["ticker"], "name": name,
                     "type": kind, "amount": stock["cost"]})
    table = pd.DataFrame(rows)
    cash = PORTFOLIO - table["amount"].sum()                 # what is left of the $300,000
    table.loc[len(table)] = {"identifier": "CASH", "name": "Cash, accrued interest paid and commissions",
                             "type": "Cash", "amount": cash}
    table["percent"] = (table["amount"] / PORTFOLIO * 100).round(2)
    table.loc[table.index[-1], "percent"] = round(100 - table["percent"].iloc[:-1].sum(), 2)   # shown values total 100.00
    return table
