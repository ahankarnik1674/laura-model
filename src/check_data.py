"""Scratch driver: stress-tests the plan with four historical crises."""

from funding import funding_split
from sleeve import build_sleeve
from simulate import stress_test

sleeve, cash_s = build_sleeve()                  # pandas series with a date index
split = funding_split()
a, b = split["growth_2027"], split["growth_2028"]

scenarios = {
    "1929-32 Great Depression": ("1929-09-01", "1932-08-01"),
    "2000-02 dot-com bust": ("2000-01-01", "2002-12-01"),
    "2007-10 financial crisis": ("2007-10-01", "2010-09-01"),
    "2020-22 pandemic + rate shock": ("2020-01-01", "2022-12-01"),
}
RESERVE = 86_000

for name, window in scenarios.items():
    months = len(sleeve.loc[window[0]:window[1]])
    value, pledge = stress_test(sleeve, cash_s, window, a, b, RESERVE)
    print(f"{name} ({months} months): sleeve ${value:,.0f}; pledge ${pledge:,.0f}; kept ${value - pledge:,.0f}")