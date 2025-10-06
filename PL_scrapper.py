"""
pl_arsenal_stats_api.py
Fetch Arsenal team-level stats from Premier League's JSON endpoints (pulselive).
Outputs: arsenal_pl_stats_2012_2024_api.csv
"""
import time
import requests
import pandas as pd
import json

BASE = "https://footballapi.pulselive.com/football"
HEADERS = {
    "Origin": "https://www.premierleague.com",
    "Referer": "https://www.premierleague.com",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # content-type not necessary for GET but can be included if needed
}

# Seasons you asked for
SEASONS = [
    "2012/13","2013/14","2014/15","2015/16","2016/17",
    "2017/18","2018/19","2019/20","2020/21","2021/22","2022/23","2023/24"
]

OUT_CSV = "arsenal_pl_stats_2012_2024_api.csv"

# ---------- helper utilities ----------
def get_compseason_map():
    """
    Returns dict: label (e.g. '2023/24' or '2019/20') -> compSeason id (int)
    """
    url = f"{BASE}/competitions/1/compseasons"
    params = {"page": 0, "pageSize": 300}  # big pageSize to include historical seasons
    r = requests.get(url, headers=HEADERS, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    mapping = {}
    for item in data.get("content", []):
        # item typically contains 'label' (e.g. "2019/20") and 'id'
        lbl = item.get("label") or item.get("season") or item.get("name")
        cid = item.get("id")
        if lbl and cid is not None:
            mapping[str(lbl).strip()] = int(cid)
    return mapping

def find_team_id_for_season(compseason_id, team_name="Arsenal"):
    """
    Returns team_id for given compseason. If not found, returns None.
    """
    url = f"{BASE}/teams"
    params = {
        "pageSize": 200,
        "page": 0,
        "compSeasons": compseason_id,
        "altIds": "true",
        "comps": 1
    }
    r = requests.get(url, headers=HEADERS, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    for t in data.get("content", []):
        # Try a few fields for the name
        candidates = []
        # common keys used in responses
        candidates.append(t.get("name"))
        # sometimes there's nested club info
        club = t.get("club") or {}
        candidates.append(club.get("name"))
        candidates.append(t.get("shortName"))
        candidates.append(t.get("teamName"))
        # filter None and try match
        for c in candidates:
            if c and team_name.lower() in c.lower():
                # team id might be top-level 'id' or club id
                tid = t.get("id") or club.get("id")
                if tid:
                    return int(tid)
    return None

def get_team_stats(team_id, compseason_id):
    """
    Calls: /football/stats/team/{team_id}
    Returns: dict of stat_name -> stat_value
    """
    url = f"{BASE}/stats/team/{team_id}"
    params = {"comps": 1, "compSeasons": compseason_id, "altIds": "true"}
    r = requests.get(url, headers=HEADERS, params=params, timeout=20)
    r.raise_for_status()
    j = r.json()

    # The endpoint usually returns a top-level 'stats' list for the team
    stats_list = j.get("stats") or j.get("teamStats") or j.get("content") or []
    out = {}
    if isinstance(stats_list, dict):
        # sometimes nested
        stats_list = stats_list.get("stats", [])

    for s in stats_list:
        # flexible extraction of label and value
        label = (s.get("name") or s.get("label") or s.get("displayName") or s.get("key") or s.get("id"))
        val = None
        # many responses use 'value' key
        if "value" in s and s["value"] is not None:
            val = s["value"]
        # alternative nested value shapes
        elif isinstance(s.get("stat"), (str, int, float)):
            val = s.get("stat")
        elif isinstance(s.get("value"), dict):
            # sometimes 'value' is nested with display formats
            v = s.get("value")
            val = v.get("displayValue") or v.get("text") or v.get("label") or v.get("value")
        # last resort: stringify the object
        if val is None:
            # try to find any numeric-looking key
            for k in ("displayName","displayValue","text","label"):
                if k in s:
                    val = s[k]
                    break
        # normalize label/value to strings
        if label:
            out[str(label).strip()] = ("" if val is None else str(val).strip())
    return out

# ---------- main ----------
def main():
    comp_map = get_compseason_map()
    if not comp_map:
        raise SystemExit("Could not fetch competition seasons mapping (compseasons).")

    # print available seasons (optional)
    print("Found compSeasons (sample):", list(comp_map.items())[:8])

    rows = []
    for season in SEASONS:
        print(f"\n=== Season: {season} ===")
        # robust match: try exact label, else try variants
        comp_id = comp_map.get(season)
        if comp_id is None:
            # try variant 2012/2013 vs 2012/13
            alt = season.replace("/","/")  # trivial but placeholder for more transforms
            comp_id = comp_map.get(alt)
        if comp_id is None:
            # try removing spaces or full-year style
            alt2 = season.replace("/","/")  # keep simple; most sites use 'YYYY/YY'
            comp_id = comp_map.get(alt2)

        if comp_id is None:
            print(f" - WARNING: compSeason id for '{season}' not found. Skipping.")
            continue

        print(f" - compSeason id = {comp_id}")

        # find team id for Arsenal in that season
        team_id = find_team_id_for_season(comp_id, team_name="Arsenal")
        if team_id is None:
            # fallback: many clients use club id 3 for Arsenal on the public pages; try 3
            print(" - Could not find Arsenal id for season via teams endpoint, trying ID=3 fallback")
            team_id = 3

        print(f" - Using team_id = {team_id} to fetch stats")

        try:
            stats = get_team_stats(team_id, comp_id)
        except Exception as e:
            print(f" - Error fetching stats for season {season}: {e}")
            # polite wait and continue
            time.sleep(1.0)
            continue

        # include season label
        stats["season"] = season
        stats["team_id"] = team_id
        rows.append(stats)

        # polite sleep to avoid overloading
        time.sleep(0.7)

    if not rows:
        raise SystemExit("No rows collected.")

    # unify columns
    all_keys = set()
    for r in rows:
        all_keys.update(r.keys())

    cols = ["season"] + sorted(k for k in all_keys if k != "season")
    df = pd.DataFrame([{c: r.get(c, "") for c in cols} for r in rows], columns=cols)
    df.to_csv(OUT_CSV, index=False)
    print(f"\nSaved {len(df)} rows to {OUT_CSV}")
    print(df.head(6))


if __name__ == "__main__":
    main()
