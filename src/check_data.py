"""Scratch driver: compares the real-holdings sleeve with the market stand-in."""

import numpy as np

from loaders import load_french
from funding import funding_split
from sleeve import build_sleeve
from simulate import replay

sleeve, cash_s = build_sleeve()
factors = load_french("F-F_Research_Data_Factors.csv")
market = factors["Mkt-RF"] + factors["RF"]


def ann_return(r):
    return ((1 + r).prod() ** (12 / len(r)) - 1) * 100


print("Months:", len(sleeve), "from", sleeve.index.min().date(), "to", sleeve.index.max().date())
print(f"Sleeve : annual return {ann_return(sleeve):.1f}%, volatility {sleeve.std() * 12 ** 0.5 * 100:.1f}%")
print(f"Market : annual return {ann_return(market):.1f}%, volatility {market.std() * 12 ** 0.5 * 100:.1f}%")
print()

split = funding_split()
a, b = split["growth_2027"], split["growth_2028"]
for name, series in (("Sleeve", sleeve), ("Market", market)):
    v = replay(series.to_numpy(), cash_s.to_numpy(), a, b)
    p5, p10, p50, p90 = np.percentile(v, [5, 10, 50, 90])
    print(f"{name} value Jan 1, 2033: 5th {p5:,.0f}  10th {p10:,.0f}  median {p50:,.0f}  90th {p90:,.0f}")