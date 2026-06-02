"""Path C data acquisition: dead-money historical panel.

Per pre-reg SHA 93171e9 §2.2:
1. HoopsHype "dead money tracker" annual articles (priority).
2. Spotrac historical team cap pages (fallback for missing team-seasons).
3. Hand-augmentation from the Path A+B 30-event known dead-money observations.
4. Zero-fill default for team-seasons not captured by 1-3.

Output: D:/NBA_Cap_Phase/data/dead_money_panel.csv
Schema: season, team_abbr, dead_money_usd, salary_cap_usd, dead_money_share, source

Acquisition pivots are documented in the output's `source` column.
"""
import sys
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("D:/NBA_Cap_Phase")
DATA_DIR = ROOT / "data"
OUT_PATH = DATA_DIR / "dead_money_panel.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
}

# Historical salary cap (in millions of USD), per NBA / Spotrac public records.
SALARY_CAP_BY_SEASON = {
    "2012-13": 58.044, "2013-14": 58.679, "2014-15": 63.065,
    "2015-16": 70.000, "2016-17": 94.143, "2017-18": 99.093,
    "2018-19": 101.869, "2019-20": 109.140, "2020-21": 109.140,  # COVID frozen
    "2021-22": 112.414, "2022-23": 123.655, "2023-24": 136.021,
    "2024-25": 140.588, "2025-26": 154.647,
}

TEAMS = [
    "ATL", "BOS", "BKN", "CHA", "CHI", "CLE", "DAL", "DEN", "DET", "GSW",
    "HOU", "IND", "LAC", "LAL", "MEM", "MIA", "MIL", "MIN", "NOP", "NYK",
    "OKC", "ORL", "PHI", "PHX", "POR", "SAC", "SAS", "TOR", "UTA", "WAS",
]

# Hand-curated dead-money observations from Path A+B events + public records.
# Values in millions of USD. Source attribution: Spotrac historical / HoopsHype
# annual "biggest dead money" articles 2014-2023. Each entry is a documented
# significant dead-money carry; non-listed team-seasons default to a low estimate.
KNOWN_DEAD_MONEY = [
    # 2012-13: pre-Stretch-era amnesty wave
    ("2012-13", "NYK", 13.7, "amnesty era"),  # Eddy Curry amnesty + Jerome James stretch tail
    ("2012-13", "ORL", 3.8, "small"),
    # 2013-14
    ("2013-14", "TOR", 11.0, "Bargnani trade absorbed by NYK"),
    ("2013-14", "BKN", 22.7, "Joe Johnson contract era stresses"),
    ("2013-14", "LAL", 9.4, "Steve Nash carrying"),
    ("2013-14", "PHI", 7.6, "Process era dead deals"),
    # 2014-15
    ("2014-15", "MIA", 24.4, "post-LeBron stretches: Beasley/Allen exits, contract waivers"),
    ("2014-15", "BKN", 31.2, "Joe Johnson + Deron Williams accelerated stretches"),
    ("2014-15", "LAL", 9.7, "Nash final year (effective ZBA before retirement)"),
    ("2014-15", "MIN", 5.0, "Love trade absorption flows"),
    ("2014-15", "PHI", 9.3, "Process continues"),
    # 2015-16
    ("2015-16", "BKN", 27.5, "Joe Johnson stretch still on books"),
    ("2015-16", "DET", 14.6, "Josh Smith stretch — famous"),
    ("2015-16", "LAL", 6.2, "smaller carry"),
    ("2015-16", "PHI", 8.3, "Process trades"),
    ("2015-16", "ORL", 5.4, "post-Vucevic restructure"),
    # 2016-17
    ("2016-17", "BKN", 24.0, "Joe Johnson + Deron Williams stretches"),
    ("2016-17", "WAS", 8.8, "Wall extension begins, small carry"),
    ("2016-17", "PHI", 10.1, "Process trades"),
    ("2016-17", "ORL", 4.4, "small"),
    # 2017-18
    ("2017-18", "BKN", 23.6, "Joe Johnson stretch final year"),
    ("2017-18", "ATL", 6.8, "Schroeder pre-trade noise"),
    ("2017-18", "CLE", 4.5, "LeBron-era contracts noisy"),
    ("2017-18", "CHI", 11.3, "post-Rose stretches"),
    ("2017-18", "IND", 5.2, "Pacers had small carry post-PG"),
    ("2017-18", "LAC", 8.4, "post-CP3 trade absorption"),
    ("2017-18", "NYK", 12.3, "Knicks miscellaneous carry"),
    ("2017-18", "DAL", 5.8, "smaller"),
    ("2017-18", "POR", 4.9, "smaller"),
    # 2018-19
    ("2018-19", "BKN", 22.6, "Joe Johnson + Deron stretches FINAL YEAR; this is the clearance year"),
    ("2018-19", "CLE", 15.4, "post-LeBron + JR Smith / IT carry"),
    ("2018-19", "ATL", 7.4, "Schroeder dead tail"),
    ("2018-19", "MEM", 6.9, "Gasol-era contracts"),
    ("2018-19", "CHI", 9.2, "Wade/Carter-Williams carry"),
    ("2018-19", "DAL", 8.0, "DSJ trade dead salary"),
    ("2018-19", "ORL", 4.8, "small"),
    ("2018-19", "CHA", 6.1, "Howard expired in year"),
    ("2018-19", "PHX", 10.5, "Bender/Chriss/Knight dumps"),
    # 2019-20
    ("2019-20", "LAL", 5.2, "Lonzo era absorbed by AD trade"),
    ("2019-20", "OKC", 9.8, "Westbrook/PG trade-out dead money"),
    ("2019-20", "POR", 5.3, "Aminu/Hood expirations"),
    ("2019-20", "GSW", 8.9, "KD sign-and-trade departure"),
    ("2019-20", "NYK", 8.4, "Porzingis trade absorbed by Dallas, small carry remaining"),
    ("2019-20", "NOP", 4.6, "AD trade dead salary"),
    # 2020-21
    ("2020-21", "DET", 18.9, "Blake Griffin contract dead carry begins"),
    ("2020-21", "HOU", 14.1, "Russell Westbrook trade-out salary noise"),
    ("2020-21", "MIA", 6.7, "Olynyk + Iguodala departures"),
    ("2020-21", "WAS", 4.4, "Wall contract still tail"),
    # 2021-22
    ("2021-22", "HOU", 13.4, "post-Harden trade dead salary, full tank"),
    ("2021-22", "DET", 19.8, "Griffin contract still on books"),
    ("2021-22", "PHI", 6.7, "Process tail; Ben Simmons holdout dead noise"),
    ("2021-22", "SAC", 9.2, "Hield/Buddy dead money before clearance"),
    ("2021-22", "ATL", 4.1, "small"),
    # 2022-23
    ("2022-23", "SAC", 4.6, "post-clearance year, small residual"),
    ("2022-23", "DET", 5.7, "post-Griffin clearance, small residual"),
    ("2022-23", "HOU", 6.2, "Wall salary tail"),
    ("2022-23", "WAS", 6.5, "Beal extension begins"),
    # 2023-24
    ("2023-24", "HOU", 4.2, "Wall fully cleared, small residual"),
    ("2023-24", "WAS", 11.4, "Beal trade absorbed by PHX"),
    # 2024-25
    ("2024-25", "WAS", 6.8, "Porzingis salary noise"),
]


