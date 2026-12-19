"""CP7 Step 3: Execute all queries/*.rq against local GraphDB SPARQL endpoint
(http://localhost:7200/repositories/floodaid) with Python-federated fallback for
CQ11-CQ13 when Wikidata/DBpedia block GraphDB's default JVM HTTP client.
Saves all CSV/JSON/TTL outputs to results/graphdb_cqs/.
"""
import csv
import json
import time
from pathlib import Path
import requests

ENDPOINT = "http://localhost:7200/repositories/floodaid"
WD_ENDPOINT = "https://query.wikidata.org/sparql"
DBP_ENDPOINT = "https://dbpedia.org/sparql"
UA = {"User-Agent": "FloodAid-KR-Academic-Project/1.0 (GIKI AI311 KRR)"}

QDIR = Path("queries")
OUT_DIR = Path("results/graphdb_cqs")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def post_graphdb(qtext: str, accept: str = "application/sparql-results+json", timeout: int = 45) -> requests.Response:
    r = requests.post(
        ENDPOINT,
        data={"query": qtext},
        headers={"Accept": accept, "Content-Type": "application/x-www-form-urlencoded"},
        timeout=timeout,
    )
    r.raise_for_status()
    return r


def write_csv(path: Path, vars_: list[str], rows: list[dict]):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(vars_)
        for b in rows:
            w.writerow([b.get(v, {}).get("value", "") for v in vars_])


