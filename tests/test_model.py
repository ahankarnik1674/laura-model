"""Basic checks that the model's building blocks do what they should."""

import numpy as np
import pandas as pd
import pytest

from funding import funding_split
from reserve import cash_at_maturity, coupon_dates
from simulate import (MONTHS, PAYOUT_MONTHS, adaptive_pledge, replay_full,
                      run_payout, run_plan)


def test_coupon_dates_count_and_first_date():
    dates = coupon_dates(pd.Timestamp("2031-02-15"))
    assert len(dates) == 9                       # Feb 2027 through Feb 2031, twice a year
    assert dates[0] == pd.Timestamp("2027-02-15")


def test_cash_at_maturity_one_coupon():
    bond = pd.Series({"maturity": pd.Timestamp("2027-02-15"), "coupon": 0.05, "face": 1000})
    assert cash_at_maturity(bond) == pytest.approx(1025)   # one $25 coupon plus face value


def test_run_plan_with_zero_returns_keeps_deposits():
    zeros = np.zeros(MONTHS)
    assert run_plan(zeros, zeros, 100_000, 40_000) == pytest.approx(140_000)


def test_run_payout_covers_gaps_when_money_is_enough():
    zeros = np.zeros(PAYOUT_MONTHS)
    assert run_payout(zeros, zeros, 100_000, [5_000] * 10) == 0


def test_run_payout_reports_the_unpaid_amount():
    zeros = np.zeros(PAYOUT_MONTHS)
    assert run_payout(zeros, zeros, 10_000, [5_000] * 10) == pytest.approx(40_000)


@pytest.mark.parametrize("value, pledge", [
    (200_000, 114_000),   # keeps an $86K reserve, pledges the rest
    (100_000, 14_000),
    (50_000, 0),          # sleeve below the reserve: nothing to pledge
    (400_000, 300_000),   # the 75% ceiling binds
])
def test_adaptive_pledge(value, pledge):
    assert adaptive_pledge(value, 86_000) == pytest.approx(pledge)


def test_replay_full_makes_one_result_per_window():
    returns = np.zeros(MONTHS + PAYOUT_MONTHS + 10)
    results = replay_full(returns, returns, 100_000, 40_000, 0.4, [1_000] * 10)
    assert len(results) == 11


def test_funding_split_adds_up_to_the_deposits():
    split = funding_split()
    assert split["reserve_2027"] + split["growth_2027"] == pytest.approx(300_000)
    assert split["reserve_2028"] + split["growth_2028"] == pytest.approx(150_000)