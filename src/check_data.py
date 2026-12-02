"""Scratch driver: bootstrap results at several reserve sizes."""

import numpy as np

from funding import funding_split
from reserve import load_bonds, payment_coverage, PAYMENT, SCALE
from sleeve import build_sleeve
from bootstrap import bootstrap

RUNS = 500

sleeve, cash_s = build_sleeve()
stock, cash = sleeve.to_numpy(), cash_s.to_numpy()
cov = payment_coverage(load_bonds())
gaps = list((PAYMENT - cov["cash"] / SCALE).clip(lower=0))
split = funding_split()
a, b = split["growth_2027"], split["growth_2028"]

print(f"{'Reserve':>9} {'Median certainty':>17} {'5th pct':>8} {'>=94%':>6} {'Floor (median)':>15} {'Typical (median)':>17}")
for reserve in (86_000, 88_000, 90_000, 92_000, 95_000, 98_000, 100_000):
    res = bootstrap(stock, cash, a, b, reserve, gaps, runs=RUNS)
    cert = 1 - res[:, 0]
    print(f"{reserve:>9,} {np.median(cert):>17.1%} {np.percentile(cert, 5):>8.1%} {(cert >= 0.94).mean():>6.0%} "
          f"{np.median(res[:, 1]):>15,.0f} {np.median(res[:, 2]):>17,.0f}")
    