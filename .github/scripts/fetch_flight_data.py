#!/usr/bin/env python3
"""Fetch live data for the profile artwork. Each source is independent: if one
fails, its previous JSON file is kept and the other still updates.

  contributions.json  public GitHub contribution calendar (GraphQL, needs GH_TOKEN)
  metar.json          latest METAR for Naples Capodichino, LIRN (aviationweather.gov)

Usage: GH_TOKEN=... python3 fetch_flight_data.py OUT_DIR
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER = "Denis7Kom"
STATION = "LIRN"
UA = "Denis7Kom-profile-artwork/1.0 (+https://github.com/Denis7Kom/Denis7Kom)"
METAR_URLS = [  # aviationweather.gov Data API; asks for low frequency and a custom user agent
    f"https://aviationweather.gov/api/data/metar?ids={STATION}&format=raw",
    f"https://aviationweather.gov/api/site/metar?ids={STATION}&format=raw",
]

def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")

def contributions():
    token = os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("GH_TOKEN is not set")
    q = ('query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{'
         'totalContributions weeks{contributionDays{date contributionCount}}}}}}')
    body = json.dumps({"query": q, "variables": {"login": USER}}).encode()
    res = json.loads(get("https://api.github.com/graphql", body,
                         {"Authorization": f"bearer {token}", "Content-Type": "application/json"}))
    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]
    days = [d["date"] for w in cal["weeks"] for d in w["contributionDays"]]
    return {"user": USER, "total": cal["totalContributions"], "from": days[0], "to": days[-1], "weeks": weeks}

def metar():
    last = None
    for url in METAR_URLS:
        try:
            raw = " ".join(get(url).split())
            if raw.startswith(STATION) or f" {STATION} " in f" {raw} ":
                return {"station": STATION, "raw": raw,
                        "fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
            last = RuntimeError(f"unexpected response from {url!r}: {raw[:80]!r}")
        except Exception as e:  # try the next endpoint
            last = e
    raise last or RuntimeError("no METAR")

def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name, fn in (("contributions", contributions), ("metar", metar)):
        try:
            data = fn()
            (out / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
            print(f"{name}: updated")
        except Exception as e:
            failed += 1
            print(f"{name}: kept previous data ({type(e).__name__}: {e})", file=sys.stderr)
    sys.exit(1 if failed == 2 else 0)

if __name__ == "__main__":
    main()
