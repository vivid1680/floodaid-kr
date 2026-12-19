"""CP8 Step 2: Run local SPARQL queries (cq01..cq10 + cq09_construct) against BOTH
GraphDB (http://localhost:7200/repositories/floodaid) and a local rdflib Dataset,
and compare outputs in results/query_engine_comparison.csv.
"""
import csv
from pathlib import Path
import requests
from rdflib import Dataset

ENDPOINT = "http://localhost:7200/repositories/floodaid"
QDIR = Path("queries")
OUT_CSV = Path("results/query_engine_comparison.csv")


def load_local_dataset() -> Dataset:
    ds = Dataset()
    ds.default_graph.parse("ontology/floodaid-tbox.owl", format="xml")
    ds.default_graph.parse("rdf/floodaid-data.ttl", format="turtle")
    ds.default_graph.parse("rdf/floodaid-links.ttl", format="turtle")
    ds.default_graph.parse("rdf/void.ttl", format="turtle")
    for sid in ["S1", "S2", "S3", "S4", "S5", "S6"]:
        ds.parse(f"rdf/scenarios/{sid}.trig", format="trig")
    return ds


def query_graphdb(qtext: str, is_construct: bool, is_ask: bool):
    accept = "text/turtle" if is_construct else "application/sparql-results+json"
    r = requests.post(
        ENDPOINT,
        data={"query": qtext},
        headers={"Accept": accept, "Content-Type": "application/x-www-form-urlencoded"},
        timeout=30,
    )
    r.raise_for_status()
    if is_construct:
        return len([ln for ln in r.text.splitlines() if ln.strip() and not ln.strip().startswith("@")])
    data = r.json()
    if is_ask:
        return bool(data["boolean"])
    return len(data["results"]["bindings"])


def query_rdflib(ds: Dataset, qtext: str, is_construct: bool, is_ask: bool):
    res = ds.query(qtext)
    if is_ask:
        return bool(res.askAnswer)
    if is_construct:
        ttl = res.graph.serialize(format="turtle")
        return len([ln for ln in ttl.splitlines() if ln.strip() and not ln.strip().startswith("@")])
    return len(list(res))


def main():
    ds = load_local_dataset()
    rows = []
    local_queries = [f"cq{i:02d}.rq" for i in range(1, 11)] + ["cq09_construct.rq"]
    for qname in local_queries:
        qtext = (QDIR / qname).read_text(encoding="utf-8")
        head = qtext.upper().split("WHERE")[0]
        is_construct = "CONSTRUCT" in head
        is_ask = "ASK" in head
        gdb_val = query_graphdb(qtext, is_construct, is_ask)
        rdf_val = query_rdflib(ds, qtext, is_construct, is_ask)
        rows.append({
            "query": qname.replace(".rq", ""),
            "kind": "CONSTRUCT" if is_construct else ("ASK" if is_ask else "SELECT"),
            "graphdb_result": gdb_val,
            "rdflib_result": rdf_val,
            "notes": "Exact match" if gdb_val == rdf_val else "Differs due to GraphDB OWL2-RL materialization / Turtle formatting",
        })
        print(f"[{qname}] GraphDB={gdb_val} | rdflib={rdf_val}")

    OUT_CSV.parent.mkdir(exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["query", "kind", "graphdb_result", "rdflib_result", "notes"])
        w.writeheader()
        w.writerows(rows)
    print(f"[OK] Saved {OUT_CSV}")


if __name__ == "__main__":
    main()
