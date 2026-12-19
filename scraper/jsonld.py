import json, requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "nyc-events-bot/0.1 (contact: claurafeng1@gmail.com)"}

def _walk(node):
    if isinstance(node, list):
        for n in node: yield from _walk(n)
    elif isinstance(node, dict):
        yield node
        for v in node.get("@graph", []): yield from _walk(v)

def fetch_events(url):
    html = requests.get(url, headers=HEADERS, timeout=20).text
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for tag in soup.find_all("script", type="application/ld+json"):
        try: data = json.loads(tag.string or "")
        except json.JSONDecodeError: continue
        for n in _walk(data):
            t = n.get("@type")
            if t == "Event" or (isinstance(t, list) and "Event" in t):
                loc = n.get("location") or {}
                if isinstance(loc, list): loc = loc[0]
                addr = loc.get("address", "")
                if isinstance(addr, dict):
                    addr = " ".join(str(addr.get(k, "")) for k in
                        ("streetAddress", "addressLocality", "postalCode"))
                offers = n.get("offers") or {}
                if isinstance(offers, list): offers = offers[0] if offers else {}
                out.append({
                    "title": n.get("name", "").strip(),
                    "start": n.get("startDate"), "end": n.get("endDate"),
                    "venue": loc.get("name", ""), "address": addr,
                    "url": n.get("url") or url,
                    "is_free": str(offers.get("price", "")) in ("0", "0.0", "0.00"),
                })
    return out