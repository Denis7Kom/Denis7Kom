#!/usr/bin/env python3
"""Fetch live data for the profile artwork. Each source is independent: if one
fails, its previous JSON file is kept and the other still updates.

  contributions.json  public GitHub contribution calendar (GraphQL, needs GH_TOKEN)
  metar.json          latest METAR for Naples Capodichino, LIRN (aviationweather.gov)
  stats.json          12-month activity, stars, public repos and language mix (GraphQL, needs GH_TOKEN)
  vatsim.json         VATSIM hours, live connection and last session (api/data.vatsim.net)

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
VATSIM_CID = 1942713
VATSIM_API = f"https://api.vatsim.net/v2/members/{VATSIM_CID}"
VATSIM_FEED = "https://data.vatsim.net/v3/vatsim-data.json"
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

def stats():
    """Activity of the last 12 months and the language mix of public, non-fork repositories by code size."""
    token = os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("GH_TOKEN is not set")
    q = ('query($login:String!){user(login:$login){contributionsCollection{totalCommitContributions '
         'totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions}} '
         'repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount '
         'languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}')
    body = json.dumps({"query": q, "variables": {"login": USER}}).encode()
    res = json.loads(get("https://api.github.com/graphql", body,
                         {"Authorization": f"bearer {token}", "Content-Type": "application/json"}))
    u = res["data"]["user"]
    cc, repos = u["contributionsCollection"], u["repositories"]
    langs = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {"user": USER, "basis": "bytes",
            "contributions": cc["contributionCalendar"]["totalContributions"],
            "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
            "issues": cc["totalIssueContributions"],
            "stars": sum(r["stargazerCount"] for r in repos["nodes"]), "repos": repos["totalCount"],
            "languages": sorted(([k, v] for k, v in langs.items()), key=lambda kv: -kv[1]),
            "fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}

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

def vatsim():
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    stats = json.loads(get(f"{VATSIM_API}/stats"))
    out = {"cid": VATSIM_CID, "pilot_hours": round(stats.get("pilot") or 0, 1),
           "atc_hours": round(stats.get("atc") or 0, 1), "online": None, "last": None, "fetched": now}
    feed = json.loads(get(VATSIM_FEED))
    for p in feed.get("pilots", []):
        if p.get("cid") == VATSIM_CID:
            fp = p.get("flight_plan") or {}
            out["online"] = {"type": "pilot", "callsign": p["callsign"], "dep": fp.get("departure"),
                             "arr": fp.get("arrival"), "aircraft": fp.get("aircraft_short"),
                             "altitude": p.get("altitude"), "groundspeed": p.get("groundspeed")}
    for c in feed.get("controllers", []):
        if c.get("cid") == VATSIM_CID and c.get("facility", 0) > 0:  # facility 0 = observer
            out["online"] = {"type": "atc", "callsign": c["callsign"], "frequency": c.get("frequency")}
    try:  # last finished session, with the route of its flight plan when there is one
        hist = json.loads(get(f"{VATSIM_API}/history?limit=1")).get("items") or []
        if hist:
            h = hist[0]
            out["last"] = {"callsign": h["callsign"], "type": "pilot" if h.get("type") == 1 else "atc",
                           "start": h["start"], "end": h["end"]}
            for fp in json.loads(get(f"{VATSIM_API}/flightplans")):
                if fp.get("connection_id") == h["id"]:
                    out["last"].update(dep=fp.get("dep"), arr=fp.get("arr"),
                                       aircraft=(fp.get("aircraft") or "").split("/")[0] or None)
                    break
    except Exception as e:  # history is optional
        print(f"vatsim history: skipped ({type(e).__name__}: {e})", file=sys.stderr)
    return out

def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    sources = (("contributions", contributions), ("stats", stats), ("metar", metar), ("vatsim", vatsim))
    for name, fn in sources:
        try:
            data = fn()
            (out / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
            print(f"{name}: updated")
        except Exception as e:
            failed += 1
            print(f"{name}: kept previous data ({type(e).__name__}: {e})", file=sys.stderr)
    sys.exit(1 if failed == len(sources) else 0)

if __name__ == "__main__":
    main()
