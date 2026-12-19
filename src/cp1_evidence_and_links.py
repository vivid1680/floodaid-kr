"""CP1: Run live Wikidata and DBpedia SPARQL queries for:
1) 'Not already linked data' evidence (saved to docs/evidence/)
2) Verified Wikidata QIDs, DBpedia URIs, and GeoNames IDs for linking targets.
"""
import json
import time
from pathlib import Path
import requests

EVIDENCE_DIR = Path("docs/evidence")
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

WD_ENDPOINT = "https://query.wikidata.org/sparql"
DBP_ENDPOINT = "https://dbpedia.org/sparql"
HEADERS = {
    "User-Agent": "FloodAid-KR-Academic-Project/1.0 (GIKI AI311 KRR; mailto:u2024519@giki.edu.pk)",
    "Accept": "application/sparql-results+json",
}


def run_sparql(endpoint: str, query: str, timeout: int = 30) -> dict:
    resp = requests.get(
        endpoint,
        params={"query": query, "format": "json"},
        headers=HEADERS,
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.json()


def save_evidence(name: str, endpoint: str, query: str) -> dict:
    (EVIDENCE_DIR / f"{name}.rq").write_text(query.strip() + "\n", encoding="utf-8")
    try:
        data = run_sparql(endpoint, query)
        bindings = data.get("results", {}).get("bindings", [])
        out = {
            "endpoint": endpoint,
            "result_count": len(bindings),
            "sample_bindings": bindings[:25],
        }
        (EVIDENCE_DIR / f"{name}.json").write_text(
            json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"[OK] {name}: {len(bindings)} rows")
        return out
    except Exception as exc:
        err = {"endpoint": endpoint, "error": str(exc)}
        (EVIDENCE_DIR / f"{name}.json").write_text(
            json.dumps(err, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"[ERR] {name}: {exc}")
        return err


def main():
    # 1. Lookup core entity QIDs + GeoNames IDs + English Wikipedia (for DBpedia URI)
    q_lookup_targets = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>

SELECT ?item ?itemLabel ?desc ?geonames ?coord ?pop ?enwiki WHERE {
  VALUES ?item {
    wd:Q1654684   # Nowshera District (verify)
    wd:Q183314    # Khyber Pakhtunkhwa
    wd:Q843       # Pakistan
    wd:Q1026126   # Nowshera city/town (verify)
    wd:Q2572981   # Pabbi (verify)
    wd:Q6176359   # Jehangira (verify)
    wd:Q2569503   # Akora Khattak (verify)
    wd:Q7335833   # Risalpur (verify)
    wd:Q5091844   # Cherat (verify)
    wd:Q113596272 # 2022 Pakistan floods
    wd:Q192901    # 2010 Pakistan floods
    wd:Q8511      # Kabul River
    wd:Q7348      # Indus River
  }
  OPTIONAL { ?item wdt:P1566 ?geonames . }
  OPTIONAL { ?item wdt:P625 ?coord . }
  OPTIONAL { ?item wdt:P1082 ?pop . }
  OPTIONAL {
    ?enwiki schema:about ?item ;
            schema:isPartOf <https://en.wikipedia.org/> .
  }
  SERVICE wikibase:label {
    bd:serviceParam wikibase:language "en" .
    ?item rdfs:label ?itemLabel .
    ?item schema:description ?desc .
  }
}
"""
    save_evidence("wd_verify_seed_qids", WD_ENDPOINT, q_lookup_targets)
    time.sleep(1.5)

    # Search Wikidata by label for Nowshera District, towns, neighbouring districts, rivers, floods
    q_search_nowshera = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>

SELECT DISTINCT ?item ?label ?desc ?geonames ?coord ?enwiki WHERE {
  VALUES ?searchLabel {
    "Nowshera District"@en
    "Nowshera"@en
    "Pabbi"@en
    "Jehangira"@en
    "Akora Khattak"@en
    "Risalpur"@en
    "Cherat"@en
    "Peshawar District"@en
    "Charsadda District"@en
    "Mardan District"@en
    "Swabi District"@en
    "Kohat District"@en
    "Attock District"@en
    "Kabul River"@en
    "Bara River"@en
    "Indus River"@en
    "2022 Pakistan floods"@en
    "2010 Pakistan floods"@en
  }
  ?item rdfs:label ?searchLabel .
  ?item wdt:P17 wd:Q843 .
  BIND(?searchLabel AS ?label)
  OPTIONAL { ?item wdt:P1566 ?geonames . }
  OPTIONAL { ?item wdt:P625 ?coord . }
  OPTIONAL {
    ?enwiki schema:about ?item ;
            schema:isPartOf <https://en.wikipedia.org/> .
  }
  SERVICE wikibase:label {
    bd:serviceParam wikibase:language "en" .
    ?item schema:description ?desc .
  }
}
ORDER BY ?label
"""
    save_evidence("wd_lookup_entities_pk", WD_ENDPOINT, q_search_nowshera)
    time.sleep(1.5)

    # Evidence 1: Roads and bridges in Nowshera District on Wikidata
    q_ev1 = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Evidence check: Are roads or bridges in Nowshera District modeled in Wikidata?
SELECT DISTINCT ?item ?itemLabel ?typeLabel WHERE {
  ?nowshera rdfs:label "Nowshera District"@en ;
            wdt:P17 wd:Q843 .
  ?item wdt:P131+ ?nowshera .
  VALUES ?type { wd:Q34442 wd:Q12280 wd:Q2690595 } # road, bridge, highway
  ?item wdt:P31/wdt:P279* ?type .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
LIMIT 50
"""
    save_evidence("ev1_wd_nowshera_roads_bridges", WD_ENDPOINT, q_ev1)
    time.sleep(1.5)

    # Evidence 2: Emergency shelters, relief depots, or hospitals in Nowshera District on Wikidata
    q_ev2 = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Evidence check: Are hospitals, emergency shelters, or relief depots in Nowshera District on Wikidata?
SELECT DISTINCT ?item ?itemLabel ?typeLabel WHERE {
  ?nowshera rdfs:label "Nowshera District"@en ;
            wdt:P17 wd:Q843 .
  ?item wdt:P131+ ?nowshera .
  VALUES ?type { wd:Q16917 wd:Q7493941 wd:Q1362405 } # hospital, shelter, emergency shelter
  ?item wdt:P31/wdt:P279* ?type .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
LIMIT 50
"""
    save_evidence("ev2_wd_nowshera_hospitals_shelters", WD_ENDPOINT, q_ev2)
    time.sleep(1.5)

    # Evidence 3: What entities in Nowshera District DO exist in Wikidata (showing only generic places)
    q_ev3 = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Evidence check: Total count and sample types of items located in Nowshera District on Wikidata
SELECT ?typeLabel (COUNT(DISTINCT ?item) AS ?count) WHERE {
  ?nowshera rdfs:label "Nowshera District"@en ;
            wdt:P17 wd:Q843 .
  ?item wdt:P131+ ?nowshera .
  OPTIONAL { ?item wdt:P31 ?type . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
GROUP BY ?typeLabel
ORDER BY DESC(?count)
LIMIT 25
"""
    save_evidence("ev3_wd_nowshera_entity_types", WD_ENDPOINT, q_ev3)
    time.sleep(1.5)

    # Evidence 4: Check bordering districts of Nowshera on Wikidata (validates CQ12 feasibility too!)
    q_ev4 = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Verify shares-border-with (P47) for Nowshera District on Wikidata
SELECT DISTINCT ?neighbor ?neighborLabel ?pop ?coord WHERE {
  ?nowshera rdfs:label "Nowshera District"@en ;
            wdt:P17 wd:Q843 .
  ?nowshera wdt:P47 ?neighbor .
  OPTIONAL { ?neighbor wdt:P1082 ?pop . }
  OPTIONAL { ?neighbor wdt:P625 ?coord . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
"""
    save_evidence("ev4_wd_nowshera_neighbors", WD_ENDPOINT, q_ev4)
    time.sleep(1.5)

    # Evidence 5: DBpedia check for Nowshera_District and 2022_Pakistan_floods
    q_ev5 = """
PREFIX dbr: <http://dbpedia.org/resource/>
PREFIX dbo: <http://dbpedia.org/ontology/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Evidence check: What properties does DBpedia hold for Nowshera District?
SELECT ?p (COUNT(?o) AS ?valCount) WHERE {
  dbr:Nowshera_District ?p ?o .
}
GROUP BY ?p
ORDER BY DESC(?valCount)
LIMIT 30
"""
    save_evidence("ev5_dbpedia_nowshera_props", DBP_ENDPOINT, q_ev5)
    time.sleep(1.0)

    q_ev6 = """
PREFIX dbr: <http://dbpedia.org/resource/>
PREFIX dbo: <http://dbpedia.org/ontology/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

# Verify DBpedia resources for Nowshera, Kabul River, and 2010/2022 Pakistan floods
SELECT ?res ?label ?abstract WHERE {
  VALUES ?res {
    dbr:Nowshera_District
    dbr:Nowshera,_Khyber_Pakhtunkhwa
    dbr:Pabbi
    dbr:Jehangira
    dbr:Akora_Khattak
    dbr:Kabul_River
    dbr:2022_Pakistan_floods
    dbr:2010_Pakistan_floods
  }
  OPTIONAL { ?res rdfs:label ?label . FILTER(LANG(?label) = "en") }
  OPTIONAL { ?res dbo:abstract ?abstract . FILTER(LANG(?abstract) = "en") }
}
"""
    save_evidence("ev6_dbpedia_link_targets", DBP_ENDPOINT, q_ev6)


if __name__ == "__main__":
    main()
