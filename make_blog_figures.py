"""Make the two plain-style figures for the blog post about Data Bazaar v0.

Saves figures/blog/who_gets_the_6.{png,svg} and figures/blog/beta_range.{png,svg},
and prints a small table for the beta range figure.

Uses the same Step B settings as the README: r = 4, v = 10, strong sigma = 0.5,
weak sigma = 3, 100,000 draws per scenario, seed 0. The model is unchanged:
any beta is set by choosing b_c = beta and b_f = 1 - beta, so that
b_c / (b_c + b_f) = beta.

Run from the project folder with:  python3 make_blog_figures.py
"""

import os

import matplotlib

matplotlib.use("Agg")  # draw to files, not to a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from bazaar.model import Agent, make_agent
from bazaar.simulate import run_scenario, summarize

SEED = 0
N_DRAWS = 100_000
OUT_DIR = "figures/blog"
BETAS = np.round(np.arange(0, 1.0001, 0.05), 2)  # 0, 0.05, ..., 1
TABLE_BETAS = [0.0, 0.25, 0.5, 0.75, 1.0]

# The same three colors in both figures.
COLOR_YOU = "#2E6DB4"      # blue: your gain
COLOR_COMPANY = "#E8833A"  # orange: company's gain
COLOR_LOST = "#9E9E9E"     # gray: lost to failed deals

# Plain style for a general reader: bigger text, no top/right box lines.
plt.rcParams.update({
    "font.size": 12,
    "axes.titlesize": 16,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def save(fig: plt.Figure, name: str) -> None:
    """Save a figure as both PNG (200 dpi) and SVG in figures/blog/."""
    fig.savefig(os.path.join(OUT_DIR, f"{name}.png"), dpi=200, bbox_inches="tight")
    fig.savefig(os.path.join(OUT_DIR, f"{name}.svg"), bbox_inches="tight")
    plt.close(fig)


def who_gets_the_6_data() -> pd.DataFrame:
    """Mean consumer gain, firm gain and lost value for the benchmark and the four Step B scenarios.

    Step B settings: b = 1 for both agents (beta = 1/2), sigma from agent type.
    "Your agent" means the consumer's agent.
    """
    scenarios = [
        ("Both strong", "strong", "strong"),
        ("Your agent weak", "weak", "strong"),
        ("Company's agent weak", "strong", "weak"),
        ("Both weak", "weak", "weak"),
    ]
    rows = [{"label": "Perfect agents", "you": 3.0, "company": 3.0, "lost": 0.0}]
    for label, kind_c, kind_f in scenarios:
        df = run_scenario(label, make_agent(kind_c, b=1.0), make_agent(kind_f, b=1.0),
                          n_draws=N_DRAWS, seed=SEED)
        s = summarize(df)
        rows.append({"label": label, "you": s["mean_CS"], "company": s["mean_FS"],
                     "lost": s["mean_lost_value"]})
    return pd.DataFrame(rows)


def plot_who_gets_the_6(data: pd.DataFrame) -> None:
    """Stacked bars: your gain + company's gain + lost value, so every bar totals $6.

    Each segment shows its dollar value, unless it is shorter than $0.20.
    """
    fig, ax = plt.subplots(figsize=(9, 5.5))
    x = np.arange(len(data))
    segments = [
        ("you", "Your gain", COLOR_YOU, "white"),
        ("company", "Company's gain", COLOR_COMPANY, "black"),
        ("lost", "Lost to failed deals", COLOR_LOST, "black"),
    ]

    bottom = np.zeros(len(data))
    for column, label, color, text_color in segments:
        heights = data[column].to_numpy()
        ax.bar(x, heights, bottom=bottom, color=color, width=0.65, label=label)
        for xi, h, b in zip(x, heights, bottom):
            if h >= 0.20:
                ax.text(xi, b + h / 2, f"${h:.2f}", ha="center", va="center",
                        color=text_color, fontsize=11)
        bottom += heights

    ax.set_title("Who gets the $6?")
    ax.set_xticks(x)
    # Break each label after its first word so neighbouring labels don't overlap.
    ax.set_xticklabels([label.replace(" ", "\n", 1) for label in data["label"]])
    ax.set_ylabel("Average gain per deal ($)")
    ax.set_ylim(0, 6)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=False)
    save(fig, "who_gets_the_6")


def beta_range_data() -> pd.DataFrame:
    """For each beta: weak consumer agent vs strong firm agent, plus both-strong consumer gain.

    Returns one row per beta with your gain, company's gain, lost value, and
    your gain if your agent were strong (both agents strong at that beta).
    """
    rows = []
    for beta in BETAS:
        b_c, b_f = float(beta), float(1 - beta)  # so b_c / (b_c + b_f) = beta
        weak_c = Agent(kind="weak", sigma=3.0, b=b_c)
        strong_c = Agent(kind="strong", sigma=0.5, b=b_c)
        strong_f = Agent(kind="strong", sigma=0.5, b=b_f)

        s = summarize(run_scenario("weak/strong", weak_c, strong_f, N_DRAWS, SEED))
        s_strong = summarize(run_scenario("strong/strong", strong_c, strong_f, N_DRAWS, SEED))
        rows.append({"beta": beta, "you": s["mean_CS"], "company": s["mean_FS"],
                     "lost": s["mean_lost_value"], "you_if_strong": s_strong["mean_CS"]})
    return pd.DataFrame(rows)


def plot_beta_range(data: pd.DataFrame) -> None:
    """Lines of each gain against beta, with a dashed line for a strong consumer agent."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.axvline(0.5, color="#DDDDDD", lw=1.5, zorder=0)
    ax.text(0.5, 6.2, "even split", ha="center", va="bottom", color="#888888", fontsize=11)

    ax.plot(data["beta"], data["you"], color=COLOR_YOU, lw=2.5, label="Your gain")
    ax.plot(data["beta"], data["company"], color=COLOR_COMPANY, lw=2.5, label="Company's gain")
    ax.plot(data["beta"], data["lost"], color=COLOR_LOST, lw=2.5, label="Lost to failed deals")
    ax.plot(data["beta"], data["you_if_strong"], color=COLOR_YOU, lw=2.5, linestyle="--",
            label="Your gain if your agent were strong")

    ax.set_title("Where the price lands changes the split, not the waste")
    ax.set_xlabel("Consumer's share of the gap (β)")
    ax.set_ylabel("Average gain per deal ($)")
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.5, 6.5)
    ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
    save(fig, "beta_range")


def main() -> None:
    """Make both blog figures and print the beta range table."""
    os.makedirs(OUT_DIR, exist_ok=True)

    plot_who_gets_the_6(who_gets_the_6_data())

    beta_data = beta_range_data()
    plot_beta_range(beta_data)

    # Round, then add 0.0 so a tiny negative like -0.001 prints as 0.00, not -0.00.
    table = beta_data[beta_data["beta"].isin(TABLE_BETAS)].round(2) + 0.0
    print("Weak consumer agent vs strong company agent (100,000 draws per beta, seed 0)")
    print(table.rename(columns={"you": "your gain", "company": "company's gain",
                                "lost": "lost value", "you_if_strong": "your gain if strong"})
          .to_string(index=False, float_format="{:.2f}".format))
    print(f"\nSaved {OUT_DIR}/who_gets_the_6.png/.svg and {OUT_DIR}/beta_range.png/.svg")


if __name__ == "__main__":
    main()
