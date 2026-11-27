#Charts fo rthe report
import matplotlib.pyplot as plt

"""Charts for the report."""

import matplotlib.pyplot as plt
import numpy as np


def plot_coverage(table, path):
    """Bar chart: cash from our bonds each payment year vs. the payment target."""
    fig, ax = plt.subplots(figsize=(7, 4))  # a blank chart, 7 x 4 inches
    ax.bar(table["year"], table["cash"], color="#2a6f97", label="Cash from bonds")
    ax.axhline(table["target"].iloc[0], color="black", linestyle="--", label="Payment target")
    ax.set_xticks(table["year"])  # one label per year
    ax.set_xlabel("Payment year (January)")
    ax.set_ylabel("Dollars (scaled to the $300K portfolio)")
    ax.set_title("Bond cash vs. payment target")
    ax.legend()
    fig.savefig(path, dpi=200, bbox_inches="tight")  # save as a PNG file

def plot_pledge_distribution(pledge, path):
    """Histogram of the 2033 pledge across historical windows, with key percentiles marked."""
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(pledge / 1000, bins=40, color="#4C78A8")
    for q, style in ((10, "--"), (50, "-")):
        value = np.percentile(pledge, q) / 1000
        ax.axvline(value, color="black", linestyle=style, label=f"{q}th percentile: ${value:,.0f}K")
    ax.set_xlabel("Facility contribution on Jan 1, 2033 ($ thousands, plan dollars)")
    ax.set_ylabel("Historical start months")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_tradeoff(sweep, path):
    """Payment-miss chance against the contribution floor, one point per reserve size."""
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(sweep["shortfall"] * 100, sweep["pledge_10th"] / 1000, "o-", color="#4C78A8")
    for _, row in sweep.iterrows():
        ax.annotate(f"${row['reserve'] / 1000:.0f}K", (row["shortfall"] * 100, row["pledge_10th"] / 1000),
                    textcoords="offset points", xytext=(4, 6), fontsize=8)
    ax.set_xlabel("Chance a payment is missed (% of historical windows)")
    ax.set_ylabel("Contribution floor, 10th percentile ($ thousands)")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)