"""Pull Net Rating per team per season from nba_api for the events in
clearance_events_path_a.csv.

For each event (team, t=0 season), we need Net Rating for seasons
[t-2, t-1, t=0, t+1, t+2, t+3, t+4]. We pull the team's full season-by-season
LeagueDashTeamStats so we can index any window.

Net Rating is the per-100-possession point differential — closely correlated
with SRS (typical r ~0.95) and available cleanly via nba_api without scraping
basketball-reference.

Output: D:/NBA_Cap_Phase/data/team_net_rating_panel.csv with columns
[team_abbr, season, net_rating, w_pct].
"""
import sys
from pathlib import Path
import time

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

from nba_api.stats.endpoints import LeagueDashTeamStats

ROOT = Path("D:/NBA_Cap_Phase")
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Seasons we need: all seasons that fall in any event's [t-2, t+4] window.
# Events span t=0 in {2014-15, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22, 2022-23},
# so we need 2012-13 through 2026-27 max. nba_api's latest is 2024-25 effectively.
SEASONS = [
    f"{y}-{(y + 1) % 100:02d}" for y in range(2012, 2025)
]
print(f"Seasons to pull: {SEASONS}")


def fetch_season(season: str) -> pd.DataFrame:
    """Pull league-wide team stats for one season; return a small DataFrame
    with [season, team_abbr, net_rating, w_pct]."""
    print(f"  fetching {season}...", end="", flush=True)
    for attempt in range(3):
        try:
            r = LeagueDashTeamStats(
                season=season,
                season_type_all_star="Regular Season",
                measure_type_detailed_defense="Advanced",
                per_mode_detailed="Per100Possessions",
                timeout=30,
            )
            df = r.get_data_frames()[0]
            sub = df[["TEAM_NAME", "W_PCT", "NET_RATING"]].copy()
            sub["season"] = season
            # Map team_name -> team_abbr via a static map
            sub["team_abbr"] = sub["TEAM_NAME"].map(TEAM_NAME_TO_ABBR)
            print(f" {len(sub)} teams")
            return sub
        except Exception as e:
            print(f"\n    attempt {attempt+1} failed: {e}")
            time.sleep(2 + attempt * 2)
    print(f"\n    FAILED {season}")
    return pd.DataFrame()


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
    "New York Knicks": "NYK", "Oklahoma City Thunder": "OKC",
    "Orlando Magic": "ORL", "Philadelphia 76ers": "PHI",
    "Phoenix Suns": "PHX", "Portland Trail Blazers": "POR",
    "Sacramento Kings": "SAC", "San Antonio Spurs": "SAS",
    "Toronto Raptors": "TOR", "Utah Jazz": "UTA",
    "Washington Wizards": "WAS",
}


def main():
    frames = []
    for s in SEASONS:
        df = fetch_season(s)
        if len(df):
            frames.append(df)
        time.sleep(0.7)  # rate limit politely

    if not frames:
        print("No data pulled — aborting")
        sys.exit(1)

    panel = pd.concat(frames, ignore_index=True)
    panel = panel[["season", "team_abbr", "TEAM_NAME", "W_PCT", "NET_RATING"]].copy()
    panel.columns = ["season", "team_abbr", "team_name", "w_pct", "net_rating"]
    panel = panel.sort_values(["team_abbr", "season"]).reset_index(drop=True)

    out_path = DATA_DIR / "team_net_rating_panel.csv"
    panel.to_csv(out_path, index=False)
    print(f"\nWrote {out_path}: {len(panel)} team-seasons")
    print(f"Seasons: {sorted(panel['season'].unique())}")
    print(f"Teams: {sorted(panel['team_abbr'].dropna().unique())}")


if __name__ == "__main__":
    main()
