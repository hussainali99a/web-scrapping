import requests
import pandas as pd
from tqdm import tqdm
import time

BASE_URL = "https://footballapi.pulselive.com/football/fixtures"

HEADERS = {
    "origin": "https://www.premierleague.com",
    "referer": "https://www.premierleague.com/",
    "user-agent": "Mozilla/5.0"
}

SEASONS = {
"2010/11":20,
"2011/12":21,
"2012/13":22,
"2013/14":23,
"2014/15":24,
"2015/16":25,
"2016/17":26,
"2017/18":27,
"2018/19":210,
"2019/20":274,
"2020/21":363,
"2021/22":418,
"2022/23":489,
"2023/24":578,
"2024/25":624,
"2025/26":719
}

def scrape_season(season, season_id):

    params = {
        "comp": 1,
        "compSeasons": season_id,
        "pageSize": 1000
    }

    r = requests.get(BASE_URL, headers=HEADERS, params=params)

    data = r.json()

    matches = data.get("content", [])

    rows = []

    for m in matches:

        rows.append({

            "season": season,

            "match_id": m.get("id"),

            "date": m.get("kickoff", {}).get("label"),

            "home_team": m.get("teams", [{}])[0].get("team", {}).get("name"),

            "away_team": m.get("teams", [{},{}])[1].get("team", {}).get("name"),

            "home_score": m.get("teams", [{}])[0].get("score"),

            "away_score": m.get("teams", [{},{}])[1].get("score"),

            "stadium": m.get("ground", {}).get("name")

        })

    return rows


def scrape_all():

    dataset = []

    for season, sid in tqdm(SEASONS.items()):

        try:

            rows = scrape_season(season, sid)

            dataset.extend(rows)

            time.sleep(0.5)

        except Exception as e:

            print("Error:", season, e)

    df = pd.DataFrame(dataset)

    df.to_csv("premier_league_matches_2010_2026.csv", index=False)

    print("Match dataset created")


if __name__ == "__main__":

    scrape_all()