import feedparser
from .net import get as http_get

DEFAULTS = {"title": "title", "url": "link", "start": "published"}

def fetch_events(url, fields=None):
    fields = {**DEFAULTS, **(fields or {})}
    out = []
    for e in feedparser.parse(http_get(url).content).entries:
        def get(name):
            spec = fields.get(name)
            if isinstance(spec, list):
                return " ".join(str(e.get(k, "") or "") for k in spec).strip()
            return str(e.get(spec, "") or "") if spec else ""
        blob = (get("title") + " " + str(e.get("summary", ""))).lower()
        out.append({
            "title": get("title").strip(), "start": get("start") or None,
            "end": get("end") or None, "venue": get("venue"),
            "address": get("address"), "url": get("url") or url,
            "is_free": "free" in blob,
        })
    return out