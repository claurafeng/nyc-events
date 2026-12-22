import json, hashlib, re, pathlib, datetime as dt
from zoneinfo import ZoneInfo
import dateparser
from . import jsonld, feed, json_api, manual

NYC = ZoneInfo("America/New_York")
OUT = pathlib.Path("site/data/events.json")
MAX_UNSEEN_DAYS = 3   # drop events a source hasn't listed for this many days

READERS = {"jsonld": jsonld.fetch_events,
           "feed": feed.fetch_events,
           "json": json_api.fetch_events,
           "manual": manual.fetch_events}

SOURCES = [
    {"kind": "feed", "name": "NYC Parks",
     "url": "https://www.nycgovparks.org/xml/events_300_rss.xml",
     "fields": {"title": "title", "url": "link",
                "start": ["event_startdate", "event_starttime"],
                "end": ["event_enddate", "event_endtime"],
                "venue": "event_location", "address": "event_parknames",
                "categories": "event_categories", "region_code": "event_parkids",
                "coords": "event_coordinates"}},
    # {"kind": "json", "url": "https://data.cityofnewyork.us/resource/tvpp-9vvx.json", "fields": {}},
    {"kind": "manual", "name": "Curated",
     "url": "https://docs.google.com/spreadsheets/d/e/2PACX-1vRlcx5sRIaaBjSA_FBvXZG0CWcxnpYsHeGg0WFNXjbg3RRBeoGuz8oIF846iyob_oldNgEHuVsevuXU/pub?gid=0&single=true&output=csv",
     "fields": {}},
]

BOROUGHS = {"M": "Manhattan", "B": "Brooklyn", "Q": "Queens", "X": "Bronx", "R": "Staten Island"}

CATEGORIES = {"Market": ["flea", "market", "smorgasburg"],
              "Pop-up": ["pop-up", "popup"],
              "Free": ["free"],
              "Food": ["tasting", "food", "brunch"]}

def parse(s):
    return dateparser.parse(s, settings={"TIMEZONE": "America/New_York",
        "RETURN_AS_TIMEZONE_AWARE": True}) if s else None

def categorize(title):
    t = title.lower()
    return next((c for c, kws in CATEGORIES.items() if any(k in t for k in kws)), "Other")

def borough_from(code):
    m = re.match(r"\s*([A-Za-z])", code or "")
    return BOROUGHS.get(m.group(1).upper(), "") if m else ""

def parse_coords(s):
    try:
        lat, lng = [float(x) for x in s.split(",")]
        return lat, lng
    except Exception:
        return None, None

def make_id(title, start, venue):
    key = re.sub(r"\W+", "", f"{title}{start:%Y-%m-%d}{venue}".lower())
    return hashlib.sha1(key.encode()).hexdigest()[:12]

def end_of_day(d):
    return d.astimezone(NYC).replace(hour=23, minute=59, second=59, microsecond=0)

def run():
    now = dt.datetime.now(NYC)
    today = now.date()
    old = {e["id"]: e for e in json.loads(OUT.read_text())} if OUT.exists() else {}
    for s in SOURCES:
        url = s["url"]
        try: raw = READERS[s["kind"]](url, s.get("fields"))
        except Exception as ex:
            print("FAILED", url, ex); continue
        print(url, "->", len(raw), "events")   # 0 events = scraper probably broke
        for r in raw:
            start = parse(r["start"])
            if not (r["title"] and start): continue
            end = parse(r["end"])
            if end is None or end < start:
                end = end_of_day(start)               # no end time: lasts all day
            elif end.astimezone(NYC).hour == 0 and end.astimezone(NYC).minute == 0:
                end = end_of_day(end)                 # date-only end: lasts all day
            eid = make_id(r["title"], start, r["venue"])
            lat, lng = parse_coords(r.get("coords"))
            old[eid] = {
                "id": eid, "title": r["title"], "start": start.isoformat(),
                "end": end.isoformat(), "venue": r["venue"], "address": r["address"],
                "url": r["url"], "is_free": r["is_free"],
                "categories": r.get("categories") or [categorize(r["title"])],
                "borough": r.get("borough") or borough_from(r.get("region_code")),
                "lat": lat, "lng": lng,
                "source": url, "source_name": s.get("name", ""),
                "curated": s["kind"] == "manual", "last_seen": today.isoformat(),
            }
    cutoff = now.replace(hour=0, minute=0, second=0, microsecond=0)
    def alive(e):
        unseen = (today - dt.date.fromisoformat(e.get("last_seen", today.isoformat()))).days
        return dt.datetime.fromisoformat(e["end"]) > cutoff and unseen <= MAX_UNSEEN_DAYS
    keep = [e for e in old.values() if alive(e)]
    keep.sort(key=lambda e: e["start"])
    print(f"dropped {len(old) - len(keep)} past or stale events, keeping {len(keep)}")
    print(f"with borough: {sum(1 for e in keep if e['borough'])} of {len(keep)}")
    new = json.dumps(keep, indent=1)
    if not OUT.exists() or OUT.read_text() != new:   # only write on change
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(new)

if __name__ == "__main__":
    run()