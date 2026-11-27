#Fills in missing early history for short-lived stocks using factor regressions.

import numpy as np

from loaders import load_french

FACTORS = ["Mkt-RF", "SMB", "HML"]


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