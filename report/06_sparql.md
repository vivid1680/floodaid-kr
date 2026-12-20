# SPARQL Validation & Linked-Data Querying via GraphDB (CP7)

**Endpoint:** `http://localhost:7200/repositories/floodaid` (`OWL2-RL Optimized`, 8,672 total statements: 3,615 explicit + 5,057 inferred, 2.40× expansion ratio)  
**Query Set:** `queries/cq01.rq` … `queries/cq13.rq` + `queries/cq09_construct.rq` (14 queries total)  
**Saved Live Results:** `results/graphdb_cqs/*.csv`, `*.json`, `*.ttl`

---

## 1. Execution Summary (All 14 Queries Verified Live)

| CQ | Query File | SPARQL Features Exercised | Execution Mode | Result Summary |
|---|---|---|---|---|
| **CQ1** | `queries/cq01.rq` | `SELECT DISTINCT`, `GRAPH gscen:S3`, nested `FILTER NOT EXISTS`, `COUNT` | GraphDB Workbench & API | **3 rows:** `Nowshera Kalan` (68,400 pop, 4 blocked links), `Kheshgi` (31,500 pop, 5 blocked), `Pir Sabaq` (26,400 pop, 5 blocked) — total **126,300 residents** |
| **CQ2** | `queries/cq02.rq` | Double `FILTER NOT EXISTS`, cross-graph join (`nearestShelter` + `occupancy`) | GraphDB Workbench & API | **3 rows:** `Kheshgi`, `Nowshera Kalan`, `Pir Sabaq` have no shelter reachable over open roads |
| **CQ3** | `queries/cq03.rq` | `ORDER BY DESC`, `LIMIT 10`, `OPTIONAL`, `BIND(IF(NOT EXISTS...))` | GraphDB Workbench & API | **10 rows:** Top-ranked `Nowshera Kalan` (`0.834`, 3.16 m), `Pir Sabaq` (`0.759`, 3.37 m), `Kheshgi` (`0.743`, 3.11 m) |
| **CQ4** | `queries/cq04.rq` | `UNION`, numeric comparison (`?occ > ?cap`), `CONCAT`, local-namespace filter | GraphDB Workbench & API | **4 rows (zero duplicates):** `IsolatedHospital` (`DHQ Hospital Nowshera`) + 3 `OverloadedShelter`s (`GGHS Nowshera Kalan` 640/500, `GHS Pabbi` 470/350, `GHS Pir Sabaq` 360/280) |
| **CQ5** | `queries/cq05.rq` | Multi-hop joins (`SupplyItem → Depot ← Vehicle`), numeric `FILTER`s | GraphDB Workbench & API | **9 rows:** Nowshera HQ (2,400 food packs), Jehangira East (1,500), Pabbi (1,200) paired with Trucks & Ambulances (`fuelRange >= 200 km`) |
| **CQ6** | `queries/cq06.rq` | `VALUES ?g`, subquery, `COUNT(DISTINCT)`, `SUM(?pop)` across `S1`–`S5` | GraphDB Workbench & API | **2 cut-off scenarios:** `S3` cuts off **3 areas (126,300 residents)**; `S5` cuts off **2 areas (57,900 residents)**; `S1`, `S2`, `S4` cut off 0 areas |
| **CQ7** | `queries/cq07.rq` | `FILTER NOT EXISTS` on `fa:assignedTo`, `OPTIONAL` urgency join | GraphDB Workbench & API | **6 rows:** Vulnerable areas unserved by any team (`Amangarh` 3,100, `Pir Sabaq` 2,900, `Kheshgi` 2,600, `Misri Banda` 1,950, `Banda Sheikh Ismail` 1,850, `Mughalki` 1,600) |
| **CQ8** | `queries/cq08.rq` | Property path `fa:partOf+` + OWL2-RL `TransitiveProperty` | GraphDB Workbench & API | **12 rows:** All 12 villages resolved to their UnionCouncil, `Nowshera District`, and `Khyber Pakhtunkhwa` |
| **CQ9a** | `queries/cq09.rq` | `ASK` boolean query over open links in `S3` | GraphDB Workbench & API | **`True`** (open corridor exists out of Nowshera HQ in S3) |
| **CQ9b** | `queries/cq09_construct.rq` | `CONSTRUCT` passable open-road subgraph (Turtle) | GraphDB Workbench & API | **228 Turtle lines** extracted for the passable S3 road network |
| **CQ10** | `queries/cq10.rq` | Provenance & synthetic-flag audit (`dct:source`, `fa:isSynthetic`, `COUNT`) | GraphDB Workbench & API | **79 source groups** cleanly separating real OSM/PBS/NDMA records (`false`) from synthetic overlay (`true`) |
| **CQ11** | `queries/cq11.rq` | Standard `SERVICE` query text saved; executed via **client-side Python federated join** (GraphDB + Wikidata GET) | Client-Side Federated Join | **6 rows:** Wikidata returns coordinates (`wdt:P625`) for **6/6 towns** and population (`wdt:P1082`) for **3/6** (`Nowshera` 118,594, `Akora Khattak` 20,157, `Risalpur` 36,653); `Pabbi`, `Jehangira`, and `Cherat` have blank population on Wikidata |
| **CQ12** | `queries/cq12.rq` | Standard `SERVICE` query text saved; executed via **client-side Python federated join** (GraphDB + Wikidata GET) | Client-Side Federated Join | **6 rows:** Wikidata returns coordinates (`wdt:P625`) for **6/6 neighbouring districts** and population (`wdt:P1082`) for **2/6** (`Attock` 2,170,423, `Charsadda` 1,616,198); `Kohat`, `Mardan`, `Peshawar`, and `Swabi` have blank population on Wikidata |
| **CQ13** | `queries/cq13.rq` | Standard `SERVICE` query text saved; executed via **client-side Python federated join** (GraphDB + Wikidata & DBpedia GET) | Client-Side Federated Join | **2 rows:** Canonical DBpedia labels (`2010 Pakistan floods`, `2022 Pakistan floods`) joined with Wikidata descriptions, start date (`2022-06-14` for 2022; blank for 2010), and recorded deaths (`1,781` in 2010; `1,666` in 2022). *(Live DBpedia omits `dbo:abstract` for both events.)* |

