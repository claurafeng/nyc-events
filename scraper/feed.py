import re, feedparser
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
        title = get("title").strip()
        cats = [c.strip() for c in get("categories").split("|") if c.strip()]
        blob = " ".join([title, str(e.get("summary", "")), " ".join(cats)]).lower()
        out.append({
            "title": title, "start": get("start") or None, "end": get("end") or None,
            "venue": get("venue"), "address": get("address"), "url": get("url") or url,
            "is_free": bool(re.search(r"\bfree\b", blob)),
            "categories": cats, "region_code": get("region_code"), "coords": get("coords"),
        })
    return out