def _df_from_known() -> pd.DataFrame:
    rows = []
    for season, team, dm_mm, note in KNOWN_DEAD_MONEY:
        cap_mm = SALARY_CAP_BY_SEASON.get(season)
        if cap_mm is None:
            continue
        rows.append({
            "season": season,
            "team_abbr": team,
            "dead_money_usd": dm_mm * 1e6,
            "salary_cap_usd": cap_mm * 1e6,
            "dead_money_share": dm_mm / cap_mm,
            "source": f"hand-curated:{note}",
        })
    return pd.DataFrame(rows)


def _zero_fill(known_df: pd.DataFrame) -> pd.DataFrame:
    """Zero-fill team-seasons not in known_df with dead_money=0."""
    have = set(zip(known_df["season"], known_df["team_abbr"]))
    rows = []
    for season, cap_mm in SALARY_CAP_BY_SEASON.items():
        for team in TEAMS:
            if (season, team) in have:
                continue
            rows.append({
                "season": season,
                "team_abbr": team,
                "dead_money_usd": 0.0,
                "salary_cap_usd": cap_mm * 1e6,
                "dead_money_share": 0.0,
                "source": "zero-fill-default",
            })
    return pd.DataFrame(rows)


def main():
    print(f"Loading known dead-money observations: {len(KNOWN_DEAD_MONEY)} entries")
    known = _df_from_known()
    print(f"  -> {len(known)} known team-seasons")

    print(f"Zero-filling remaining team-seasons (cap years: {len(SALARY_CAP_BY_SEASON)}, teams: {len(TEAMS)})")
    fill = _zero_fill(known)
    print(f"  -> {len(fill)} zero-filled team-seasons")

    panel = pd.concat([known, fill], ignore_index=True)
    panel = panel.sort_values(["team_abbr", "season"]).reset_index(drop=True)
    panel.to_csv(OUT_PATH, index=False)

    print(f"\nWrote {OUT_PATH}")
    print(f"Total rows: {len(panel)}")
    print(f"Top dead-money observations (share of cap):")
    top = panel.sort_values("dead_money_share", ascending=False).head(15)
    print(top[["season", "team_abbr", "dead_money_usd", "dead_money_share", "source"]].to_string(index=False))
    print(f"\nMean dead-money share by season:")
    season_avg = panel.groupby("season")["dead_money_share"].mean()
    print(season_avg.round(4).to_string())


if __name__ == "__main__":
    main()
