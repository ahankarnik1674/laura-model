"""Reruns the whole model once and prints every number the Final Report quotes."""

import numpy as np

from funding import funding_split
from reserve import load_bonds, payment_coverage, PAYMENT, SCALE
from sleeve import build_sleeve
from simulate import find_reserve, replay_adaptive, stress_test

RESERVE = 90_000            # the team's chosen reserve (plan dollars)
lines = []


def say(text=""):
    """Print a line and keep it for the output file."""
    print(text)
    lines.append(text)


# Inputs
sleeve, cash_s = build_sleeve()
stock, cash = sleeve.to_numpy(), cash_s.to_numpy()
cov = payment_coverage(load_bonds())
gaps = list((PAYMENT - cov["cash"] / SCALE).clip(lower=0))
split = funding_split()
a, b = split["growth_2027"], split["growth_2028"]

say("1. BONDS")
say(f"Bond cash covers {cov['cash'].sum() / cov['target'].sum():.1%} of the ten payments")
say(f"Yearly gap (plan dollars): {[round(g) for g in gaps]}; total {sum(gaps):,.0f}")
say()

say("2. GROWTH SLEEVE")
annual = (1 + sleeve).prod() ** (12 / len(sleeve)) - 1
say(f"{len(sleeve)} months, {sleeve.index.min():%b %Y} to {sleeve.index.max():%b %Y}")
say(f"Annual return {annual:.1%}, volatility {sleeve.std() * 12 ** 0.5:.1%}")
say(f"Growth money put in: ${a:,.0f} (Jan 2027) + ${b:,.0f} (Jan 2028) = ${a + b:,.0f}")
say()

say(f"3. CHOSEN RESERVE: ${RESERVE:,}")
unpaid, pledge = replay_adaptive(stock, cash, a, b, RESERVE, gaps)
say(f"Windows tested: {len(unpaid)}")
say(f"Payment missed in {(unpaid > 0).mean():.1%} of windows (certainty {1 - (unpaid > 0).mean():.1%})")
p10, p25, p50, p75, p90 = np.percentile(pledge, [10, 25, 50, 75, 90])
say(f"Pledge: 10th ${p10:,.0f}, 25th ${p25:,.0f}, median ${p50:,.0f}, 75th ${p75:,.0f}, 90th ${p90:,.0f}")
say(f"Chance pledge is at least $90K: {(pledge >= 90_000).mean():.0%}")
say()

say("4. RESERVE NEEDED FOR OTHER CERTAINTY TARGETS")
for label, tol in (("92%", 0.08), ("96%", 0.04), ("99%", 0.01)):
    reserve = find_reserve(stock, cash, a, b, gaps, tol)
    if reserve is None:
        say(f"{label}: not reached with a reserve up to $200,000")
        continue
    _, pl = replay_adaptive(stock, cash, a, b, reserve, gaps)
    say(f"{label}: reserve ${reserve:,}; pledge 10th ${np.percentile(pl, 10):,.0f}, median ${np.percentile(pl, 50):,.0f}")
say()

say("5. STRESS TESTS (crisis placed in 2030-2032)")
scenarios = {
    "1929-32 Great Depression": ("1929-09-01", "1932-08-01"),
    "2000-02 dot-com bust": ("2000-01-01", "2002-12-01"),
    "2007-10 financial crisis": ("2007-10-01", "2010-09-01"),
    "2020-22 pandemic + rate shock": ("2020-01-01", "2022-12-01"),
}
for name, window in scenarios.items():
    value, pl = stress_test(sleeve, cash_s, window, a, b, RESERVE)
    say(f"{name}: sleeve ${value:,.0f}; pledge ${pl:,.0f}; kept ${value - pl:,.0f}")
say()

say("6. SHORTER HISTORY CHECK")
for label, years in (("Full history", None), ("Last 50 years", 50), ("Last 40 years", 40), ("Last 30 years", 30)):
    s, c = (stock, cash) if years is None else (stock[-years * 12:], cash[-years * 12:])
    u, pl = replay_adaptive(s, c, a, b, RESERVE, gaps)
    say(f"{label}: {len(u)} windows; payment missed {(u > 0).mean():.1%}; "
        f"pledge 10th ${np.percentile(pl, 10):,.0f}, median ${np.percentile(pl, 50):,.0f}")

with open("figures/final_numbers.txt", "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nSaved figures/final_numbers.txt")
