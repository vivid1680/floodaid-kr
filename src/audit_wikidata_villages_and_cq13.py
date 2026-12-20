"""Verify coordinates & admin units (P625, P131) of the 5 automated village QIDs
(including Azakhel wd:Q4832125) and inspect live DBpedia/Wikidata fields for 2010 & 2022 floods.
"""
import math
import re
import pandas as pd
import requests

UA = {"User-Agent": "FloodAid-KR-Academic-Project/1.0 (GIKI AI311 KRR)", "Accept": "application/sparql-results+json"}


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def main():
    areas = pd.read_csv("data/clean/areas.csv").set_index("id")
    q_villages = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
SELECT ?item ?label ?desc ?coord ?adminLabel WHERE {
  VALUES ?item { wd:Q31301131 wd:Q123371532 wd:Q67519843 wd:Q4832125 wd:Q1679782 }
  OPTIONAL { ?item wdt:P625 ?coord . }
  OPTIONAL { ?item wdt:P131 ?admin . ?admin rdfs:label ?adminLabel . FILTER(LANG(?adminLabel)="en") }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . ?item rdfs:label ?label . ?item schema:description ?desc . }
}
"""
    r = requests.get("https://query.wikidata.org/sparql", params={"query": q_villages, "format": "json"}, headers=UA, timeout=30).json()
    qid_to_slug = {
        "Q31301131": "pir_sabaq",
        "Q123371532": "kheshgi",
        "Q67519843": "ziarat_kaka_sahib",
        "Q4832125": "azakhel",
        "Q1679782": "jalozai",
    }
    print("=== 5 AUTOMATED VILLAGE QIDS ===")
    for b in r["results"]["bindings"]:
        qid = b["item"]["value"].split("/")[-1]
        slug = qid_to_slug[qid]
        coord = b.get("coord", {}).get("value", "")
        m = re.match(r"Point\(([-0-9.]+)\s+([-0-9.]+)\)", coord)
        dist = "NO_COORD"
        if m:
            lon, lat = float(m.group(1)), float(m.group(2))
            dist = f"{haversine_km(areas.loc[slug, 'lat'], areas.loc[slug, 'lon'], lat, lon)} km"
        print(f"{slug:18s} {qid:11s} | label={b.get('label',{}).get('value')} | admin={b.get('adminLabel',{}).get('value')} | coord={coord} | dist={dist} | desc={b.get('desc',{}).get('value')}")

    # Also check Wikidata & DBpedia for 2010 and 2022 Pakistan floods
    q_fl_wd = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
SELECT ?item ?label ?desc ?start ?end ?deaths WHERE {
  VALUES ?item { wd:Q113288859 wd:Q333463 }
  OPTIONAL { ?item wdt:P580 ?start . }
  OPTIONAL { ?item wdt:P582 ?end . }
  OPTIONAL { ?item wdt:P1120 ?deaths . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . ?item rdfs:label ?label . ?item schema:description ?desc . }
}
"""
    r2 = requests.get("https://query.wikidata.org/sparql", params={"query": q_fl_wd, "format": "json"}, headers=UA, timeout=30).json()
    print("\n=== WIKIDATA FLOODS ===")
    for b in r2["results"]["bindings"]:
        print({k: v["value"] for k, v in b.items()})

    q_fl_dbp = """
PREFIX dbr: <http://dbpedia.org/resource/>
PREFIX dbo: <http://dbpedia.org/ontology/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?res ?label ?comment ?abstract WHERE {
  VALUES ?res { dbr:2022_Pakistan_floods dbr:2010_Pakistan_floods }
  OPTIONAL { ?res rdfs:label ?label . FILTER(LANG(?label)="en") }
  OPTIONAL { ?res rdfs:comment ?comment . FILTER(LANG(?comment)="en") }
  OPTIONAL { ?res dbo:abstract ?abstract . FILTER(LANG(?abstract)="en") }
}
"""
    try:
        r3 = requests.get("https://dbpedia.org/sparql", params={"query": q_fl_dbp, "format": "json"}, headers=UA, timeout=25).json()
        print("\n=== DBPEDIA FLOODS ===")
        for b in r3["results"]["bindings"]:
            print({k: v["value"][:140] for k, v in b.items()})
    except Exception as exc:
        print("\nDBpedia error:", exc)


if __name__ == "__main__":
    main()
