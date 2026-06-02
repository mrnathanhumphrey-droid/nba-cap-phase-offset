"""FS regime decline case study (supplementary, exploratory).

Three FS events from Path B+D classification:
  LAL 2019-20: AD trade-in (max acquisition + ext)
  TOR 2018-19: Kawhi expiring acquired via DeRozan trade
  WAS 2016-17: Wall supermax extension

Path D univariate finding: FS mean Δ_NR(t+3 - t-1) = -2.4 (decline).
This script unpacks each event's trajectory + postseason result per lag.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("D:/NBA_Cap_Phase")
DATA = ROOT / "data"
FIG = ROOT / "figures"

NR_PATH = DATA / "team_net_rating_panel.csv"

FS_EVENTS = [
    {"team_abbr": "LAL", "t_zero_season": "2019-20", "trade_or_signing": "AD trade-in + max ext"},
    {"team_abbr": "TOR", "t_zero_season": "2018-19", "trade_or_signing": "Kawhi trade-in (expiring)"},
    {"team_abbr": "WAS", "t_zero_season": "2016-17", "trade_or_signing": "Wall supermax extension"},
]

# Hand-curated postseason finishes per (team, season). Source: basketball-reference.
POSTSEASON_RESULT = {
    # (team, season): finish_label
    ("LAL", "2017-18"): "lottery (35-47)",
    ("LAL", "2018-19"): "lottery (37-45)",
    ("LAL", "2019-20"): "★ NBA Champion (Bubble title)",
    ("LAL", "2020-21"): "1st-round exit (Suns)",
    ("LAL", "2021-22"): "lottery (33-49)",
    ("LAL", "2022-23"): "WCF (lost to Nuggets)",
    ("LAL", "2023-24"): "1st-round exit (Nuggets)",
    ("TOR", "2016-17"): "ECSF (lost to Cavs)",
    ("TOR", "2017-18"): "ECSF (lost to Cavs)",
    ("TOR", "2018-19"): "★ NBA Champion (Kawhi)",
    ("TOR", "2019-20"): "ECSF (lost to Celtics)",
    ("TOR", "2020-21"): "lottery (27-45)",
    ("TOR", "2021-22"): "1st-round exit (76ers)",
    ("TOR", "2022-23"): "Play-in loss",
    ("WAS", "2014-15"): "ECSF (lost to Hawks)",
    ("WAS", "2015-16"): "lottery (41-41 missed)",
    ("WAS", "2016-17"): "ECSF (lost to Celtics)",
    ("WAS", "2017-18"): "1st-round exit (Raptors)",
    ("WAS", "2018-19"): "lottery (32-50)",
    ("WAS", "2019-20"): "lottery (24-40 bubble)",
    ("WAS", "2020-21"): "1st-round exit (76ers)",
}

EVENT_NARRATIVE = {
    "LAL_2019-20": {
        "summary": "AD trade-in + LeBron continuity = instant peak; title at lag 1; gradual decline as both aged and injured.",
        "decline_cause": "Star aging (AD turned 31 at lag 4; LeBron 39); compounding injuries; failed roster construction around aging stars",
        "title_or_bust": "TITLE achieved (lag 1); follow-through faltered",
    },
    "TOR_2018-19": {
        "summary": "Kawhi rental expiring trade-in produced immediate title; Kawhi departed to LAC in UFA after winning; collapse to lottery within 2 years.",
        "decline_cause": "Star departure (Kawhi left in summer 2019 after title); no replacement star",
        "title_or_bust": "TITLE achieved (lag 0 / season t=0); subsequent window crashed",
    },
    "WAS_2016-17": {
        "summary": "Wall supermax extension at t+1 offseason locked in Wall+Beal core; team never advanced past 2nd round; supermax became albatross.",
        "decline_cause": "Wall achilles injury (2018-19); failed window; supermax contract immobilized roster",
        "title_or_bust": "FAILED window (no conf finals); supermax extension turned into dead-money carry by t+3",
    },
}


def season_at_offset(base, k):
    y = int(base.split("-")[0]) + k
    return f"{y}-{(y + 1) % 100:02d}"


def main():
    nr = pd.read_csv(NR_PATH)[["season", "team_abbr", "net_rating"]]

    print("FS regime case-study trajectories:\n")
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)

    for i, event in enumerate(FS_EVENTS):
        team = event["team_abbr"]
        t0 = event["t_zero_season"]
        ax = axes[i]
        rows = []
        for k in range(-2, 5):
            s = season_at_offset(t0, k)
            cell = nr[(nr["team_abbr"] == team) & (nr["season"] == s)]
            nr_val = float(cell.iloc[0]["net_rating"]) if len(cell) else None
            finish = POSTSEASON_RESULT.get((team, s), "—")
            rows.append({"lag": k, "season": s, "net_rating": nr_val, "finish": finish})

        df = pd.DataFrame(rows)
        # Plot
        ax.plot(df["lag"], df["net_rating"], color="#2ca02c", linewidth=2.5,
                 marker="o", markersize=10, zorder=3)
        # Highlight clearance year
        nr_t0 = df[df["lag"] == 0]["net_rating"].iloc[0]
        ax.scatter([0], [nr_t0], color="#d62728", s=200, marker="*", zorder=5,
                    label="t=0 clearance year")
        ax.axhline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.6)
        ax.axvline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.6)

        # Annotate each point with finish
        for _, r in df.iterrows():
            if r["net_rating"] is None:
                continue
            label_text = r["finish"][:20]  # truncate long labels
            offset_y = 1.2 if r["net_rating"] >= 0 else -2.5
            ax.text(r["lag"], r["net_rating"] + offset_y, label_text,
                     ha="center", fontsize=7, color="#333333", rotation=0,
                     bbox=dict(boxstyle="round,pad=0.2", facecolor="white",
                                 edgecolor="none", alpha=0.8))

        key = f"{team}_{t0}"
        narr = EVENT_NARRATIVE[key]
        ax.set_title(f"{team} {t0} — {event['trade_or_signing']}\n{narr['title_or_bust']}",
                      fontsize=10, fontweight="bold")
        ax.set_xlabel("Lag from clearance event (seasons)", fontsize=10)
        if i == 0:
            ax.set_ylabel("Net Rating", fontsize=10)
        ax.set_xticks(range(-2, 5))
        ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.5)
        ax.legend(loc="upper right", fontsize=8)

        print(f"\n{team} {t0} — {event['trade_or_signing']}")
        print(f"  {narr['summary']}")
        print(f"  Decline cause: {narr['decline_cause']}")
        for _, r in df.iterrows():
            print(f"    lag {r['lag']:+d} ({r['season']}): NR = {r['net_rating']}, finish = {r['finish']}")

    fig.suptitle("FS regime case studies — the descending arm after clearance-coincident peak",
                  fontsize=12, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_path = FIG / "fs_case_study.png"
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