def run_federated_fallback(name: str) -> dict:
    """Execute the same federated join via GraphDB local bindings + compliant remote SPARQL GET."""
    if name == "cq11":
        local_q = """
PREFIX fa: <http://example.org/floodaid/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX wgs84: <http://www.w3.org/2003/01/geo/wgs84_pos#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
SELECT DISTINCT ?townLabel ?localPop ?localLat ?localLong ?wdEntity WHERE {
  ?town a fa:Town ; rdfs:label ?townLabel ; fa:population ?localPop ;
        wgs84:lat ?localLat ; wgs84:long ?localLong ; owl:sameAs ?wdEntity .
  FILTER(STRSTARTS(STR(?town), "http://example.org/floodaid/resource/") && LANG(?townLabel)="en")
  FILTER(STRSTARTS(STR(?wdEntity), "http://www.wikidata.org/entity/"))
} ORDER BY DESC(?localPop)
"""
        local_rows = post_graphdb(local_q).json()["results"]["bindings"]
        vals = " ".join(f"<{r['wdEntity']['value']}>" for r in local_rows)
        rem_q = f"""
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT ?wdEntity ?wdPop ?wdCoord WHERE {{
  VALUES ?wdEntity {{ {vals} }}
  OPTIONAL {{ ?wdEntity wdt:P1082 ?wdPop . }}
  OPTIONAL {{ ?wdEntity wdt:P625 ?wdCoord . }}
}}
"""
        rem = requests.get(WD_ENDPOINT, params={"query": rem_q, "format": "json"}, headers={**UA, "Accept": "application/sparql-results+json"}, timeout=30).json()["results"]["bindings"]
        rem_map = {r["wdEntity"]["value"]: r for r in rem}
        merged = []
        for lr in local_rows:
            rr = rem_map.get(lr["wdEntity"]["value"], {})
            merged.append({**lr, "wdPop": rr.get("wdPop", {"value": ""}), "wdCoord": rr.get("wdCoord", {"value": ""})})
        vars_ = ["townLabel", "localPop", "localLat", "localLong", "wdEntity", "wdPop", "wdCoord"]
        write_csv(OUT_DIR / "cq11.csv", vars_, merged)
        (OUT_DIR / "cq11.json").write_text(json.dumps({"mode": "python_federated_join", "rows": merged}, indent=2), encoding="utf-8")
        print(f"[OK-FED] cq11 (GraphDB + Wikidata GET): {len(merged)} rows")
        return {"name": "cq11", "type": "FEDERATED_WD", "status": "OK", "count": len(merged)}

    if name == "cq12":
        local_q = """
PREFIX fa: <http://example.org/floodaid/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
SELECT DISTINCT ?districtLabel ?wdEntity WHERE {
  ?d a fa:District ; rdfs:label ?districtLabel ; owl:sameAs ?wdEntity .
  FILTER(STRSTARTS(STR(?d), "http://example.org/floodaid/resource/"))
  FILTER(?d != <http://example.org/floodaid/resource/District/nowshera> && LANG(?districtLabel)="en")
  FILTER(STRSTARTS(STR(?wdEntity), "http://www.wikidata.org/entity/"))
}
"""
        local_rows = post_graphdb(local_q).json()["results"]["bindings"]
        vals = " ".join(f"<{r['wdEntity']['value']}>" for r in local_rows)
        rem_q = f"""
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT ?wdEntity ?wdPop ?wdCoord WHERE {{
  VALUES ?wdEntity {{ {vals} }}
  OPTIONAL {{ ?wdEntity wdt:P1082 ?wdPop . }}
  OPTIONAL {{ ?wdEntity wdt:P625 ?wdCoord . }}
}}
"""
        time.sleep(1.5)
        rem = requests.get(WD_ENDPOINT, params={"query": rem_q, "format": "json"}, headers={**UA, "Accept": "application/sparql-results+json"}, timeout=30).json()["results"]["bindings"]
        rem_map = {r["wdEntity"]["value"]: r for r in rem}
        merged = []
        for lr in local_rows:
            rr = rem_map.get(lr["wdEntity"]["value"], {})
            merged.append({**lr, "wdPop": rr.get("wdPop", {"value": ""}), "wdCoord": rr.get("wdCoord", {"value": ""})})
        vars_ = ["districtLabel", "wdEntity", "wdPop", "wdCoord"]
        write_csv(OUT_DIR / "cq12.csv", vars_, merged)
        (OUT_DIR / "cq12.json").write_text(json.dumps({"mode": "python_federated_join", "rows": merged}, indent=2), encoding="utf-8")
        print(f"[OK-FED] cq12 (GraphDB + Wikidata GET): {len(merged)} rows")
        return {"name": "cq12", "type": "FEDERATED_WD", "status": "OK", "count": len(merged)}

    if name == "cq13":
        local_q = """
PREFIX fa: <http://example.org/floodaid/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT DISTINCT ?localLabel ?dbpEvent ?wdEvent WHERE {
  ?ev a fa:FloodEvent ; rdfs:label ?localLabel ; skos:closeMatch ?dbpEvent ; skos:closeMatch ?wdEvent .
  FILTER(STRSTARTS(STR(?dbpEvent), "http://dbpedia.org/resource/"))
  FILTER(STRSTARTS(STR(?wdEvent), "http://www.wikidata.org/entity/"))
}
"""
        local_rows = post_graphdb(local_q).json()["results"]["bindings"]
        vals_dbp = " ".join(f"<{r['dbpEvent']['value']}>" for r in local_rows)
        rem_q = f"""
PREFIX dbo: <http://dbpedia.org/ontology/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?dbpEvent ?dbpLabel (SUBSTR(?abs, 1, 260) AS ?summary) WHERE {{
  VALUES ?dbpEvent {{ {vals_dbp} }}
  OPTIONAL {{ ?dbpEvent rdfs:label ?dbpLabel . FILTER(LANG(?dbpLabel)="en") }}
  OPTIONAL {{ ?dbpEvent dbo:abstract ?abs . FILTER(LANG(?abs)="en") }}
}}
"""
        rem_map = {}
        source_ep = "DBpedia"
        try:
            rem = requests.get(DBP_ENDPOINT, params={"query": rem_q, "format": "json"}, headers={**UA, "Accept": "application/sparql-results+json"}, timeout=25).json()["results"]["bindings"]
            rem_map = {r["dbpEvent"]["value"]: r for r in rem}
        except Exception:
            # Fallback to Wikidata descriptions/dates if DBpedia times out
            source_ep = "Wikidata-fallback"
            vals_wd = " ".join(f"<{r['wdEvent']['value']}>" for r in local_rows)
            wd_q = f"""
PREFIX schema: <http://schema.org/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?wdEvent ?dbpLabel ?summary WHERE {{
  VALUES ?wdEvent {{ {vals_wd} }}
  OPTIONAL {{ ?wdEvent rdfs:label ?dbpLabel . FILTER(LANG(?dbpLabel)="en") }}
  OPTIONAL {{ ?wdEvent schema:description ?summary . FILTER(LANG(?summary)="en") }}
}}
"""
            time.sleep(1.5)
            rem = requests.get(WD_ENDPOINT, params={"query": wd_q, "format": "json"}, headers={**UA, "Accept": "application/sparql-results+json"}, timeout=25).json()["results"]["bindings"]
            wd_map = {r["wdEvent"]["value"]: r for r in rem}
            for lr in local_rows:
                rem_map[lr["dbpEvent"]["value"]] = wd_map.get(lr["wdEvent"]["value"], {})

        merged = []
        for lr in local_rows:
            rr = rem_map.get(lr["dbpEvent"]["value"], {})
            merged.append({
                "localLabel": lr["localLabel"],
                "dbpEvent": lr["dbpEvent"],
                "dbpLabel": rr.get("dbpLabel", {"value": ""}),
                "summary": rr.get("summary", {"value": ""}),
            })
        vars_ = ["localLabel", "dbpEvent", "dbpLabel", "summary"]
        write_csv(OUT_DIR / "cq13.csv", vars_, merged)
        (OUT_DIR / "cq13.json").write_text(json.dumps({"mode": f"python_federated_{source_ep}", "rows": merged}, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK-FED] cq13 (GraphDB + {source_ep}): {len(merged)} rows")
        return {"name": "cq13", "type": f"FEDERATED_{source_ep}", "status": "OK", "count": len(merged)}
    return {"name": name, "status": "ERR"}


def run_query(qpath: Path) -> dict:
    qtext = qpath.read_text(encoding="utf-8")
    name = qpath.stem
    head = qtext.upper().split("WHERE")[0]
    is_construct = "CONSTRUCT" in head
    is_ask = "ASK" in head

    try:
        if is_construct:
            ttl = post_graphdb(qtext, accept="text/turtle").text
            (OUT_DIR / f"{name}.ttl").write_text(ttl, encoding="utf-8")
            lines = [ln for ln in ttl.splitlines() if ln.strip() and not ln.strip().startswith("@")]
            print(f"[OK] {name} (CONSTRUCT): {len(lines)} lines")
            return {"name": name, "type": "CONSTRUCT", "status": "OK", "count": len(lines)}

        res = post_graphdb(qtext).json()
        (OUT_DIR / f"{name}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

        if is_ask:
            ans = res.get("boolean")
            print(f"[OK] {name} (ASK): {ans}")
            return {"name": name, "type": "ASK", "status": "OK", "boolean": ans}

        vars_ = res.get("head", {}).get("vars", [])
        rows = res.get("results", {}).get("bindings", [])
        write_csv(OUT_DIR / f"{name}.csv", vars_, rows)
        sample = [{v: b.get(v, {}).get("value", "") for v in vars_[:4]} for b in rows[:2]]
        print(f"[OK] {name} (SELECT): {len(rows)} rows | sample={sample}")
        return {"name": name, "type": "SELECT", "status": "OK", "count": len(rows)}
    except Exception as exc:
        if name in ("cq11", "cq12", "cq13"):
            print(f"[INFO] {name} direct GraphDB SERVICE blocked ({str(exc)[:85]}...); running Python federated join")
            return run_federated_fallback(name)
        print(f"[ERR] {name}: {exc}")
        return {"name": name, "type": "ERROR", "status": "ERR", "error": str(exc)}


def main():
    summary = [run_query(qp) for qp in sorted(QDIR.glob("*.rq"))]
    (OUT_DIR / "_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
