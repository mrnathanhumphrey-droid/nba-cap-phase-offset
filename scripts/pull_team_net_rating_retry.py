"""Retry pull for missing older seasons with longer timeouts + backoff."""
import sys
import time
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

from nba_api.stats.endpoints import LeagueDashTeamStats

ROOT = Path("D:/NBA_Cap_Phase")
DATA_DIR = ROOT / "data"
PANEL_PATH = DATA_DIR / "team_net_rating_panel.csv"

MISSING_SEASONS = [
    "2012-13", "2013-14", "2014-15", "2015-16", "2016-17", "2017-18", "2018-19",
]

TEAM_NAME_TO_ABBR = {
    "Atlanta Hawks": "ATL", "Boston Celtics": "BOS", "Brooklyn Nets": "BKN",
    "Charlotte Hornets": "CHA", "Charlotte Bobcats": "CHA",
    "Chicago Bulls": "CHI", "Cleveland Cavaliers": "CLE",
    "Dallas Mavericks": "DAL", "Denver Nuggets": "DEN",
    "Detroit Pistons": "DET", "Golden State Warriors": "GSW",
    "Houston Rockets": "HOU", "Indiana Pacers": "IND",
    "LA Clippers": "LAC", "Los Angeles Clippers": "LAC",
    "Los Angeles Lakers": "LAL", "Memphis Grizzlies": "MEM",
    "Miami Heat": "MIA", "Milwaukee Bucks": "MIL",
    "Minnesota Timberwolves": "MIN", "New Orleans Pelicans": "NOP",
    "New Orleans Hornets": "NOP", "New Orleans/Oklahoma City Hornets": "NOP",
    "New York Knicks": "NYK", "Oklahoma City Thunder": "OKC",
    "Orlando Magic": "ORL", "Philadelphia 76ers": "PHI",
    "Phoenix Suns": "PHX", "Portland Trail Blazers": "POR",
    "Sacramento Kings": "SAC", "San Antonio Spurs": "SAS",
    "Toronto Raptors": "TOR", "Utah Jazz": "UTA",
    "Washington Wizards": "WAS",
}


def fetch_season(season: str, attempts=5):
    for k in range(attempts):
        timeout = 60 + k * 30
        print(f"  fetching {season} (attempt {k + 1}, timeout={timeout}s)...", end="", flush=True)
        try:
            r = LeagueDashTeamStats(
                season=season,
                season_type_all_star="Regular Season",
                measure_type_detailed_defense="Advanced",
                per_mode_detailed="Per100Possessions",
                timeout=timeout,
            )
            df = r.get_data_frames()[0]
            sub = df[["TEAM_NAME", "W_PCT", "NET_RATING"]].copy()
            sub["season"] = season
            sub["team_abbr"] = sub["TEAM_NAME"].map(TEAM_NAME_TO_ABBR)
            print(f" {len(sub)} teams")
            return sub
        except Exception as e:
            print(f" FAILED: {str(e)[:80]}")
            time.sleep(3 + k * 3)
    return pd.DataFrame()


def main():
    existing = pd.read_csv(PANEL_PATH) if PANEL_PATH.exists() else pd.DataFrame()
    print(f"Existing panel: {len(existing)} rows, seasons: "
          f"{sorted(existing['season'].unique()) if len(existing) else []}")

    frames = []
    for s in MISSING_SEASONS:
        df = fetch_season(s)
        if len(df):
            frames.append(df)
        time.sleep(2)

    if not frames:
        print("\nNothing pulled — leaving panel as-is")
        sys.exit(0)

    new = pd.concat(frames, ignore_index=True)
    new = new[["season", "team_abbr", "TEAM_NAME", "W_PCT", "NET_RATING"]].copy()
    new.columns = ["season", "team_abbr", "team_name", "w_pct", "net_rating"]

    combined = pd.concat([existing, new], ignore_index=True)
    combined = combined.drop_duplicates(subset=["season", "team_abbr"]).sort_values(
        ["team_abbr", "season"]
    ).reset_index(drop=True)
    combined.to_csv(PANEL_PATH, index=False)
    print(f"\nWrote {PANEL_PATH}: {len(combined)} rows")
    print(f"Now covers seasons: {sorted(combined['season'].unique())}")


if __name__ == "__main__":
    main()
