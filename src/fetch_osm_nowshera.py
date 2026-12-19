"""CP4 Step 1: Fetch real Nowshera District features from OpenStreetMap
(Overpass API with automatic fallback to OpenStreetMap Nominatim API)
and save raw JSON extracts to data/raw/.
"""
import json
import time
from pathlib import Path
import requests

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

BBOX = "33.78,71.68,34.15,72.32"
VIEWBOX = "71.68,34.15,72.32,33.78"  # lon_min,lat_max,lon_max,lat_min for Nominatim
HEADERS = {"User-Agent": "FloodAid-KR-Academic-Project/1.0 (GIKI AI311 KRR)"}

OVERPASS_URLS = [
    "https://lz4.overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]


def try_overpass(name: str, ql: str) -> dict | None:
    for url in OVERPASS_URLS:
        try:
            r = requests.get(url, params={"data": ql}, headers=HEADERS, timeout=25)
            if r.status_code == 200 and r.text.lstrip().startswith("{"):
                data = r.json()
                out = RAW_DIR / f"osm_{name}.json"
                out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
                print(f"[OK Overpass] {name}: {len(data.get('elements', []))} elements via {url}")
                return data
            print(f"[WARN] {url} returned HTTP {r.status_code} for {name}")
        except Exception as exc:
            print(f"[WARN] {url} error for {name}: {exc}")
        time.sleep(1.0)
    return None


def nominatim_search(query: str, limit: int = 10, bounded: bool = True) -> list:
    params = {
        "q": query,
        "format": "jsonv2",
        "limit": limit,
        "addressdetails": 1,
        "countrycodes": "pk",
    }
    if bounded:
        params["viewbox"] = VIEWBOX
        params["bounded"] = 1
    r = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params=params,
        headers=HEADERS,
        timeout=20,
    )
    r.raise_for_status()
    time.sleep(1.1)  # Nominatim fair-use rate limit (1 req/sec)
    return r.json()


def fetch_via_nominatim():
    """Fetch verified real OSM IDs & coordinates for Nowshera settlements, hospitals,
    schools/shelters, depots, bridges, and rivers via OSM Nominatim API.
    """
    place_queries = [
        "Nowshera, Khyber Pakhtunkhwa",
        "Pabbi, Nowshera",
        "Jehangira, Nowshera",
        "Akora Khattak, Nowshera",
        "Risalpur, Nowshera",
        "Cherat, Nowshera",
        "Pir Sabaq, Nowshera",
        "Azakhel, Nowshera",
        "Nowshera Kalan, Nowshera",
        "Amangarh, Nowshera",
        "Banda Sheikh Ismail, Nowshera",
        "Taru Jabba, Nowshera",
        "Khairabad, Nowshera",
        "Nizampur, Nowshera",
        "Kheshgi, Nowshera",
        "Manki Sharif, Nowshera",
        "Ziarat Kaka Sahib, Nowshera",
        "Dag Behsud, Nowshera",
        "Jalozai, Nowshera",
        "Mughalki, Nowshera",
        "Misri Banda, Nowshera",
        "Dagi Jadid, Nowshera",
        "Shaidu, Nowshera",
        "Pirpiai, Nowshera",
        "Spinkhak, Nowshera",
        "Wazir Garhi, Nowshera",
    ]
    places = []
    for pq in place_queries:
        hits = nominatim_search(pq, limit=2, bounded=True)
        if not hits:
            hits = nominatim_search(pq, limit=1, bounded=False)
        if hits:
            h = hits[0]
            places.append({
                "query": pq,
                "name": h.get("name") or pq.split(",")[0],
                "osm_type": h.get("osm_type"),
                "osm_id": h.get("osm_id"),
                "lat": float(h["lat"]),
                "lon": float(h["lon"]),
                "category": h.get("category"),
                "type": h.get("type"),
                "display_name": h.get("display_name"),
            })
    (RAW_DIR / "osm_nominatim_places.json").write_text(
        json.dumps(places, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[OK Nominatim] places: {len(places)} real Nowshera settlements fetched")

    facility_queries = [
        ("Hospital", "Qazi Hussain Ahmed Medical Complex, Nowshera"),
        ("Hospital", "DHQ Hospital Nowshera"),
        ("Hospital", "CMH Nowshera"),
        ("Hospital", "Pabbi Hospital, Nowshera"),
        ("Hospital", "Akora Khattak Hospital"),
        ("Hospital", "Risalpur Hospital"),
        ("Shelter", "Government High School Pabbi"),
        ("Shelter", "Government College Nowshera"),
        ("Shelter", "Government High School Akora Khattak"),
        ("Shelter", "Government High School Jehangira"),
        ("Shelter", "Government High School Azakhel"),
        ("Shelter", "Government High School Pir Sabaq"),
        ("Shelter", "Government High School Risalpur"),
        ("Shelter", "University of Nowshera"),
        ("Depot", "Rescue 1122 Nowshera"),
        ("Depot", "Rescue 1122 Pabbi"),
        ("Depot", "Nowshera Railway Station"),
        ("Depot", "Deputy Commissioner Office Nowshera"),
    ]
    facilities = []
    for ftype, fq in facility_queries:
        hits = nominatim_search(fq, limit=2, bounded=True)
        if not hits:
            hits = nominatim_search(fq, limit=1, bounded=False)
        if hits:
            h = hits[0]
            facilities.append({
                "role": ftype,
                "query": fq,
                "name": h.get("name") or fq,
                "osm_type": h.get("osm_type"),
                "osm_id": h.get("osm_id"),
                "lat": float(h["lat"]),
                "lon": float(h["lon"]),
                "display_name": h.get("display_name"),
            })
    (RAW_DIR / "osm_nominatim_facilities.json").write_text(
        json.dumps(facilities, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[OK Nominatim] facilities: {len(facilities)} real Nowshera facilities fetched")


def main():
    # Try fast Overpass for roads/bridges first
    q_bridges = f'[out:json][timeout:20];(way["bridge"="yes"]["highway"]({BBOX}););out center tags 80;'
    try_overpass("bridges", q_bridges)
    # Fetch verified real OSM settlements & facilities via Nominatim
    fetch_via_nominatim()


if __name__ == "__main__":
    main()
