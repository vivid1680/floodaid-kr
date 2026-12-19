# RDF Conversion Pipeline & SHACL Validation (CP5)

**Scripts & Artifacts:**
- Conversion script: `src/convert.py` (`pandas` + `rdflib`, tested on 5-settlement slice `rdf/floodaid-slice-5.ttl` first)
- Base RDF graph: `rdf/floodaid-data.ttl` (**1,293 triples**)
- Named-graph scenarios: `rdf/scenarios/S1.trig` … `S6.trig` (**1,623 triples** across 6 named graphs)
- Full OWL ontology (with individuals): `ontology/floodaid-full.owl` (**2,134 triples**, RDF/XML)
- SHACL shapes: `shapes/floodaid-shapes.ttl` (5 NodeShapes)
- Validation script & report: `src/validate.py` → `results/shacl_validation_report.md`
- Automated tests: `tests/test_conversion_shacl.py`

---

## 1. URI Scheme

| Resource Kind | Pattern | Concrete Example |
|---|---|---|
| T-Box Ontology Terms | `http://example.org/floodaid/ontology#<Term>` (`fa:`) | `fa:CutOffArea`, `fa:hasRoadAccess`, `fa:urgencyScore` |
| A-Box Individuals | `http://example.org/floodaid/resource/<Class>/<slug>` (`res:`) | `res:Town/pabbi`, `res:Bridge/bridge_kabul_nowshera_pir_sabaq` |
| Scenario Named Graphs | `http://example.org/floodaid/graph/scenario/<S1..S6>` | `http://example.org/floodaid/graph/scenario/S3` |

Labels carry BCP-47 language tags (`@en` on all entities, `@ur` on Nowshera settlements and rivers directly from OpenStreetMap). Every entity carries `dct:source`, `dct:license`, and `fa:isSynthetic` (`false` for real OSM/PBS/NDMA facts, `true` for the operational overlay).

---

## 2. CSV-to-RDF Mapping Table

| Source CSV | CSV Column | RDF Predicate / Class | Datatype / Target |
|---|---|---|---|
| `data/clean/areas.csv` | `class` | `rdf:type` | `fa:Province`, `fa:District`, `fa:UnionCouncil`, `fa:Town`, `fa:Village` |
| `data/clean/areas.csv` | `label_en`, `label_ur` | `rdfs:label` | `@en`, `@ur` literals |
| `data/clean/areas.csv` | `part_of` | `fa:partOf` | `res:<ParentClass>/<parent_id>` |
| `data/clean/areas.csv` | `population` | `fa:population` | `xsd:integer` |
| `data/clean/areas.csv` | `lat`, `lon` | `wgs84:lat`, `wgs84:long` | `xsd:decimal` |
| `data/clean/areas.csv` | `source`, `osm_ref`, `is_synthetic` | `dct:source`, `dct:license`, `fa:isSynthetic` | Literal / URI / `xsd:boolean` |
| `data/clean/transport_links.csv` | `class` (`Road`/`Bridge`) | `rdf:type` | `fa:Road`, `fa:Bridge` |
| `data/clean/transport_links.csv` | `area_a`, `area_b` | `fa:connects` (×2) | `res:<Class>/<area_id>` |
| `data/clean/transport_links.csv` | `length_km`, `travel_time_min` | `fa:lengthKm`, `fa:travelTime` | `xsd:decimal` |
| `data/clean/facilities.csv` | `class`, `located_in`, `lat`, `lon` | `rdf:type`, `fa:locatedIn`, `wgs84:lat/long` | `fa:Hospital`, `fa:Shelter`, `fa:Depot` |
| `data/clean/rivers.csv` | `label_en`, `label_ur` | `rdf:type fa:River`, `rdfs:label` | `@en`, `@ur` |
| `data/clean/historical_floods.csv` | `severity`, `river_id` | `fa:hasSeverity`, `fa:overflowedFrom` | `fa:Critical`, `res:River/kabul_river` |
| `data/synthetic/vehicles.csv` | `based_at`, `capacity`, `fuel_range_km` | `fa:basedAt`, `fa:capacity`, `fa:fuelRange` | Depot URI, `xsd:integer`, `xsd:decimal` |
| `data/synthetic/teams.csv` | `operates_vehicle`, `assigned_to` | `fa:operatesVehicle`, `fa:assignedTo` | Vehicle URI, Area URI |
| `data/synthetic/supplies.csv` | `stored_at`, `stock_quantity` | `fa:storedAt`, `fa:stockQuantity` | Depot URI, `xsd:integer` |
| `data/synthetic/vulnerable_groups.csv` | `area_id`, `vulnerable_count` | `fa:hasVulnerableGroup`, `fa:vulnerableCount` | VulnerableGroup URI, `xsd:integer` |
| `data/synthetic/scenario_*.csv` | `link_id`, `flood_level_m`, `occupancy` | `fa:blockedBy`, `fa:isBlocked`, `fa:floodLevel`, `fa:urgencyScore`, `fa:occupancy` | Named graph `.../graph/scenario/S1..S6` |

---

## 3. Generated Triple Counts

| File | Format | Scope | Triples |
|---|---|---|---:|
| `rdf/floodaid-slice-5.ttl` | Turtle | 5-settlement test slice | 372 |
| `rdf/floodaid-data.ttl` | Turtle | Base graph (all 27 areas, 52 links, 15 facilities, 3 rivers, 2 floods, fleet, teams, supplies) | **1,293** |
| `rdf/scenarios/S1.trig` | TriG (Named Graph) | Scenario S1 (Mild Monsoon Rise) | 255 |
| `rdf/scenarios/S2.trig` | TriG (Named Graph) | Scenario S2 (Moderate Kabul Flood) | 269 |
| `rdf/scenarios/S3.trig` | TriG (Named Graph) | Scenario S3 (Severe 2022-Scale Flood) | 272 |
| `rdf/scenarios/S4.trig` | TriG (Named Graph) | Scenario S4 (Critical Bridge Failure) | 271 |
| `rdf/scenarios/S5.trig` | TriG (Named Graph) | Scenario S5 (Severe + Scarce Resources) | 272 |
| `rdf/scenarios/S6.trig` | TriG (Named Graph) | Scenario S6 (Deliberate SHACL/OWL Violations) | 284 |
| `ontology/floodaid-full.owl` | RDF/XML | Complete OWL file (T-Box + Base + S3) | **2,134** |

---

## 4. SHACL Validation Results (`pyshacl`)

| Scenario | Shapes Checked | Conforms? | Notes |
|---|---|---|---|
| **S1 – S5** | `AreaShape`, `TransportLinkShape`, `ShelterShape`, `VehicleShape`, `FloodObservationShape` | **PASS (`True`)** | Zero constraint violations across all valid scenarios |
| **S6** | Same 5 NodeShapes | **FAIL (`False`, expected)** | Catches all deliberate errors: negative population (`-500`), `urgencyScore > 1.0` (`1.45`), Shelter typed as Hospital, negative occupancy (`-10`), dangling road connecting only 1 area, and negative length (`-2.5 km`) |

Full `pyshacl` validation transcript is saved in `results/shacl_validation_report.md`.
