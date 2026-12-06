"""Does qualifying position predict where a NASCAR Cup driver finishes, and does it depend on track type?

Runs the SQL in sql/ with DuckDB, fits a simple regression per track type,
and writes summary tables to output/ and charts to charts/.
"""
from pathlib import Path

import duckdb
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ORDER = ["Road course", "Short track (<1 mi)", "Intermediate oval (1-2.5 mi)", "Superspeedway (drafting)"]
COLORS = {"Road course": "#2a6fdb", "Intermediate oval (1-2.5 mi)": "#1b998b",
          "Short track (<1 mi)": "#e09f3e", "Superspeedway (drafting)": "#c0392b"}


def load(con: duckdb.DuckDBPyConnection) -> None:
    for name in ("track_types.sql", "analysis.sql"):
        con.execute((ROOT / "sql" / name).read_text())


def slope_by_track(results: pd.DataFrame) -> pd.DataFrame:
    """OLS of finish on start for each track type: positions of finish lost per spot started further back."""
    rows = []
    for track_type, g in results.groupby("track_type"):
        b, a = np.polyfit(g["Start"], g["Finish"], 1)
        rows.append({"track_type": track_type, "finish_spots_per_start_spot": round(b, 2),
                     "r_squared": round(np.corrcoef(g["Start"], g["Finish"])[0, 1] ** 2, 2)})
    return pd.DataFrame(rows)


def charts(con: duckdb.DuckDBPyConnection, summary: pd.DataFrame) -> None:
    (ROOT / "charts").mkdir(exist_ok=True)

    s = summary.set_index("track_type").loc[ORDER]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(s.index, s["avg_start_finish_corr"], color=[COLORS[t] for t in s.index], height=0.6)
    for i, v in enumerate(s["avg_start_finish_corr"]):
        ax.text(v + 0.01, i, f"{v:.2f}", va="center", fontsize=10)
    ax.set_xlabel("Average start-to-finish rank correlation per race (higher = qualifying matters more)")
    ax.set_title("Starting spot matters most on road courses and short tracks,\nalmost not at all at superspeedways (NASCAR Cup, 2023-2025, 108 races)")
    ax.invert_yaxis()
    ax.set_xlim(0, max(s["avg_start_finish_corr"]) + 0.1)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "charts" / "corr_by_track_type.png", dpi=160)
    plt.close(fig)

    b = con.execute("""
        SELECT track_type, ((Start - 1) // 5) * 5 + 1 AS bucket, avg(Finish) AS avg_finish
        FROM results WHERE Start <= 40 GROUP BY ALL ORDER BY bucket""").df()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for t in ORDER:
        g = b[b.track_type == t]
        ax.plot(g["bucket"], g["avg_finish"], marker="o", lw=2, ms=6, color=COLORS[t], label=t)
    ax.plot([1, 36], [1, 36], ls="--", color="gray", lw=1)
    ax.text(33, 29, "finish = start", color="gray", fontsize=9, rotation=0)
    ax.set_xticks(range(1, 37, 5), [f"{i}-{i + 4}" for i in range(1, 37, 5)])
    ax.set_xlabel("Starting position")
    ax.set_ylabel("Average finishing position")
    ax.set_title("Average finish by starting spot")
    ax.legend(frameon=False, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "charts" / "finish_by_start_bucket.png", dpi=160)
    plt.close(fig)


def main() -> None:
    con = duckdb.connect()
    import os
    os.chdir(ROOT)
    load(con)
    summary = con.execute("SELECT * FROM summary").df()
    results = con.execute("SELECT * FROM results").df()
    summary = summary.merge(slope_by_track(results), on="track_type")
    (ROOT / "output").mkdir(exist_ok=True)
    summary.to_csv(ROOT / "output" / "summary_by_track_type.csv", index=False)
    charts(con, summary)
    pd.set_option("display.width", 200)
    print(summary.set_index("track_type").T.to_string())


if __name__ == "__main__":
    main()
