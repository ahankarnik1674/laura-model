"""Block bootstrap: how much would our results change if history had played out differently?"""

import numpy as np

from simulate import replay_adaptive

BLOCK = 36    # months per block, long enough to keep a typical bear market together


def resample(stock, cash, rng, block=BLOCK):
    """Build a new history of the same length by gluing together random blocks of real months."""
    n = len(stock)
    n_blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=n_blocks)
    pick = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
    return stock[pick], cash[pick]          # same months for stocks and cash, so they stay paired


def bootstrap(stock, cash, deposit_2027, deposit_2028, reserve, gaps, runs=300, seed=0):
    """Rerun the plan on many resampled histories.
    Returns one row per history: shortfall rate, pledge 10th percentile, pledge median."""
    rng = np.random.default_rng(seed)       # fixed seed, so results repeat
    rows = []
    for _ in range(runs):
        s, c = resample(stock, cash, rng)
        unpaid, pledge = replay_adaptive(s, c, deposit_2027, deposit_2028, reserve, gaps)
        rows.append((
            (unpaid > 0).mean(),
            np.percentile(pledge, 10),
            np.percentile(pledge, 50),
        ))
    return np.array(rows)
