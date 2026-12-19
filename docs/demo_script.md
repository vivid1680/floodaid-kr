# FloodAid-KR 3-Minute Demo Screen-Recording Script (`docs/demo.mp4`)

*Note: There is no live viva or presentation. Record a clean 3-minute screen capture of the Streamlit app running against GraphDB and upload `docs/demo.mp4` with M4.*

## Before Recording
1. Ensure **GraphDB Desktop** is running (`http://localhost:7200`, repository `floodaid` loaded).
2. Start the Streamlit app outside the sandbox:
   ```powershell
   .\.venv\Scripts\streamlit.exe run app\app.py
   ```
3. Open `http://localhost:8501` in Chrome and maximize the window.

---

## Walkthrough Script (3 Minutes)

- **0:00 – 0:25 | Intro & GraphDB Connection:**
  - Show the green **GraphDB Connected (3,615 statements)** badge in the sidebar.
  - Explain: *"FloodAid-KR is an OWL 2 / 5-star Linked Data knowledge graph for flood relief in Nowshera District, KP. Every page queries our local GraphDB SPARQL endpoint."*
- **0:25 – 1:05 | Page 1 — Scenario Map (`S1` → `S3`):**
  - Start on **S1 (Mild)**: point out `0` cut-off areas and connected blue road network.
  - Switch dropdown to **S3 (Severe 2022-Scale Flood)**: show `3` cut-off areas (`Nowshera Kalan`, `Kheshgi`, `Pir Sabaq`) turning red, `125,800` cut-off population, and dashed red blocked bridges along the Kabul River. Click `DHQ Hospital Nowshera` inside `Nowshera Kalan`.
- **1:05 – 1:45 | Page 2 — Reasoning & Priority Explorer:**
  - Highlight the 4 inferred alert banners from **HermiT + SWRL**: `CutOffArea`, `IsolatedHospital (DHQ Hospital Nowshera)`, `OverloadedShelter` (3 shelters), and `NeedsAlternativeShelter`.
  - Scroll the Top-10 Priority table showing transparent `"Why Ranked Here"` explanations and `dct:source` provenance.
- **1:45 – 2:20 | Page 3 & Page 4 — Route Planner & Depot Matcher:**
  - On **Page 3**, pick `Depot @ Nowshera` → `Jehangira` (open A\* route found with hop-by-hop travel time), then switch target to `Pir Sabaq` (red alert: no open road route because it is an inferred `CutOffArea` → rescue boat needed).
  - On **Page 4**, adjust the stock/range sliders to show live **CQ5** depot/vehicle matching and **CQ7** unserved vulnerable areas.
- **2:20 – 3:00 | Page 5 — 5-Star Linked Data (Federated):**
  - Click through **CQ11** (Nowshera towns vs. Wikidata), **CQ12** (6 neighbouring mutual-aid districts from Wikidata), and **CQ13** (2010 & 2022 Pakistan flood abstracts from DBpedia).
  - Wrap up: *"All ontology files, SHACL shapes, SPARQL queries, and pytest suites are included in the M4 submission."*
