"""Scratch driver: checks the $86K reserve against shorter slices of history."""

from funding import funding_split
from reserve import load_bonds, payment_coverage, PAYMENT, SCALE
from sleeve import build_sleeve
from simulate import replay_adaptive
import numpy as np

RESERVE = 86_000

sleeve, cash_s = build_sleeve()
stock, cash = sleeve.to_numpy(), cash_s.to_numpy()

cov = payment_coverage(load_bonds())
gaps = list((PAYMENT - cov["cash"] / SCALE).clip(lower=0))
split = funding_split()
a, b = split["growth_2027"], split["growth_2028"]

slices = (("Full history (since 1926)", None), ("Last 50 years", 50),
          ("Last 40 years", 40), ("Last 30 years", 30))
for label, years in slices:
    s, c = (stock, cash) if years is None else (stock[-years * 12:], cash[-years * 12:])
    unpaid, pledge = replay_adaptive(s, c, a, b, RESERVE, gaps)
    p10, p50 = np.percentile(pledge, [10, 50])
    print(f"{label:27} windows {len(unpaid):4}  payment missed {(unpaid > 0).mean():5.1%}  "
          f"pledge 10th {p10:8,.0f}  median {p50:8,.0f}")