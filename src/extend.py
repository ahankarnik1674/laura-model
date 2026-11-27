"""Fills in missing early history for short-lived stocks using factor regressions."""

import numpy as np
import pandas as pd

from loaders import load_french

FACTORS = ["Mkt-RF", "SMB", "HML"]
SHRINK = 0.5      # pull betas halfway toward a plain market stock (1, 0, 0)
MAX_NOISE = 0.08  # cap on company-specific monthly volatility in the fill


def fit_factor_model(stock_returns):
    """Regress a stock's excess return on the factors; return the fit and its quality."""
    factors = load_french("F-F_Research_Data_Factors.csv")
    data = factors.join(stock_returns.rename("stock"), how="inner")   # months both exist
    y = (data["stock"] - data["RF"]).to_numpy()                       # return above cash
    X = np.column_stack([np.ones(len(data)), data[FACTORS].to_numpy()])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)                      # least-squares fit
    resid = y - X @ coef                                              # what the factors miss
    return {
        "months": len(data),
        "alpha": coef[0],
        "betas": dict(zip(FACTORS, coef[1:])),
        "resid_std": resid.std(),
        "r2": 1 - resid.var() / y.var(),
    }


def extend_returns(real, seed=0):
    """Real returns where they exist; factor-based simulated returns for earlier months.
    Three cautious choices: alpha is zero, betas are shrunk toward the market, and the
    company-specific noise is capped and bias-corrected so it does not drag returns down."""
    fit = fit_factor_model(real)
    factors = load_french("F-F_Research_Data_Factors.csv")
    early = factors[factors.index < real.index.min()]                 # months before real data
    betas = np.array([fit["betas"][f] for f in FACTORS])
    betas = (1 - SHRINK) * betas + SHRINK * np.array([1.0, 0.0, 0.0])
    noise_std = min(fit["resid_std"], MAX_NOISE)
    rng = np.random.default_rng(seed)                                 # fixed seed: repeatable
    noise = rng.normal(0, noise_std, len(early)) + 0.5 * noise_std ** 2
    filled = early["RF"].to_numpy() + early[FACTORS].to_numpy() @ betas + noise
    filled = pd.Series(np.clip(filled, -0.95, None), index=early.index)
    return pd.concat([filled, real])