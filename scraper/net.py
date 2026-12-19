import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

HEADERS = {"User-Agent": "nyc-events-bot/0.1 (contact: you@example.com)"}

def get(url, timeout=30):
    s = requests.Session()
    retry = Retry(total=3, backoff_factor=2, status_forcelist=[429, 500, 502, 503, 504])
    s.mount("https://", HTTPAdapter(max_retries=retry))
    r = s.get(url, headers=HEADERS, timeout=timeout)
    r.raise_for_status()
    return r