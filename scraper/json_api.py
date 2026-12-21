from .net import get as http_get

def first_list(data):
    if isinstance(data, list): return data
    if isinstance(data, dict):
        for v in data.values():
            found = first_list(v)
            if found: return found
    return []

def dig(rec, path):
    for part in path.split("."):
        if not isinstance(rec, dict): return ""
        rec = rec.get(part, "")
    return rec

def value(rec, spec):   # spec is one key, or a list of keys joined with spaces
    if not spec: return ""
    if isinstance(spec, list):
        return " ".join(str(dig(rec, p)) for p in spec).strip()
    return str(dig(rec, spec) or "")

def fetch_events(url, fields=None):
    fields = fields or {}
    r = http_get(url)
    out = []
    for rec in first_list(r.json()):
        if not isinstance(rec, dict): continue
        title = value(rec, fields.get("title")).strip()
        cats = [c.strip() for c in value(rec, fields.get("categories")).split("|") if c.strip()]
        out.append({
            "title": title, "start": value(rec, fields.get("start")) or None,
            "end": value(rec, fields.get("end")) or None,
            "venue": value(rec, fields.get("venue")),
            "address": value(rec, fields.get("address")),
            "url": value(rec, fields.get("url")) or url,
            "is_free": "free" in title.lower(),
            "categories": cats, "region_code": value(rec, fields.get("region_code")),
            "coords": value(rec, fields.get("coords")),
        })
    return out