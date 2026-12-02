"""Scratch driver: redraws the pledge chart at the chosen reserve."""

from funding import funding_split
from reserve import load_bonds, payment_coverage, PAYMENT, SCALE
from sleeve import build_sleeve
from simulate import replay_adaptive
from plots import plot_pledge_distribution

RESERVE = 90_000

sleeve, cash_s = build_sleeve()
stock, cash = sleeve.to_numpy(), cash_s.to_numpy()
cov = payment_coverage(load_bonds())
gaps = list((PAYMENT - cov["cash"] / SCALE).clip(lower=0))
split = funding_split()
a, b = split["growth_2027"], split["growth_2028"]

unpaid, pledge = replay_adaptive(stock, cash, a, b, RESERVE, gaps)
plot_pledge_distribution(pledge, "figures/pledge_distribution.png")
print("Saved figures/pledge_distribution.png")
