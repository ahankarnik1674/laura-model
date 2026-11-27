"""Scratch driver: fits factor models for the short-history stocks."""

from loaders import monthly_returns
from extend import fit_factor_model

for ticker in ("SPOT", "TEAM"):
    fit = fit_factor_model(monthly_returns(ticker))
    print(ticker)
    print("  months used:", fit["months"])
    print("  betas:", {k: round(v, 2) for k, v in fit["betas"].items()})
    print("  alpha (monthly):", round(fit["alpha"], 4))
    print("  residual std (monthly):", round(fit["resid_std"], 3))
    print("  R-squared:", round(fit["r2"], 2))