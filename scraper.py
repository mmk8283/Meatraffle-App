import json
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Central MN focused locations we care about
TARGET_CITIES = [
    "st. cloud", "sartell", "foley", "st. augusta", "santiago", "princeton",
    "milaca", "onamia", "elk river", "big lake", "monticello", "zimmerman",
    "buffalo", "north branch", "isanti", "aitkin", "brainerd", "pequot lakes",
    "little falls", "albertville", "clearwater", "annandale", "st. joseph"
]

BASE = "https://mnbarbingo.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; MNMeatRaffleBot/1.0; +https://github.com)"
}

def get_events():
    events = []
    seen = set()

    # Scrape the main meat raffle category pages
    urls = [
        f"{BASE}/cat/meat-raffle/",
        f"{BASE}/cat/meat-raffle/page/2/",
        f"{BASE}/cat/meat-raffle/page/3/",
        f"{BASE}/cat/meat-raffle/page/4/",
        f"{BASE}/loc/st-cloud-brainerd-lakes-area/",
        f"{BASE}/loc/st-cloud-brainerd-lakes-area/page/2/",
        f"{BASE}/loc/st-cloud-brainerd-lakes-area/page/3/",
    ]

    for url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=20)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")

            for item in soup.select(".citadela-item, article, .item"):
                title_el = item.select_one("h2, h3, .title, a")
                if not title_el:
                    continue
                title = title_el.get_text(strip=True)
                if not title or "meat raffle" in title.lower() and len(title) < 10:
                    continue

                # Extract city from title (usually "Name – City")
                city = ""
                if "–" in title or "-" in title:
                    parts = re.split(r"[–-]", title)
                    if len(parts) >= 2:
                        city = parts[-1].strip()
                        name = parts[0].strip()
                    else:
                        name = title
                else:
                    name = title

                text = item.get_text(" ", strip=True).lower()

                # Only keep central MN
                if not any(c in (city.lower() + " " + text) for c in TARGET_CITIES):
                    continue

                # Parse meat raffle days/times
                meat_info = ""
                for line in text.split("//"):
                    if "meat raffle" in line or "meat" in line and ("pm" in line or "am" in line):
                        meat_info = line.strip()
                        break

                day = "Varies"
                time = ""
                type_ = "meat"

                if meat_info:
                    # crude day extraction
                    days = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
                    found_days = [d.capitalize() for d in days if d in meat_info]
                    if found_days:
                        day = " & ".join(found_days)
                    # time
                    tm = re.search(r"(\d{1,2}:\d{2}\s*[ap]m|\d{1,2}\s*[ap]m)", meat_info, re.I)
                    if tm:
                        time = tm.group(1).upper().replace(" ", "")

                if "virtual racing" in text or "horse" in text or "racing" in text:
                    type_ = "both"

                key = f"{name}|{city}".lower()
                if key in seen:
                    continue
                seen.add(key)

                # Rough lat/lng by city (good enough for map)
                coords = city_coords(city)
                if not coords:
                    continue

                events.append({
                    "name": name,
                    "city": city or "Central MN",
                    "type": type_,
                    "day": day,
                    "time": time or "Check site",
                    "lat": coords[0],
                    "lng": coords[1],
                    "note": f"Source: mnbarbingo.com • Updated {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                })
        except Exception as e:
            print(f"Error on {url}: {e}")

    return events

def city_coords(city):
    c = city.lower().strip()
    lookup = {
        "st. cloud": (45.557, -94.163),
        "sartell": (45.622, -94.206),
        "foley": (45.665, -93.909),
        "st. augusta": (45.458, -94.198),
        "santiago": (45.548, -93.918),
        "princeton": (45.570, -93.582),
        "milaca": (45.756, -93.655),
        "onamia": (46.071, -93.667),
        "elk river": (45.304, -93.567),
        "big lake": (45.333, -93.746),
        "monticello": (45.305, -93.794),
        "zimmerman": (45.443, -93.590),
        "buffalo": (45.172, -93.875),
        "north branch": (45.511, -92.980),
        "isanti": (45.491, -93.247),
        "aitkin": (46.533, -93.709),
        "brainerd": (46.358, -94.201),
        "pequot lakes": (46.603, -94.311),
        "little falls": (45.976, -94.362),
        "albertville": (45.238, -93.654),
        "clearwater": (45.419, -94.049),
        "annandale": (45.263, -94.124),
        "st. joseph": (45.565, -94.318),
    }
    for k, v in lookup.items():
        if k in c:
            return v
    return None

if __name__ == "__main__":
    events = get_events()
    # Always keep a fallback set if scrape is thin
    if len(events) < 5:
        print("Scrape thin, using fallback data")
        # Minimal fallback so the map never goes empty
        events = [
            {"name": "Lincoln Depot Bar & Grill", "city": "St. Cloud", "type": "both", "day": "Sunday", "time": "1:00 PM", "lat": 45.557, "lng": -94.163, "note": "Fallback data"},
            {"name": "Stone Creek Golf Course & Bar", "city": "Foley", "type": "meat", "day": "Wednesday", "time": "6:00 PM", "lat": 45.665, "lng": -93.909, "note": "Fallback data"},
            {"name": "Bailey Rays Roadhouse", "city": "Santiago", "type": "meat", "day": "Sunday", "time": "3:00 PM", "lat": 45.548, "lng": -93.918, "note": "Fallback data"},
        ]

    with open("data.json", "w") as f:
        json.dump(events, f, indent=2)
    print(f"Wrote {len(events)} events to data.json")
