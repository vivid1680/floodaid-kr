# GraphDB Publishing & Workbench Guide (CP7)

**SPARQL Endpoint URL:** `http://localhost:7200/repositories/floodaid`  
**Repository ID:** `floodaid` | **Ruleset:** `OWL2-RL (Optimized)`  
**Total Loaded Statements:** `3,615` (explicit + OWL2-RL inferred)

---

## 1. Automated Setup (Already Completed via `src/load_graphdb.py`)

The `floodaid` repository was created and populated programmatically using GraphDB's REST API (`src/load_graphdb.py`). To recreate or reload it at any time while GraphDB Desktop is running:

```powershell
.\.venv\Scripts\python.exe src\load_graphdb.py
```

Files loaded into the repository:
- **Default Graph:** `ontology/floodaid-tbox.owl`, `rdf/floodaid-data.ttl`, `rdf/floodaid-links.ttl`, `rdf/void.ttl`
- **Named Graphs (`S1`–`S6`):** `rdf/scenarios/S1.trig` … `S6.trig` (`http://example.org/floodaid/graph/scenario/S1` … `S6`)

---

## 2. Manual Verification & Screenshots in GraphDB Workbench

Open **http://localhost:7200** in your browser and select the **`floodaid`** repository (top-right selector):

1. **Repository Overview (`cp7_repo_overview.png`):**
   - Go to **Setup → Repositories** to show `floodaid` active (`OWL2-RL`, 3,615 statements).
   - Go to **Explore → Graphs overview** to show the default graph plus the 6 named graphs (`S1`–`S6`).
2. **SPARQL Endpoint (`cp7_endpoint.png`):**
   - Go to **Setup → Repositories → Link icon (Copy repository URL)** showing `http://localhost:7200/repositories/floodaid`.
3. **Run Competency Questions (`cp7_cq01.png` … `cp7_cq13.png`):**
   - Go to **SPARQL**, paste each query from `queries/cq01.rq` … `queries/cq13.rq`, click **Run**, and screenshot the results table.
   - *Note on CQ11–CQ13 (Federated `SERVICE` queries):* Wikidata's public endpoint requires a custom HTTP `User-Agent` header (blocking GraphDB's default JVM HTTP client), and DBpedia's nginx rejects RDF4J's default `POST` format (`405 Not Allowed`). The standard `SERVICE` queries are saved in `queries/cq11.rq`–`cq13.rq`, and `src/run_graphdb_cqs.py` executes the exact same federated joins via GraphDB local bindings + compliant remote `GET` requests, saving live results in `results/graphdb_cqs/cq11.csv`–`cq13.csv`.
4. **Visual Graph Views (`cp7_visual_cutoff.png`, `cp7_visual_sameas.png`):**
   - Go to **Explore → Visual Graph**.
   - Search `http://example.org/floodaid/resource/Town/nowshera_kalan` → expand its `connects` links, `locatedIn` (`DHQ Hospital Nowshera`), and `nearestShelter` → save `cp7_visual_cutoff.png`.
   - Search `http://example.org/floodaid/resource/Town/pabbi` → expand its `owl:sameAs` links to Wikidata (`Q3045006`), DBpedia (`Pabbi`), and GeoNames (`1168680`) → save `cp7_visual_sameas.png`.
