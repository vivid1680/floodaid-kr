"""CP7 Step 2: Create the 'floodaid' repository (OWL2-RL) in local GraphDB (localhost:7200)
and load T-Box, base data, links, VoID metadata, and all 6 scenario named graphs (S1-S6).
"""
from pathlib import Path
import requests

GRAPHDB_URL = "http://localhost:7200"
REPO_ID = "floodaid"

REPO_CONFIG_TTL = """@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix rep: <http://www.openrdf.org/config/repository#>.
@prefix sr: <http://www.openrdf.org/config/repository/sail#>.
@prefix sail: <http://www.openrdf.org/config/sail#>.
@prefix graphdb: <http://www.ontotext.com/config/graphdb#>.

[] a rep:Repository ;
    rep:repositoryID "floodaid" ;
    rdfs:label "FloodAid-KR Knowledge Graph (OWL2-RL)" ;
    rep:repositoryImpl [
        rep:repositoryType "graphdb:SailRepository" ;
        sr:sailImpl [
            sail:sailType "graphdb:Sail" ;
            graphdb:base-URL "http://example.org/floodaid/" ;
            graphdb:defaultNS "" ;
            graphdb:entity-index-size "10000000" ;
            graphdb:entity-id-size "32" ;
            graphdb:imports "" ;
            graphdb:repository-type "file-repository" ;
            graphdb:ruleset "owl2-rl-optimized" ;
            graphdb:storage-folder "storage" ;
            graphdb:enable-context-index "true" ;
            graphdb:enablePredicateList "true" ;
            graphdb:in-memory-literal-properties "true" ;
            graphdb:enable-literal-index "true" ;
            graphdb:check-for-inconsistencies "false" ;
            graphdb:disable-sameAs "false" ;
            graphdb:query-timeout "60" ;
            graphdb:query-limit-results "0" ;
            graphdb:throw-QueryEvaluationException-on-timeout "false" ;
            graphdb:read-only "false" ;
        ]
    ].
"""


def recreate_repository():
    # Delete existing repo if present so reload is clean & idempotent
    r = requests.get(f"{GRAPHDB_URL}/rest/repositories", timeout=10)
    r.raise_for_status()
    existing = [x["id"] for x in r.json()]
    if REPO_ID in existing:
        print(f"[INFO] Deleting existing repository '{REPO_ID}' for clean reload...")
        d = requests.delete(f"{GRAPHDB_URL}/rest/repositories/{REPO_ID}", timeout=30)
        d.raise_for_status()

    files = {"config": ("repo-config.ttl", REPO_CONFIG_TTL.encode("utf-8"), "text/turtle")}
    c = requests.post(f"{GRAPHDB_URL}/rest/repositories", files=files, timeout=30)
    c.raise_for_status()
    print(f"[OK] Created GraphDB repository '{REPO_ID}' (ruleset: owl2-rl-optimized)")


def upload_file(path: Path, content_type: str):
    data = path.read_bytes()
    url = f"{GRAPHDB_URL}/repositories/{REPO_ID}/statements"
    r = requests.post(url, data=data, headers={"Content-Type": content_type}, timeout=60)
    r.raise_for_status()
    print(f"[OK] Loaded {path} ({len(data)} bytes)")


def main():
    recreate_repository()
    # Default graph files
    upload_file(Path("ontology/floodaid-tbox.owl"), "application/rdf+xml")
    upload_file(Path("rdf/floodaid-data.ttl"), "text/turtle")
    upload_file(Path("rdf/floodaid-links.ttl"), "text/turtle")
    upload_file(Path("rdf/void.ttl"), "text/turtle")
    # Named-graph scenario files (TriG preserves GRAPH <.../S1..S6>)
    for sid in ["S1", "S2", "S3", "S4", "S5", "S6"]:
        upload_file(Path(f"rdf/scenarios/{sid}.trig"), "application/x-trig")

    # Report total statements (explicit + inferred)
    r = requests.get(f"{GRAPHDB_URL}/repositories/{REPO_ID}/size", timeout=15)
    r.raise_for_status()
    print(f"[OK] GraphDB '{REPO_ID}' total statements (explicit + OWL2-RL inferred): {r.text.strip()}")


if __name__ == "__main__":
    main()
