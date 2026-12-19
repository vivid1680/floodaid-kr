"""CP1 follow-up: fast Wikidata wbsearchentities for flood QIDs, P47 neighbors, and DBpedia targets."""
import json
from pathlib import Path
import requests

EVIDENCE_DIR = Path("docs/evidence")
HEADERS = {
    "User-Agent": "FloodAid-KR-Academic-Project/1.0 (GIKI AI311 KRR)",
    "Accept": "application/sparql-results+json",
}


def query_sparql(endpoint: str, query: str, timeout: int = 35) -> list:
    r = requests.get(endpoint, params={"query": query, "format": "json"}, headers=HEADERS, timeout=timeout)
    r.raise_for_status()
    return r.json().get("results", {}).get("bindings", [])


def main():
    # 1. Fast lookup for 2022 & 2010 Pakistan floods via Wikidata API
    flood_qids = {}
    for term in ["2022 Pakistan floods", "2010 Pakistan floods"]:
        r = requests.get(
            "https://www.wikidata.org/w/api.php",
            params={"action": "wbsearchentities", "search": term, "language": "en", "format": "json", "limit": 3},
            headers={"User-Agent": HEADERS["User-Agent"]},
            timeout=15,
        ).json()
        hits = [(x["id"], x.get("label"), x.get("description")) for x in r.get("search", [])]
        flood_qids[term] = hits
        print(term, "->", hits)
    (EVIDENCE_DIR / "wd_lookup_floods.json").write_text(json.dumps(flood_qids, indent=2), encoding="utf-8")

    # 2. Nowshera District neighbors (P47 both directions)
    q_p47 = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?neighbor ?neighborLabel ?pop ?coord WHERE {
  { wd:Q1585944 wdt:P47 ?neighbor . }
  UNION
  { ?neighbor wdt:P47 wd:Q1585944 . }
  OPTIONAL { ?neighbor wdt:P1082 ?pop . }
  OPTIONAL { ?neighbor wdt:P625 ?coord . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
"""
    b_p47 = query_sparql("https://query.wikidata.org/sparql", q_p47)
    (EVIDENCE_DIR / "ev4_wd_nowshera_neighbors.rq").write_text(q_p47.strip() + "\n", encoding="utf-8")
    (EVIDENCE_DIR / "ev4_wd_nowshera_neighbors.json").write_text(
        json.dumps({"endpoint": "https://query.wikidata.org/sparql", "result_count": len(b_p47), "sample_bindings": b_p47}, indent=2),
        encoding="utf-8",
    )
    print("P47 neighbors:", len(b_p47), [x.get("neighborLabel", {}).get("value") for x in b_p47])

    # 3. DBpedia link targets
    q_dbp = """
PREFIX dbr: <http://dbpedia.org/resource/>
PREFIX dbo: <http://dbpedia.org/ontology/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?res ?label (SUBSTR(?abs, 1, 240) AS ?snippet) WHERE {
  VALUES ?res {
    dbr:Nowshera_District
    dbr:Nowshera,_Pakistan
    dbr:Pabbi
    dbr:Jehangira
    dbr:Akora_Khattak
    dbr:Kabul_River
    dbr:2022_Pakistan_floods
    dbr:2010_Pakistan_floods
  }
  OPTIONAL { ?res rdfs:label ?label . FILTER(LANG(?label) = "en") }
  OPTIONAL { ?res dbo:abstract ?abs . FILTER(LANG(?abs) = "en") }
}
"""
    try:
        b_dbp = query_sparql("https://dbpedia.org/sparql", q_dbp, timeout=35)
        (EVIDENCE_DIR / "ev6_dbpedia_link_targets.rq").write_text(q_dbp.strip() + "\n", encoding="utf-8")
        (EVIDENCE_DIR / "ev6_dbpedia_link_targets.json").write_text(
            json.dumps({"endpoint": "https://dbpedia.org/sparql", "result_count": len(b_dbp), "sample_bindings": b_dbp}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print("DBpedia targets:", len(b_dbp), [x["res"]["value"].split("/")[-1] for x in b_dbp])
    except Exception as exc:
        print("DBpedia retry error:", exc)


if __name__ == "__main__":
    main()
