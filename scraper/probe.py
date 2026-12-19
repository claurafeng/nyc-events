import sys, requests, feedparser

HEADERS = {"User-Agent": "nyc-events-bot/0.1 (contact: you@example.com)"}

def first_list(data):
    if isinstance(data, list): return data
    if isinstance(data, dict):
        for v in data.values():
            found = first_list(v)
            if found: return found
    return []

url = sys.argv[1]
r = requests.get(url, headers=HEADERS, timeout=30)
r.raise_for_status()
if r.text.lstrip().startswith(("{", "[")):
    items = [x for x in first_list(r.json()) if isinstance(x, dict)]
    kind = "json"
else:
    items = [dict(e) for e in feedparser.parse(r.content).entries]
    kind = "feed"
print(kind, "-", len(items), "records")
for item in items[:2]:
    print(item)
    print()