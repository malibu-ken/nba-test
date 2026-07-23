print("Starting Script")

import pandas as pd
import requests
from curl_cffi import requests as cr
from nba_api.stats.library.http import NBAStatsHTTP

session = cr.Session(impersonate="chrome120")
session.get("https://www.nba.com/stats/", timeout=20)  # warmup
NBAStatsHTTP.get_session = lambda self: session
print("Imported libraries")


def get_hustle(year, ps=False):
    """Fetch hustle statistics from NBA.com Stats API.
    
    Args:
        year: Season ending year (e.g., 2025 for 2024-25 season)
        ps: Boolean, True for playoffs, False for regular season
    """
    stype = "Playoffs" if ps else "Regular%20Season"
    season = str(year-1) + '-' + str(year)[-2:]
    
    # NBA.com Stats API endpoint
    url = (
        'https://stats.nba.com/stats/leaguehustlestatsplayer'
        '?College=&Conference=&Country=&DateFrom=&DateTo=&Division='
        '&DraftPick=&DraftYear=&GameScope=&Height=&ISTRound='
        '&LastNGames=0&LeagueID=00&Location=&Month=0'
        '&OpponentTeamID=0&Outcome=&PORound=0&PaceAdjust=N'
        f'&PerMode=Totals&PlayerExperience=&PlayerPosition='
        f'&PlusMinus=N&Rank=N&Season={season}&SeasonSegment='
        f'&SeasonType={stype}&TeamID=0&VsConference=&VsDivision=&Weight='
    )
    
    # Required headers for NBA.com API
    headers = {
        "Host": "stats.nba.com",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:72.0) Gecko/20100101 Firefox/72.0",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Referer": "https://stats.nba.com/",
        "Origin": "https://www.nba.com",
        "x-nba-stats-origin": "stats",
        "x-nba-stats-token": "true",
    }
    
    # Make the request

    import time

    for attempt in range(5):
        try:
            response = session.get(
                url,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            break

        except Exception as e:
            print(f"Attempt {attempt+1} failed: {e}")

            if attempt == 4:
                raise

            time.sleep(2 ** attempt)
    json_data = response.json()
    
    # Extract data from JSON response
    data = json_data["resultSets"][0]["rowSet"]
    columns = json_data["resultSets"][0]["headers"]
    
    # Create DataFrame
    df = pd.DataFrame(data, columns=columns)
    df['year'] = year
    
    return df

# Collect 2024-25 regular season hustle stats
df = get_hustle(2025, ps=False)
if df is None:
    print("Failed to retrieve data.")
else:
    print(df.head())
    print(f"\nCollected {len(df)} players")
    print(f"\nColumns: {df.columns.tolist()}")

    print(df.shape)
    print(df.head())

    # Save to CSV
    df.to_csv('hustle_2025.csv', index=False)