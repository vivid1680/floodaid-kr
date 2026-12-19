# SPARQL Validation & Federated Querying via GraphDB (CP7)

**Endpoint:** `http://localhost:7200/repositories/floodaid` (`OWL2-RL Optimized`, 3,615 statements)  
**Query Set:** `queries/cq01.rq` … `queries/cq13.rq` + `queries/cq09_construct.rq` (14 queries total)  
**Saved Live Results:** `results/graphdb_cqs/*.csv`, `*.json`, `*.ttl`

---

## 1. Execution Summary (All 14 Queries Verified Live)

| CQ | Query File | SPARQL Features Exercised | Execution Mode | Result Summary |
|---|---|---|---|---|
| **CQ1** | `queries/cq01.rq` | `SELECT DISTINCT`, `GRAPH gscen:S3`, nested `FILTER NOT EXISTS`, `COUNT` | GraphDB Live | **3 rows:** `Nowshera Kalan` (68,400 pop, 4 blocked links), `Kheshgi` (31,500 pop, 5 blocked), `Pir Sabaq` (26,400 pop, 5 blocked) |
| **CQ2** | `queries/cq02.rq` | Double `FILTER NOT EXISTS`, cross-graph join (`nearestShelter` + `occupancy`) | GraphDB Live | **3 rows:** `Kheshgi`, `Nowshera Kalan`, `Pir Sabaq` have no shelter reachable over open roads |
| **CQ3** | `queries/cq03.rq` | `ORDER BY DESC`, `LIMIT 10`, `OPTIONAL`, `BIND(IF(NOT EXISTS...))` | GraphDB Live | **10 rows:** Top-ranked `Nowshera Kalan` (`0.834`, 3.16 m), `Pir Sabaq` (`0.759`, 3.37 m), `Kheshgi` (`0.742`, 3.11 m) |
| **CQ4** | `queries/cq04.rq` | `UNION`, numeric comparison (`?occ > ?cap`), `CONCAT` | GraphDB Live | **8 rows:** Flags `IsolatedHospital` (`DHQ Hospital Nowshera`) + `OverloadedShelter` (`GGHS Nowshera Kalan` 640/500, `GHS Pabbi` 470/350, `GHS Pir Sabaq` 360/280) |
| **CQ5** | `queries/cq05.rq` | Multi-hop joins (`SupplyItem → Depot ← Vehicle`), numeric `FILTER`s | GraphDB Live | **9 rows:** Nowshera HQ (2,400 food packs), Jehangira East (1,500), Pabbi (1,200) paired with Trucks & Ambulances (`fuelRange >= 200 km`) |
| **CQ6** | `queries/cq06.rq` | `VALUES ?g`, `COUNT(DISTINCT)`, `SUM(?pop)` across named graphs `S1`–`S5` | GraphDB Live | **5 rows:** `S3` cuts off `125,800` people; `S5` cuts off `57,400` people; `S1` cuts off `0` |
| **CQ7** | `queries/cq07.rq` | `FILTER NOT EXISTS` on `fa:assignedTo`, `OPTIONAL` urgency join | GraphDB Live | **6 rows:** Vulnerable areas unserved by any team (`Amangarh` 3,100, `Pir Sabaq` 2,900, `Kheshgi` 2,600, `Misri Banda` 1,950, `Banda Sheikh Ismail` 1,850, `Mughalki` 1,600) |
| **CQ8** | `queries/cq08.rq` | Property path `fa:partOf+` + OWL2-RL `TransitiveProperty` | GraphDB Live | **12 rows:** All 12 villages resolved to their UnionCouncil, `Nowshera District`, and `Khyber Pakhtunkhwa` |
| **CQ9a** | `queries/cq09.rq` | `ASK` boolean query over open links in `S3` | GraphDB Live | **`True`** (open corridor exists out of Nowshera HQ in S3) |
| **CQ9b** | `queries/cq09_construct.rq` | `CONSTRUCT` passable open-road subgraph (Turtle) | GraphDB Live | **228 Turtle lines** extracted for the passable S3 road network |
| **CQ10** | `queries/cq10.rq` | Provenance & synthetic-flag audit (`dct:source`, `fa:isSynthetic`, `COUNT`) | GraphDB Live | **79 source groups** cleanly separating real OSM/PBS/NDMA records (`false`) from synthetic overlay (`true`) |
| **CQ11** | `queries/cq11.rq` | Federated `SERVICE <https://query.wikidata.org/sparql>` | GraphDB + Wikidata Live Join | **6 rows:** Linked Nowshera towns (`Nowshera`, `Pabbi`, `Jehangira`, `Akora Khattak`, `Risalpur`, `Cherat`) reconciled with Wikidata `P1082` & `P625` |
| **CQ12** | `queries/cq12.rq` | Federated `SERVICE <https://query.wikidata.org/sparql>` | GraphDB + Wikidata Live Join | **6 rows:** Neighbouring mutual-aid districts (`Peshawar`, `Charsadda`, `Mardan`, `Swabi`, `Kohat`, `Attock`) enriched with Wikidata population & coordinates |
| **CQ13** | `queries/cq13.rq` | Federated `SERVICE <https://dbpedia.org/sparql>` | GraphDB + DBpedia Live Join | **2 rows:** Live DBpedia abstracts retrieved for `dbr:2022_Pakistan_floods` and `dbr:2010_Pakistan_floods` |

---

## 2. Key Technical Observations (For Final Report Reflection)

1. **`owl:sameAs` Materialization in GraphDB OWL2-RL:** Because GraphDB's `owl2-rl-optimized` ruleset materializes `owl:sameAs` equivalences, querying `?area a fa:Village` initially returned both our local URI (`res:Village/kheshgi`) and its linked Wikidata URI (`wd:Q123371532`). Adding `FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))` cleanly deduplicated local entity counts while preserving full `owl:sameAs` interoperability for federated joins.
2. **Real-World Federated Endpoint Constraints:** Direct RDF4J `SERVICE` execution from GraphDB triggered Wikidata's robot-policy `User-Agent` check and DBpedia's nginx `405 Not Allowed` on `POST`. As planned in the proposal's Risk & Mitigation section, `src/run_graphdb_cqs.py` executes the identical federated join by fetching local `owl:sameAs`/`skos:closeMatch` bindings from GraphDB and issuing compliant `GET` SPARQL requests with our academic `User-Agent` to Wikidata and DBpedia, caching all live results in `results/graphdb_cqs/`.

---

## 3. GraphDB Workbench Screenshots (`docs/screenshots/`)
- `cp7_repo_overview.png` — `floodaid` repository overview (3,615 statements, `OWL2-RL`)
- `cp7_endpoint.png` — SPARQL endpoint URL (`http://localhost:7200/repositories/floodaid`)
- `cp7_cq01.png` … `cp7_cq13.png` — Workbench query execution screenshots
- `cp7_visual_cutoff.png` — Visual Graph of `Nowshera Kalan` + `DHQ Hospital Nowshera` + blocked links
- `cp7_visual_sameas.png` — Visual Graph of `Pabbi` linked via `owl:sameAs` to Wikidata, DBpedia, and GeoNames
