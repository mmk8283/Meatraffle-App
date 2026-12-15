import json
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime

BASE = "https://mnbarbingo.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; MNMeatRaffleBot/1.0; +https://github.com)"
}

def get_events():
    events = []
    seen = set()

    urls = []
    for page in range(1, 10):
        if page == 1:
            urls.append(f"{BASE}/cat/meat-raffle/")
        else:
            urls.append(f"{BASE}/cat/meat-raffle/page/{page}/")

    urls += [
        f"{BASE}/loc/minneapolis-st-paul-metro/",
        f"{BASE}/loc/st-cloud-brainerd-lakes-area/",
        f"{BASE}/loc/duluth-north-shore/",
        f"{BASE}/loc/rochester-southeast/",
    ]

    for url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=25)
            if r.status_