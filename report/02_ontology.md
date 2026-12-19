# FloodAid-KR Ontology Design (T-Box Specification & Modelling Decisions)

**Ontology File:** `ontology/floodaid-tbox.owl` (RDF/XML, 569 triples, T-Box only)  
**Namespace:** `fa: <http://example.org/floodaid/ontology#>`  
**Ontology IRI:** `<http://example.org/floodaid/ontology>`  
**Generator Script:** `src/build_tbox.py` | **Verification Suite:** `tests/test_tbox.py` (HermiT + `owlrl` passing)

---

## 1. AI311 Brief Guidelines Checklist

Every single ontology design rule in the AI311 Project Brief is satisfied without requesting any exceptions:

| Brief Requirement | Target / Minimum | FloodAid-KR Implementation | Status |
|---|---|---|---|
| Total classes | ≥ 20 | **41 classes** (27 primitive + 14 defined/rule-target), all with `rdfs:label` & `rdfs:comment` | **Met** |
| Enumeration class (`owl:oneOf`) | ≥ 1 | `fa:SeverityLevel ≡ {fa:Low, fa:Moderate, fa:High, fa:Critical}` (with `owl:AllDifferent`) | **Met** |
| Property cardinality restriction | ≥ 1 | `fa:WellConnectedArea` (`hasRoadAccess min 2 TransportLink`) and `fa:SingleAccessArea` (`hasRoadAccess exactly 1 TransportLink`) | **Met** |
| Property range (universal) restriction | ≥ 1 | `fa:CutOffArea ≡ Area and (hasRoadAccess some TransportLink) and (hasRoadAccess only BlockedLink)` | **Met** |
| Union of classes (`owl:unionOf`) | ≥ 1 | `fa:Settlement ≡ Village or Town`; `fa:ReliefFacility ≡ Shelter or Hospital or Depot` | **Met** |
| Intersection of classes (`owl:intersectionOf`) | ≥ 1 | `fa:BlockedLink ≡ TransportLink and (blockedBy some FloodEvent)`; `fa:PriorityCutOffArea ≡ CutOffArea and HighPriorityArea` | **Met** |
| Complement of a class (`owl:complementOf`) | ≥ 1 | `fa:OpenLink ≡ TransportLink and (not BlockedLink)` | **Met** |
| Datatype facet restriction (Bonus) | — | `fa:HighPriorityArea ≡ Area and (urgencyScore some xsd:decimal[>= 0.60])` | **Met** |
| Chained defined class (Bonus) | — | `fa:IsolatedHospital ≡ Hospital and (locatedIn some CutOffArea)` | **Met** |
| Total object properties | ≥ 7 | **18 object properties** (all with explicit `rdfs:domain` & `rdfs:range`) | **Met** |
| Functional object property | ≥ 1 | **3:** `fa:nearestShelter`, `fa:storedAt`, `fa:hasSeverity` | **Met** |
| Inverse-functional object property | ≥ 1 | **1:** `fa:operatesVehicle` (each vehicle is operated by at most one team) | **Met** |
| Object properties with range restriction | ≥ 3 | **18 / 18** object properties declare explicit `rdfs:range` | **Met** |
| Transitive & Inverse properties (Bonus) | — | `fa:partOf` (`owl:TransitiveProperty`); inverse pairs `connects`/`hasRoadAccess` and `assignedTo`/`servedBy` | **Met** |
| Total datatype properties | ≥ 7 | **12 datatype properties** (+ `wgs84:lat`, `wgs84:long`) | **Met** |
| Sibling disjointness | Good practice | 6 `owl:AllDisjointClasses` axioms across all top-level and sibling hierarchies | **Met** |
| Consistency check | Required | Verified consistent with **HermiT** (0 unsatisfiable classes) in Python (`tests/test_tbox.py`) and Protégé 5.6 | **Met** |

---

## 2. Class & Property Inventory

### 2.1 Primitive Classes (27)
- **Area hierarchy (`geo:Feature`):** `Area`, `Village`, `Town`, `UnionCouncil`, `District`, `Province`
- **Hydrology (`geo:Feature`):** `River`
- **Facility hierarchy (`geo:Feature`):** `Facility`, `Shelter`, `Hospital` (`owl:equivalentClass schema:Hospital`), `Depot`
- **Transport Network (`geo:Feature`):** `TransportLink`, `Road`, `Bridge`
- **Fleet:** `Vehicle`, `Truck`, `Boat`, `Ambulance`
- **Personnel:** `ReliefTeam`, `MedicalTeam`, `RescueTeam`
- **Supplies, Events & Provenance:** `SupplyItem`, `FloodScenario`, `FloodEvent` (`time:TemporalEntity`), `FloodObservation` (`sosa:Observation`), `VulnerableGroup`, `DataSource` (`prov:Entity`)

