"""Path A event study: hand-curated dead-money clearance events, mean Net Rating
in the window [t-2, t+4] centered at the clearance year.

Honest interpretation buckets (Wilson-locked, pre-result):
- k=0/1: coincident — clearance signals new spending, window collapses
- k=2/3: standard rebuild cycle, multi-year build
- k=4+/flat: no phase offset; static graph is selection
- bimodal: two regimes (fast vs slow rebuild)

Failure-mode flags:
- small-N driven (4 events carrying signal)
- tank-cycle confound (events are also draft-pick tank cycles)
- owner-change confound (events coincide with new ownership)

Outputs:
- D:/NBA_Cap_Phase/figures/event_study_path_a.png
- D:/NBA_Cap_Phase/data/event_study_path_a_per_event.csv (per-event lag table)
- D:/NBA_Cap_Phase/data/event_study_path_a_aggregate.csv (mean / median / quartiles by lag)
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("D:/NBA_Cap_Phase")
EVENTS_PATH = ROOT / "data/clearance_events_path_a.csv"
PANEL_PATH = ROOT / "data/team_net_rating_panel.csv"
OUT_FIG = ROOT / "figures/event_study_path_a.png"
OUT_PER_EVENT = ROOT / "data/event_study_path_a_per_event.csv"
OUT_AGG = ROOT / "data/event_study_path_a_aggregate.csv"

# Lag window
LAGS = list(range(-2, 5))  # -2, -1, 0, 1, 2, 3, 4


def season_at_offset(base: str, offset: int) -> str:
    """Given '2018-19' and offset +2, return '2020-21'."""
    y = int(base.split("-")[0])
    new_y = y + offset
    return f"{new_y}-{(new_y + 1) % 100:02d}"


def main():
    events = pd.read_csv(EVENTS_PATH)
    panel = pd.read_csv(PANEL_PATH)
    print(f"Events: {len(events)}, panel rows: {len(panel)}")

    # Per-event extraction
    rows = []
    missing = []
    for _, ev in events.iterrows():
        team = ev["team_abbr"]
        t0 = ev["t_zero_season"]
        for k in LAGS:
            season = season_at_offset(t0, k)
            cell = panel[(panel["team_abbr"] == team) & (panel["season"] == season)]
            if len(cell) == 0:
                missing.append((team, t0, k, season))
                nr = np.nan
                w_pct = np.nan
            else:
                nr = float(cell.iloc[0]["net_rating"])
                w_pct = float(cell.iloc[0]["w_pct"])
            rows.append({
                "team_abbr": team,
                "t_zero_season": t0,
                "mechanism": ev["mechanism"],
                "lag": k,
                "season_at_lag": season,
                "net_rating": nr,
                "w_pct": w_pct,
            })
    if missing:
        print(f"Missing {len(missing)} (team, season) cells (first 5): {missing[:5]}")

    per_event = pd.DataFrame(rows)
    per_event.to_csv(OUT_PER_EVENT, index=False)
    print(f"Wrote {OUT_PER_EVENT}: {len(per_event)} rows")

    # Aggregate per lag
    agg = per_event.groupby("lag").agg(
        n_events=("net_rating", lambda s: s.notna().sum()),
        mean_net_rating=("net_rating", "mean"),
        median_net_rating=("net_rating", "median"),
        q25_net_rating=("net_rating", lambda s: s.quantile(0.25)),
        q75_net_rating=("net_rating", lambda s: s.quantile(0.75)),
        mean_w_pct=("w_pct", "mean"),
        median_w_pct=("w_pct", "median"),
    ).reset_index()
    agg.to_csv(OUT_AGG, index=False)
    print(f"\nAggregate by lag:")
    print(agg.round(3).to_string(index=False))

    # Per-event peak lag (max net_rating in [0, 4] window)
    post_event = per_event[per_event["lag"] >= 0].copy()
    peaks = (
        post_event.dropna(subset=["net_rating"])
        .sort_values(["team_abbr", "t_zero_season", "lag"])
        .groupby(["team_abbr", "t_zero_season"])
        .apply(lambda g: g.loc[g["net_rating"].idxmax(), "lag"], include_groups=False)
        .reset_index(name="peak_lag")
    )
    peaks.to_csv(ROOT / "data/event_study_path_a_peak_lags.csv", index=False)
    print(f"\nPer-event peak lags (where Net Rating peaks in [0,4]):")
    print(peaks.to_string(index=False))
    print(f"\nPeak lag distribution:")
    print(peaks["peak_lag"].value_counts().sort_index().to_string())
    median_peak_lag = peaks["peak_lag"].median()
    print(f"\nMedian peak lag: {median_peak_lag}")

    # Plot event-study chart
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Left: mean net rating by lag with IQR shading + individual event light gray lines
    ax = axes[0]
    for (team, t0), g in per_event.groupby(["team_abbr", "t_zero_season"]):
        g = g.sort_values("lag")
        ax.plot(g["lag"], g["net_rating"], color="#cccccc", linewidth=0.7, alpha=0.5, zorder=1)
    ax.plot(agg["lag"], agg["mean_net_rating"], color="#1f77b4", linewidth=2.5,
             marker="o", markersize=8, label=f"mean (n_events={len(events)})", zorder=3)
    ax.plot(agg["lag"], agg["median_net_rating"], color="#d62728", linewidth=2, linestyle="--",
             marker="s", markersize=6, label="median", zorder=3)
    ax.fill_between(agg["lag"], agg["q25_net_rating"], agg["q75_net_rating"],
                     color="#1f77b4", alpha=0.15, label="IQR (25-75th pct)")
    ax.axvline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.7)
    ax.axhline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.5)
    ax.set_xlabel("Lag from clearance event (seasons)", fontsize=11)
    ax.set_ylabel("Net Rating", fontsize=11)
    ax.set_title(
        f"NBA dead-money clearance event study (n={len(events)} events, 2014-2022)\n"
        "Mean Net Rating centered at t=0 (first season after clearance)",
        fontsize=11, fontweight="bold",
    )
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.5)

    # Right: peak-lag histogram
    ax = axes[1]
    counts = peaks["peak_lag"].value_counts().reindex([0, 1, 2, 3, 4], fill_value=0)
    bars = ax.bar(counts.index, counts.values, color="#1f77b4", alpha=0.8, edgecolor="black")
    for b, n in zip(bars, counts.values):
        if n > 0:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.1, str(int(n)),
                    ha="center", fontsize=10)
    ax.axvline(median_peak_lag, color="#d62728", linestyle="--", linewidth=2,
                label=f"median peak lag = {median_peak_lag:.1f}")
    ax.set_xticks([0, 1, 2, 3, 4])
    ax.set_xlabel("Peak-Net-Rating lag k (seasons after clearance)", fontsize=11)
    ax.set_ylabel("Count of events", fontsize=11)
    ax.set_title("Per-event peak-lag distribution", fontsize=11, fontweight="bold")
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(True, alpha=0.25, axis="y", linestyle="--", linewidth=0.5)

    fig.text(
        0.02, 0.01,
        "Source: hand-curated 20 events (clearance_events_path_a.csv) + nba_api LeagueDashTeamStats. "
        "Note: selection-aware — events chosen for known clearance mechanism, not for outcome. "
        "Honest read: bucket disposition depends on median peak lag (see methodology notes).",
        fontsize=7, color="#666666",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(OUT_FIG, dpi=180, bbox_inches="tight")
    print(f"\nWrote {OUT_FIG}")


if __name__ == "__main__":
    main()
