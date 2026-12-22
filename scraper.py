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

    # Statewide: scrape all meat raffle category pages + more locations
    urls = []
    for page in range(1, 10):
        if page == 1:
            urls.append(f"{BASE}/cat/meat-raffle/")
        else:
            urls.append(f"{BASE}/cat/meat-raffle/page/{page}/")

    # Also hit a few regional pages for better coverage
    urls += [
        f"{BASE}/loc/minneapolis-st-paul-metro/",
        f"{BASE}/loc/st-cloud-brainerd-lakes-area/",
        f"{BASE}/loc/duluth-north-shore/",
        f"{BASE}/loc/rochester-southeast/",
    ]

    for url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=25)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "html.parser")

            for item in soup.select(".citadela-item, article, .item, .post"):
                title_el = item.select_one("h2, h3, .title, a")
                if not title_el:
                    continue
                title = title_el.get_text(strip=True)
                if not title or len(title) < 5:
                    continue

                city = ""
                name = title
                if "–" in title or " - " in title:
                    parts = re.split(r"[–-]", title)
                    if len(parts) >= 2:
                        name = parts[0].strip()
                        city = parts[-1].strip()

                text = item.get_text(" ", strip=True).lower()

                meat_info = ""
                for line in text.split("//"):
                    if "meat raffle" in line:
                        meat_info = line.strip()
                        break

                if not meat_info:
                    continue

                day = "Varies"
                time = ""
                type_ = "meat"

                days = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
                found_days = [d.capitalize() for d in days if d in meat_info]
                if found_days:
                    day = " & ".join(found_days)

                tm = re.search(r"(\d{1,2}:\d{2}\s*[ap]m|\d{1,2}\s*[ap]m)", meat_info, re.I)
                if tm:
                    time = tm.group(1).upper().replace(" ", "")

                if any(x in text for x in ["virtual racing", "horse", "racing", "pig race"]):
                    type_ = "both"

                # Clean city of scraped junk
                city = re.sub(r'Click for More.*', '', city, flags=re.I).strip()

                key = f"{name}|{city}".lower()
                if key in seen:
                    continue
                seen.add(key)

                coords = city_coords(city)
                if not coords:
                    # Try to extract from page if available later; skip for now
                    continue

                events.append({
                    "name": name,
                    "city": city or "Minnesota",
                    "type": type_,
                    "day": day,
                    "time": time or "See listing",
                    "lat": coords[0],
                    "lng": coords[1],
                    "note": f"mnbarbingo.com • Updated {datetime.now().strftime('%Y-%m-%d')}"
                })
        except Exception as e:
            print(f"Error on {url}: {e}")

    return events

