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

def vatsim(previous=None):
    """Use the public network feed as the authority for presence.

    Flight phases are estimates from groundspeed and consecutive altitudes, not
    statuses published by VATSIM. History is optional and kept on failures.
    """
    previous = previous or {}
    out = {"cid": VATSIM_CID, "online": None, "last": previous.get("last"),
           "source_error": False, "history_pending": bool(previous.get("history_pending"))}
    try:
        feed = json.loads(get(VATSIM_FEED))
        if not isinstance(feed.get("pilots"), list) or not isinstance(feed.get("controllers"), list):
            raise ValueError("invalid VATSIM feed")
        for p in feed["pilots"]:
            if p.get("cid") != VATSIM_CID:
                continue
            fp = p.get("flight_plan") or {}
            on = {"type": "pilot", "callsign": p.get("callsign"),
                  "dep": fp.get("departure"), "arr": fp.get("arrival"),
                  "aircraft": fp.get("aircraft_short"), "altitude": p.get("altitude"),
                  "groundspeed": p.get("groundspeed"), "logon_time": p.get("logon_time"),
                  "sample_time": p.get("last_updated")}
            on["phase"] = pilot_phase(on, previous.get("online"))
            out["online"] = on
            break
        if not out["online"]:
            for c in feed["controllers"]:
                if c.get("cid") == VATSIM_CID:
                    out["online"] = {"type": "atc" if c.get("facility", 0) > 0 else "observer",
                                     "callsign": c.get("callsign"), "frequency": c.get("frequency")}
                    break
    except Exception as e:
        out["source_error"] = True
        print(f"vatsim feed unavailable: {type(e).__name__}: {e}", file=sys.stderr)
        return out
    # Query history only on an offline transition or when no history is cached.
    if not out["online"] and (previous.get("online") or previous.get("source_error") or previous.get("history_pending") or not out["last"] or out["last"].get("type") != "pilot"):
        try:
            hist = json.loads(get(f"{VATSIM_API}/history?limit=100")).get("items") or []
            h = next((h for h in hist if h.get("type") == 1 and h.get("end")), None)
            if h:
                last = {"callsign": h.get("callsign"), "type": "pilot", "start": h.get("start"), "end": h["end"]}
                for fp in json.loads(get(f"{VATSIM_API}/flightplans")):
                    if fp.get("connection_id") == h.get("id"):
                        last.update(dep=fp.get("dep"), arr=fp.get("arr"),
                                    aircraft=(fp.get("aircraft") or "").split("/")[0] or None)
                        break
                out["last"] = last
                out["history_pending"] = False
            else:
                out["history_pending"] = True
        except Exception as e:
            out["history_pending"] = True
            print(f"vatsim history: kept previous ({type(e).__name__}: {e})", file=sys.stderr)
    return out


def pilot_phase(current, previous):
    speed = current.get("groundspeed")
    if not isinstance(speed, (int, float)) or speed < 0:
        return "ONLINE"
    if speed < 50:
        return "ON GROUND"
    if previous and previous.get("type") == "pilot" and current.get("logon_time") and current.get("logon_time") == previous.get("logon_time"):
        try:
            now = datetime.fromisoformat(current["sample_time"].replace("Z", "+00:00"))
            before = datetime.fromisoformat(previous["sample_time"].replace("Z", "+00:00"))
            seconds = (now - before).total_seconds()
            if 60 <= seconds <= 1200:
                rate = (float(current["altitude"]) - float(previous["altitude"])) * 60 / seconds
                if rate >= 300:
                    return "CLIMBING"
                if rate <= -300:
                    return "DESCENDING"
                return "CRUISING"
        except (KeyError, ValueError, TypeError):
            pass
    return "ONLINE"

def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    requested = set(sys.argv[2:]) or {"contributions", "stats", "metar", "vatsim"}
    sources = {"contributions": contributions, "stats": stats, "metar": metar, "vatsim": vatsim}
    unknown = requested - sources.keys()
    if unknown:
        sys.exit(f"Unknown sources: {', '.join(sorted(unknown))}")
    failed = 0
    for name in sorted(requested):
        try:
            path = out / f"{name}.json"
            if name == "vatsim":
                try:
                    previous = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    previous = {}
                data = vatsim(previous)
            else:
                data = sources[name]()
            path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
            print(f"{name}: updated")
        except Exception as e:
            failed += 1
            print(f"{name}: kept previous data ({type(e).__name__}: {e})", file=sys.stderr)
    sys.exit(1 if failed == len(requested) else 0)

if __name__ == "__main__":
    main()
