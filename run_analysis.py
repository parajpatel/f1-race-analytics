"""Run every query in sql/, save the tables to results/ and the charts to charts/."""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
BLUE, GRAY, INK, MUTED = "#2a78d6", "#c3c2b7", "#0b0b0b", "#52514e"

plt.rcParams.update({
    "font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRAY,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 14, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlepad": 14, "savefig.dpi": 160, "figure.constrained_layout.use": True,
})


def query(con, name):
    df = pd.read_sql_query((ROOT / "sql" / f"{name}.sql").read_text(), con)
    df.to_csv(ROOT / "results" / f"{name}.csv", index=False)
    return df


def save(fig, name):
    fig.savefig(ROOT / "charts" / f"{name}.png")
    plt.close(fig)


def hbar(labels, values, title, xlabel, name, fmt, highlight=None):
    """Horizontal bars, first row on top, each bar labeled with its value."""
    fig, ax = plt.subplots(figsize=(9, 0.34 * len(labels) + 1.6))
    colors = [BLUE if highlight is None or i in highlight else GRAY for i in range(len(labels))]
    bars = ax.barh(range(len(labels)), values, color=colors, height=0.68)
    ax.bar_label(bars, labels=[fmt.format(v) for v in values], padding=4, color=MUTED, fontsize=10)
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.set(title=title, xlabel=xlabel)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    ax.margins(x=0.1)
    save(fig, name)


def main():
    for folder in ("results", "charts"):
        (ROOT / folder).mkdir(exist_ok=True)
    con = sqlite3.connect(ROOT / "f1.db")
    latest = con.execute("SELECT MAX(season) FROM races").fetchone()[0]

    df = query(con, "01_grid_vs_result")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(df.grid, df.win_pct, color=BLUE, width=0.7)
    ax.bar_label(bars, labels=[f"{v:.0f}%" if v >= 1 else "" for v in df.win_pct], padding=3, color=MUTED)
    ax.set(title="Share of races won from each starting spot", xlabel="Grid position", ylabel="Win rate (%)")
    ax.set_xticks(df.grid)
    ax.tick_params(length=0)
    save(fig, "01_grid_vs_result")

    df = query(con, "02_track_shuffle")
    hbar(df.circuit, df.avg_places_moved, "Average places moved from grid to finish, by track",
         "Places moved per driver (lower = the order holds)", "02_track_shuffle", "{:.1f}")

    df = query(con, "03_teammate_qualifying")
    hbar(df.driver + " over " + df.teammate, df.median_gap_pct,
         f"Qualifying gap to teammate, {latest}", "Median gap (% of lap time)",
         "03_teammate_qualifying", "{:.2f}%")

    df = query(con, "04_beating_the_grid")
    hbar(df.driver, df.places_better_than_expected, "Finishing position vs. what the grid slot predicts",
         "Places better (+) or worse (-) than expected, per race", "04_beating_the_grid", "{:+.1f}",
         highlight=set(df.index[df.places_better_than_expected > 0]))

    df = query(con, "05_competitive_balance")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(df.season, df.hhi, color=BLUE, linewidth=2, marker="o", markersize=8,
            markeredgecolor="white", markeredgewidth=1.5)
    for i in sorted({df.hhi.idxmax(), df.hhi.idxmin(), len(df) - 1}):
        low = i == df.hhi.idxmin()
        ax.annotate(f"{df.top_team[i]} on top\nHHI {df.hhi[i]:,.0f}", (df.season[i], df.hhi[i]),
                    xytext=(0, -14 if low else 12), textcoords="offset points",
                    ha="center", va="top" if low else "bottom", color=MUTED, fontsize=10)
    ax.set(title="How concentrated constructor points are each season", ylabel="HHI of points share")
    ax.set_ylim(0, df.hhi.max() * 1.25)
    ax.set_xticks(df.season)
    ax.grid(axis="y", color="#ecebe6")
    ax.set_axisbelow(True)
    save(fig, "05_competitive_balance")

    con.close()
    print("Done. See results/ and charts/")


if __name__ == "__main__":
    main()