def city_coords(city):
    if not city:
        return None
    c = city.lower().strip()
    # Expanded statewide lookup (add more as needed)
    lookup = {
        "minneapolis": (44.977, -93.265),
        "st. paul": (44.953, -93.090),
        "saint paul": (44.953, -93.090),
        "st. cloud": (45.557, -94.163),
        "sartell": (45.622, -94.206),
        "foley": (45.665, -93.909),
        "princeton": (45.570, -93.582),
        "elk river": (45.304, -93.567),
        "big lake": (45.333, -93.746),
        "monticello": (45.305, -93.794),
        "buffalo": (45.172, -93.875),
        "duluth": (46.786, -92.101),
        "rochester": (44.012, -92.480),
        "mankato": (44.163, -93.999),
        "brainerd": (46.358, -94.201),
        "bemidji": (47.473, -94.880),
        "alexandria": (45.885, -95.377),
        "willmar": (45.122, -95.043),
        "owatonna": (44.084, -93.226),
        "faribault": (44.295, -93.269),
        "northfield": (44.458, -93.161),
        "stillwater": (45.056, -92.806),
        "white bear lake": (45.084, -93.010),
        "blaine": (45.160, -93.235),
        "coon rapids": (45.120, -93.287),
        "fridley": (45.086, -93.263),
        "anoka": (45.198, -93.387),
        "shakopee": (44.798, -93.527),
        "burnsville": (44.767, -93.278),
        "eagan": (44.804, -93.167),
        "maplewood": (44.953, -93.020),
        "woodbury": (44.924, -92.959),
        "lakeville": (44.649, -93.243),
        "savage": (44.779, -93.336),
        "prior lake": (44.713, -93.423),
        "waconia": (44.849, -93.786),
        "hopkins": (44.925, -93.416),
        "minnetonka": (44.913, -93.503),
        "plymouth": (45.010, -93.455),
        "brooklyn park": (45.094, -93.356),
        "brooklyn center": (45.076, -93.333),
        "crystal": (45.033, -93.360),
        "robbinsdale": (45.032, -93.339),
        "new brighton": (45.065, -93.202),
        "roseville": (45.006, -93.157),
        "maple grove": (45.072, -93.455),
        "champlin": (45.189, -93.397),
        "ramsey": (45.261, -93.450),
        "andover": (45.233, -93.291),
        "ham lake": (45.250, -93.214),
        "litchfield": (45.127, -94.528),
        "hutchinson": (44.888, -94.370),
        "glencoe": (44.769, -94.151),
        "st. michael": (45.210, -93.665),
        "albertville": (45.238, -93.654),
        "otsego": (45.274, -93.591),
        "rogers": (45.189, -93.553),
        "zimmerman": (45.443, -93.590),
        "isanti": (45.491, -93.247),
        "cambridge": (45.573, -93.224),
        "mora": (45.876, -93.294),
        "milaca": (45.756, -93.655),
        "onamia": (46.071, -93.667),
        "little falls": (45.976, -94.362),
        "pequot lakes": (46.603, -94.311),
        "crosslake": (46.679, -94.110),
        "nisswa": (46.520, -94.288),
        "aitkin": (46.533, -93.709),
        "grand rapids": (47.237, -93.530),
        "hibbing": (47.427, -92.938),
        "virginia": (47.523, -92.537),
        "eveleth": (47.463, -92.540),
        "two harbors": (47.023, -91.671),
        "moose lake": (46.454, -92.762),
        "cloquet": (46.722, -92.459),
        "superior": (46.720, -92.104),  # WI but close
        "red wing": (44.562, -92.534),
        "winona": (44.050, -91.639),
        "la crosse": (43.801, -91.240),
        "austin": (43.666, -92.975),
        "albert lea": (43.648, -93.368),
        "fairmont": (43.652, -94.461),
        "worthington": (43.620, -95.596),
        "marshall": (44.447, -95.788),
        "new ulm": (44.314, -94.460),
        "st. peter": (44.324, -93.958),
        "north branch": (45.511, -92.980),
        "forest lake": (45.279, -92.985),
        "hugo": (45.160, -92.993),
        "lino lakes": (45.160, -93.089),
        "centerville": (45.164, -93.054),
        "santiago": (45.548, -93.918),
        "st. augusta": (45.458, -94.198),
        "clearwater": (45.419, -94.049),
        "annandale": (45.263, -94.124),
        "st. joseph": (45.565, -94.318),
    }
    for k, v in lookup.items():
        if k in c:
            return v
    return None

if __name__ == "__main__":
    scraped = get_events()
    print(f"Scraped {len(scraped)} events")

    # Load existing data so we can keep manual entries AND closed flags
    existing = []
    try:
        with open("data.json") as f:
            existing = json.load(f)
    except:
        pass

    # Normalize keys more aggressively to catch near-duplicates
    def norm_key(e):
        name = re.sub(r'[^a-z0-9]', '', e.get('name','').lower())
        city = e.get('city','').lower()
        city = re.sub(r'click for more.*', '', city)
        city = re.sub(r'[^a-z0-9]', '', city)
        return f"{name}|{city}"

    # Build merged list: existing first (so we keep user's edits), then only add scraped if not already present
    seen = set()
    merged = []
    closed_map = {}

    # Start with all existing entries (preserves closed flags and manual edits)
    for e in existing:
        key = norm_key(e)
        if key and key not in seen and e.get("lat") and e.get("lng"):
            seen.add(key)
            if e.get("closed"):
                closed_map[key] = True
            merged.append(e)

    # Only add scraped entries that aren't already in the list
    from difflib import SequenceMatcher
    for e in scraped:
        key = norm_key(e)
        n = re.sub(r'[^a-z0-9]', '', e.get('name','').lower())
        c = re.sub(r'click for more.*', '', e.get('city','').lower())
        c = re.sub(r'[^a-z0-9]', '', c)
        is_dup = False
        for existing_key in list(seen):
            en, ec = existing_key.split('|', 1)
            if ec == c and SequenceMatcher(None, n, en).ratio() > 0.75:
                is_dup = True
                break
        if not is_dup and key not in seen and e.get("lat") and e.get("lng"):
            seen.add(key)
            if key in closed_map:
                e["closed"] = True
            merged.append(e)

    with open("data.json", "w") as f:
        json.dump(merged, f, indent=2)

    print(f"Wrote {len(merged)} events")
