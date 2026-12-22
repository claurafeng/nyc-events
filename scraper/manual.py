import csv, io, pathlib
from .net import get as http_get

def _read(source):
    if source.startswith("http"):
        return http_get(source).content.decode("utf-8-sig")
    p = pathlib.Path(source)
    return p.read_text(encoding="utf-8-sig") if p.exists() else ""

def fetch_events(source, fields=None):
    out = []
    for row in csv.DictReader(io.StringIO(_read(source))):
        g = lambda k: (row.get(k) or "").strip()
        if not g("title"):
            continue
        lat, lng = g("lat"), g("lng")
        out.append({
            "title": g("title"), "start": g("start") or None, "end": g("end") or None,
            "venue": g("venue"), "address": g("address"), "url": g("url"),
            "is_free": g("free").lower() in ("yes", "y", "true", "1", "free"),
            "categories": [c.strip() for c in g("categories").split("|") if c.strip()],
            "borough": g("borough"), "region_code": "",
            "coords": f"{lat},{lng}" if lat and lng else "",
        })
    return out