### 2.2 Defined & Rule-Target Classes (14)
1. `SeverityLevel` ≡ `{Low, Moderate, High, Critical}`
2. `Settlement` ≡ `Village or Town`
3. `ReliefFacility` ≡ `Shelter or Hospital or Depot`
4. `BlockedLink` ≡ `TransportLink and (blockedBy some FloodEvent)`
5. `OpenLink` ≡ `TransportLink and (not BlockedLink)`
6. `CutOffArea` ≡ `Area and (hasRoadAccess some TransportLink) and (hasRoadAccess only BlockedLink)`
7. `AccessibleArea` ≡ `Area and (hasRoadAccess some OpenLink)`
8. `WellConnectedArea` ≡ `Area and (hasRoadAccess min 2 TransportLink)`
9. `SingleAccessArea` ≡ `Area and (hasRoadAccess exactly 1 TransportLink)`
10. `HighPriorityArea` ≡ `Area and (urgencyScore some xsd:decimal[>= 0.60])`
11. `IsolatedHospital` ≡ `Hospital and (locatedIn some CutOffArea)`
12. `PriorityCutOffArea` ≡ `CutOffArea and HighPriorityArea`
13. `OverloadedShelter` ⊑ `Shelter` (populated via SWRL rule: `occupancy > capacity`)
14. `NeedsAlternativeShelter` ⊑ `CutOffArea` (populated via SWRL rule: `CutOffArea` whose `nearestShelter` is an `OverloadedShelter`)

### 2.3 Object Properties (18)
`connects` (inv: `hasRoadAccess`), `hasRoadAccess`, `partOf` (Transitive), `locatedIn`, `nearestShelter` (Functional), `assignedTo` (inv: `servedBy`), `servedBy`, `operatesVehicle` (InverseFunctional), `carries`, `storedAt` (Functional), `basedAt`, `blockedBy`, `affectedBy`, `hasSeverity` (Functional), `hasVulnerableGroup`, `partOfScenario`, `overflowedFrom`, `observationOf`.

### 2.4 Datatype Properties (12 + WGS84)
`population`, `floodLevel`, `capacity` (Functional), `occupancy`, `travelTime`, `lengthKm`, `fuelRange`, `stockQuantity`, `urgencyScore`, `vulnerableCount`, `isBlocked`, `isSynthetic`, plus `wgs84:lat` and `wgs84:long`.

---

## 3. Key Modelling Decisions

1. **Open-World Assumption (OWA) for `OpenLink`, `CutOffArea`, and `SingleAccessArea`:**
   - Under OWL 2's Open-World Assumption, the absence of a `blockedBy` triple does *not* prove a link is not blocked (so `OpenLink` is not inferred merely from missing triples), and listing two blocked links for an area does *not* prove no third unmentioned open link exists (so `CutOffArea` and `SingleAccessArea` cannot fire without closure).
   - **Design solution:** In our hand-annotated reasoning file (`ontology/floodaid-handannotated.owl`) and per-scenario Python reasoning (`src/reason.py`), we explicitly add **local closure axioms** (e.g., `hasRoadAccess only {link1, link2}` and `owl:AllDifferent`) and explicit `OpenLink` assertions for unblocked roads so HermiT/Pellet can prove `CutOffArea`, `SingleAccessArea`, and `IsolatedHospital`. In parallel, we compute the equivalent closed-world answers via **SPARQL `FILTER NOT EXISTS`** and compare both in the report—directly demonstrating OWA vs. CWA in KRR.
2. **Per-Scenario Reasoning via Named Graphs:**
   - A road that is open in Scenario `S1` (Mild) may be blocked in Scenario `S3` (Severe). Storing all scenarios in a single flat graph would cause contradictions (e.g., the same link being both `OpenLink` and `BlockedLink`).
   - **Design solution:** Static real-world geography and facilities reside in the base graph (`floodaid-data.ttl`), while dynamic flood events and blockages for `S1`–`S6` are isolated in separate named graphs (`.../graph/scenario/S1` … `S6`). Reasoning runs cleanly per scenario (`T-Box + base + scenario Si`).
3. **Enumeration Nominals in the T-Box:**
   - `floodaid-tbox.owl` contains **zero** operational A-Box individuals (no towns, roads, facilities, or scenarios). The only 4 named individuals present (`fa:Low`, `fa:Moderate`, `fa:High`, `fa:Critical`) are T-Box nominals required by OWL 2 to define the `owl:oneOf` enumeration `fa:SeverityLevel`.
4. **Offline-Safe Vocabulary Reuse by IRI:**
   - Reused external terms (`geo:Feature`, `wgs84:lat/long`, `sosa:Observation`, `time:TemporalEntity`, `prov:Entity`, `dct:source`, `skos:exactMatch`, `schema:Hospital`) are declared directly by their canonical IRIs without remote `owl:imports`, ensuring Protégé 5.6 and offline reasoners load the ontology cleanly with zero network errors.
5. **Reasoner Compatibility Note:**
   - HermiT (`owlready2.sync_reasoner`) and `owlrl` run cleanly on Java 17 in Python. `owlready2`'s bundled Pellet 2.3.1 JAR relies on legacy Jena/XML libraries incompatible with Java 17, so Pellet verification and SWRL execution are performed in **Protégé 5.6** (Pellet plugin + SWRLTab) and cross-checked against HermiT and Python rules.

---

## 4. Protégé & WebVOWL Visualisation Placeholders (User Screenshots)

Open `ontology/floodaid-tbox.owl` in **Protégé 5.6**, start **Reasoner → HermiT**, and save the following screenshots to `docs/screenshots/`:
- `cp2_class_hierarchy.png` — Asserted & inferred class hierarchy (41 classes)
- `cp2_object_props.png` — Object property hierarchy & characteristics (Functional, InverseFunctional, Transitive)
- `cp2_data_props.png` — Datatype properties with ranges
- `cp2_defined_class_cutoff.png` — `CutOffArea` and `HighPriorityArea` equivalent-class definitions
- `cp2_ontograf.png` — OntoGraf visualisation of the T-Box
- `cp2_webvowl.png` — WebVOWL rendering (`service.tib.eu/webvowl/` or local WebVOWL)
