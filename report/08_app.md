# Bonus End-User Application: FloodAid-KR Knowledge-Graph Explorer (CP9)

**Application File:** `app/app.py` (Streamlit + Folium + NetworkX + GraphDB SPARQL)  
**Demo Script & Recording:** `docs/demo_script.md` and `docs/demo.mp4` (screen recording of the live application running on GraphDB)

---

## 1. Architecture (Strictly GraphDB SPARQL-Driven)

The Streamlit application acts as a thin, interactive **Knowledge-Graph & Reasoning Explorer** over our published GraphDB SPARQL endpoint (`http://localhost:7200/repositories/floodaid`). No hardcoded scenario tables are embedded in the UI; every map marker, road status, priority explanation, and depot match is retrieved via live SPARQL queries against the named scenario graphs (`S1`–`S5`).

| App Page | Primary SPARQL / KR Backend | User Value | Screenshot File |
|---|---|---|---|
| **1. Scenario Map** | Live `SELECT` over `GRAPH gscen:Si` (`Area`, `TransportLink`, `Facility`, `wgs84:lat/long`) | Visualizes urgency-colored settlements, open vs. blocked roads/bridges, and facility alerts across `S1`–`S5` | `cp9_map.png` |
| **2. Reasoning & Priority Explorer** | HermiT + SWRL summary (`results/python_reasoning_summary.json`) + live **CQ3** | Displays inferred `CutOffArea`, `IsolatedHospital`, `OverloadedShelter`, `NeedsAlternativeShelter`, and transparent `"Why"` explanations with `dct:source` | `cp9_priority.png` |
| **3. Open-Road Route Planner** | Live open-link subgraph (`CQ9`) + admissible A\* (`networkx`) | Computes shortest passable route from any depot to a target area, and flags `CutOffArea`s requiring boats/airlift | `cp9_route.png` |
| **4. Resource & Depot Matcher** | Live **CQ5** (parameterized stock/range sliders) + **CQ7** | Matches depots with sufficient stock & long-range vehicles and highlights unserved vulnerable zones | `cp9_allocation.png` |
| **5. 5-Star Linked Data Explorer** | Federated **CQ11**, **CQ12** (Wikidata) & **CQ13** (DBpedia) with cache fallback | Demonstrates real-world value of 5-star linking: census reconciliation, mutual-aid districts, and historical flood context | `cp9_linked.png` |

---

## 2. Running the Application

```powershell
# Ensure GraphDB Desktop is running on http://localhost:7200 with repository 'floodaid'
.\.venv\Scripts\streamlit.exe run app\app.py
```
