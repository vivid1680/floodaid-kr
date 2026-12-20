# FloodAid-KR Data Inventory & Provenance (`data/`)

**Last Updated:** 19 December 2026  
**Geographic Scope:** Nowshera District, Khyber Pakhtunkhwa (KP), Pakistan (`33.75°N–34.15°N, 71.68°E–72.32°E`)

---

## 1. Grounded vs. Synthetic Entity Breakdown

In response to the proposal review (*"Much of the operational data is synthetic"*), we anchored the core spatial, facility, and historical layers in real public sources while explicitly documenting where sub-district populations and corridor lengths were approximated, and flagging all operational/scenario overlays with `is_synthetic=True` (`fa:isSynthetic true` in RDF).

| Layer | File | Rows | Entity Types | Grounding & Approximations |
|---|---|---:|---|---|
| **Real-Grounded** | `data/clean/areas.csv` | 27 | 1 Province, 1 District, 3 Tehsil UC-groups, 22 Towns/Villages | Real OSM places/coords & PBS 2023 district/tehsil totals; town/village populations approximated (24/27 rounded to hundreds) |
| **Real-Grounded** | `data/clean/transport_links.csv` | 52 | 41 Roads + 11 Bridges along real Nowshera corridors (N-5, M-1, Kabul River crossings) | Real corridors & crossings; zone-to-zone connections hand-defined with lengths approximated as Haversine × 1.22 |
| **Real-Grounded** | `data/clean/facilities.csv` | 15 | 5 Hospitals, 7 Candidate Shelters (schools/relief camps), 3 Depots (stations/HQ) | Real OSM IDs/coords for major facilities; KP Health/PDMA names for remaining local sites |
| **Real** | `data/clean/rivers.csv` | 3 | Kabul River, Indus River, Bara River | Real (OSM & Wikidata) |
| **Real** | `data/clean/historical_floods.csv` | 2 | 2022 & 2010 Pakistan Floods (Nowshera impact) | Real (NDMA / PDMA KP / USAID) |
| **Subtotal (Base Grounded)** | **5 clean CSVs** | **99** | **Core geographic, corridor, facility & historical KG** | **74.4% of 133 base entities** (excludes dynamic scenario tables below) |
| **Synthetic (Flagged)** | `data/synthetic/vehicles.csv` | 9 | 4 Trucks, 3 Boats, 2 Ambulances | Synthetic (`is_synthetic=True`) |
| **Synthetic (Flagged)** | `data/synthetic/teams.csv` | 6 | 4 RescueTeams, 2 MedicalTeams | Synthetic (`is_synthetic=True`) |
| **Synthetic (Flagged)** | `data/synthetic/supplies.csv` | 9 | Food Packs, Family Tents, Medical Kits across 3 depots | Synthetic (`is_synthetic=True`) |
| **Synthetic (Flagged)** | `data/synthetic/vulnerable_groups.csv` | 10 | Floodplain vulnerable household groups | Synthetic (`is_synthetic=True`) |
| **Synthetic (Dynamic State)** | `data/synthetic/shelter_status.csv` | 7 | Shelter capacities & S1/S3 occupancies | Synthetic (`is_synthetic=True`) |
| **Synthetic (Dynamic State)** | `data/synthetic/scenarios.csv`, `scenario_blockages.csv`, `scenario_observations.csv` | 6 / 38 / 132 | Named-graph flood scenarios `S1`–`S6` | Synthetic (`is_synthetic=True`) |

---

## 2. Raw Sources, Licences & Cleaning Steps

1. **OpenStreetMap (Nominatim API, fetched 19 Dec 2026)** — *Licence: ODbL 1.0*
   - Raw extracts: `data/raw/osm_nominatim_places.json` (22 settlements with bilingual English & Urdu names and OSM IDs) and `data/raw/osm_nominatim_facilities.json` (hospitals, schools, stations).
   - **Cleaning Step (Bounding-Box Disambiguation):** Two unbounded Nominatim fallback hits matched *Nowshera Virkan* in Gujranwala, Punjab (`lat ≈ 31.96°N`). Both were automatically removed by enforcing the Nowshera District KP bounding box (`33.75 ≤ lat ≤ 34.15`, `71.68 ≤ lon ≤ 72.32`).
   - **Road Lengths & Travel Times:** Computed via Haversine distance × 1.22 road-sinuosity factor divided by corridor speed limit (30–65 km/h).
2. **Pakistan Bureau of Statistics (PBS) 2023 Digital Census** — *Licence: Public Government Data*
   - Anchored to the official PBS 2023 Nowshera District total (`1,740,705`) and three tehsils (Nowshera, Pabbi, Jehangira). Because machine-readable union-council/settlement tables were unavailable, individual town and village populations in `data/clean/areas.csv` are approximated to rounded hundreds (`24 of 27` entries are multiples of 100) rather than exact census counts.
3. **NDMA, PDMA KP & Rescue 1122 KP Reports (2010 & 2022)** — *Licence: Public Government Reports*
   - Real flood dates (`2022-08-26` to `2022-09-10`, `2010-07-28` to `2010-08-18`), national affected/displaced counts (USAID Fact Sheet #8, 30 Sep 2022), and Kabul River overflow calibration.
4. **Seeded Synthetic Overlay (`src/make_synthetic.py`, seed=42)** — *Licence: CC-BY-4.0*
   - Reproducibly generates fleet, teams, supply stocks, shelter occupancies, and scenarios `S1`–`S6`.

---

## 3. Automated Validation (`tests/test_data.py`)

Run `pytest tests/test_data.py -v` to verify:
- Every area has a positive population and valid KP coordinates.
- The 22-settlement transport network is **100% connected** in Scenario `S1`.
- Scenario `S3` cuts off all road/bridge links to `pir_sabaq`, `kheshgi`, and `nowshera_kalan` (enabling `CutOffArea` and `IsolatedHospital` inferences).
- Every synthetic row is flagged `is_synthetic=True`, and real entities exceed 70% of the base graph.
