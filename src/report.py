"""Builds the tables the Final Report quotes."""

import numpy as np
import pandas as pd

from simulate import replay_adaptive


def reserve_sweep(stock, cash, deposit_2027, deposit_2028, gaps, reserves):
    """For each reserve size: the chance a payment is missed and the pledge percentiles."""
    rows = []
    for reserve in reserves:
        unpaid, pledge = replay_adaptive(stock, cash, deposit_2027, deposit_2028, reserve, gaps)
        p10, p50, p90 = np.percentile(pledge, [10, 50, 90])
        rows.append({
            "reserve": reserve,
            "shortfall": (unpaid > 0).mean(),
            "pledge_10th": p10,
            "pledge_median": p50,
            "pledge_90th": p90,
        })
    return pd.DataFrame(rows)