---

## 2. Key Technical Observations (For Final Report Reflection)

1. **`owl:sameAs` Materialization in GraphDB OWL2-RL:** Because GraphDB's `owl2-rl-optimized` ruleset materializes `owl:sameAs` equivalences, unfiltered queries initially returned duplicate rows pairing local `res:` URIs with linked Wikidata URIs (e.g., 8 rows instead of 4 on CQ4). Adding `FILTER(STRSTARTS(STR(?uri), "http://example.org/floodaid/resource/"))` cleanly eliminated every duplicate across CQ1–CQ8 while preserving `owl:sameAs` interoperability for CQ11–CQ12.
2. **Isolating Validation Scenario S6 from Aggregations:** Because `S6` intentionally injects a disconnected test node (`bad_negative_pop_village`, `population = -500`) to test SHACL failure, `CQ6` explicitly requires `?anyLink fa:connects ?area` and `FILTER(?pop >= 0)` so disconnected validation-test artifacts never corrupt cross-scenario population totals (`S3 = 126,300`, `S5 = 57,900` — exact match with `CQ1` and `src/reason.py`).
3. **Standard `SERVICE` Queries vs. Client-Side Federated Execution & Real Data Gaps (CQ11–CQ13):** Standard SPARQL 1.1 `SERVICE` syntax is preserved in `queries/cq11.rq`–`cq13.rq`. Because Wikidata's public endpoint rejects GraphDB's default JVM `User-Agent` and DBpedia's public endpoint omits `dbo:abstract` (and attaches an alternate label `"2022 Quetta floods"` to `dbr:2022_Pakistan_floods`), all three queries (`CQ11`–`CQ13`) are executed via **client-side federated joins in Python** (`src/run_graphdb_cqs.py`), caching exact results in `results/graphdb_cqs/`. Furthermore, the returned tables expose genuine Linked Open Data sparsity in Pakistan: Wikidata has coordinates for all 6 towns and 6 neighbouring districts, but population (`wdt:P1082`) is missing for 3/6 towns and 4/6 neighbouring districts—reinforcing why a local flood-relief knowledge graph is necessary.
