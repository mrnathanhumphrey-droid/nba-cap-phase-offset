"""Backfill SRS for 2012-13, 2013-14, 2014-15 from basketball-reference.
nba_api LeagueDashTeamStats returns empty JSON for these seasons.

Output: D:/NBA_Cap_Phase/data/team_srs_panel_2012_2014.csv

Per pre-reg §2.2: SRS is a different metric than Net Rating (SRS adjusts
for strength of schedule, Net Rating does not), so this is reported as a
supplementary panel; the Net-Rating-only ≥2015 panel is load-bearing.
"""
import sys
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("D:/NBA_Cap_Phase")
OUT_PATH = ROOT / "data/team_srs_panel_2012_2014.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
}

# b-ref team abbr → our team_abbr (mostly identical, a few differences)
BREF_TO_OUR = {
    "ATL": "ATL", "BOS": "BOS", "BRK": "BKN", "CHA": "CHA", "CHO": "CHA",
    "CHI": "CHI", "CLE": "CLE", "DAL": "DAL", "DEN": "DEN", "DET": "DET",
    "GSW": "GSW", "HOU": "HOU", "IND": "IND", "LAC": "LAC", "LAL": "LAL",
    "MEM": "MEM", "MIA": "MIA", "MIL": "MIL", "MIN": "MIN", "NJN": "BKN",
    "NOH": "NOP", "NOP": "NOP", "NYK": "NYK", "OKC": "OKC", "ORL": "ORL",
    "PHI": "PHI", "PHO": "PHX", "PHX": "PHX", "POR": "POR", "SAC": "SAC",
    "SAS": "SAS", "TOR": "TOR", "UTA": "UTA", "WAS": "WAS",
}


def fetch_season(year_end: int) -> pd.DataFrame:
    """Fetch SRS for a season ending in year_end (e.g., 2013 = 2012-13 season)."""
    url = f"https://www.basketball-reference.com/leagues/NBA_{year_end}_ratings.html"
    print(f"  fetching {url}...", end="", flush=True)
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code != 200:
                print(f" status {r.status_code}")
                time.sleep(5)
                continue
            tables = pd.read_html(StringIO(r.text))
            # The ratings table is typically the first/only large table on this page
            for t in tables:
                if "ORtg" in str(t.columns) or "SRS" in str(t.columns):
                    df = t.copy()
                    # The table sometimes has multi-level headers; flatten
                    if isinstance(df.columns, pd.MultiIndex):
                        df.columns = ["_".join(str(c) for c in col).strip("_")
                                      for col in df.columns.values]
                    print(f" {len(df)} rows, cols: {df.columns.tolist()[:8]}")
                    return df
            print(" no ratings table found")
            return pd.DataFrame()
        except Exception as e:
            print(f"\n    attempt {attempt+1} failed: {str(e)[:80]}")
            time.sleep(5)
    return pd.DataFrame()


def main():
    frames = []
    for year_end in (2013, 2014, 2015):
        season = f"{year_end - 1}-{year_end % 100:02d}"
        df = fetch_season(year_end)
        if df.empty:
            print(f"FAILED for {season}")
            continue
        # Identify net-rating-equivalent column and team name column.
        # b-ref ratings table has Unadjusted_NRtg (raw net rating) and Adjusted_NRtg/A (SOS-adjusted)
        # We use Unadjusted_NRtg as the closest analog to nba_api's NET_RATING for consistency.
        team_col = next((c for c in df.columns if "Team" in c), None)
        srs_col = next((c for c in df.columns
                        if "NRtg" in c and "Unadjusted" in c), None)
        if srs_col is None:
            srs_col = next((c for c in df.columns
                            if c.endswith("SRS") or c == "SRS"), None)
        if not srs_col or not team_col:
            print(f"  columns missing for {season}: {df.columns.tolist()}")
            continue
        sub = df[[team_col, srs_col]].copy()
        sub.columns = ["team_name", "srs"]
        # Strip asterisks and other markers
        sub["team_name"] = sub["team_name"].astype(str).str.replace("*", "", regex=False).str.strip()
        # Drop summary rows like "League Average"
        sub = sub[sub["team_name"].str.contains(r"[A-Z][a-z]", na=False)]
        # Map team names to abbreviations (inline to avoid module import path issues)
        TEAM_NAME_TO_ABBR_LOCAL = {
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
            "New Orleans Hornets": "NOP",
            "New York Knicks": "NYK", "Oklahoma City Thunder": "OKC",
            "Orlando Magic": "ORL", "Philadelphia 76ers": "PHI",
            "Phoenix Suns": "PHX", "Portland Trail Blazers": "POR",
            "Sacramento Kings": "SAC", "San Antonio Spurs": "SAS",
            "Toronto Raptors": "TOR", "Utah Jazz": "UTA",
            "Washington Wizards": "WAS",
        }
        sub["team_abbr"] = sub["team_name"].map(TEAM_NAME_TO_ABBR_LOCAL)
        unmapped = sub[sub["team_abbr"].isna()]
        if len(unmapped) > 0:
            print(f"  unmapped team names in {season}: {unmapped['team_name'].tolist()}")
        sub["season"] = season
        # Force srs numeric
        sub["srs"] = pd.to_numeric(sub["srs"], errors="coerce")
        frames.append(sub.dropna(subset=["srs"]))
        time.sleep(3)  # politeness

    if not frames:
        print("\nNothing pulled.")
        return

    out = pd.concat(frames, ignore_index=True)[["season", "team_abbr", "team_name", "srs"]]
    out = out.sort_values(["team_abbr", "season"]).reset_index(drop=True)
    out.to_csv(OUT_PATH, index=False)
    print(f"\nWrote {OUT_PATH}: {len(out)} rows")
    print(out.head().to_string())


if __name__ == "__main__":
    main()
