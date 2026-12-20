# Reasoning Scenarios & Validation in Protégé (CP3)

**Files:**
- `ontology/floodaid-handannotated.owl` — 21 hand-picked Nowshera individuals importing `floodaid-tbox.owl` (resolved offline via `ontology/catalog-v001.xml`), with local closure axioms, `owl:AllDifferent`, and the DL-safe SWRL rule `NeedsAlternativeShelterRule` (100% HermiT-compatible). *Note: This file is a standalone Protégé T-Box test fixture (using an illustrative population of `55,200` for Pabbi), whereas the full PBS 2023 Census graph in `rdf/floodaid-data.ttl` uses `64,800` for Pabbi.*
- `ontology/floodaid-swrl-rules.owl` — Companion SWRL file importing `floodaid-handannotated.owl` and adding `OverloadedShelterRule` (`swrlb:greaterThan`), executed live in Protégé 5.6's **SWRLTab (Drools)** (317 axioms exported → 687 inferred axioms transferred back to OWL in 280 ms) and cross-verified automatically in Python (`src/reason.py` and `tests/test_reasoning_and_queries.py`).
- `ontology/floodaid-inconsistent-test.owl` — Deliberate inconsistency test ontology containing **3 distinct logical contradictions**, for which HermiT derives **4 minimal justifications** (contradiction #3 admits two proof paths: via explicit `FloodEvent` typing and via `blockedBy`'s `rdfs:range FloodEvent`).
- `tests/test_handannotated.py` — Automated HermiT verification suite (`2 passed in 2.06s`).

---

## 1. Reasoning Scenarios Matrix (Asserted Facts → Inferred Knowledge)

| # | Scenario / Test Case | Asserted Facts (Never Stating the Inferred Class) | Inferred by Reasoner | OWL / SWRL Mechanism |
|---|---|---|---|---|
| **R1** | **Blocked Transport Link** (`Bridge/bridge_kabul_pabbi`) | `rdf:type fa:Bridge`; `fa:blockedBy ev_s3_kabul` | `fa:BlockedLink` | Intersection + existential (`TransportLink and blockedBy some FloodEvent`) |
| **R2** | **Single-Access Cut-Off Town** (`Town/pabbi`) | `rdf:type fa:Town`; `bridge_kabul_pabbi connects pabbi`; `urgencyScore 0.82`; closure `hasRoadAccess only {bridge_kabul_pabbi}` | `fa:Settlement`, `fa:CutOffArea`, `fa:SingleAccessArea`, `fa:HighPriorityArea`, `fa:PriorityCutOffArea`, `hasRoadAccess bridge_kabul_pabbi` | Union + Inverse + Universal (`only`) + Exact cardinality (`= 1`) + Datatype facet (`>= 0.60`) + Intersection |
| **R3** | **Multi-Link Cut-Off Village** (`Village/pir_sabaq`) | `rdf:type fa:Village`; connected to 2 distinct blocked roads (`road_pir_sabaq_north`, `road_pir_sabaq_south`); closure `hasRoadAccess only {both}`; `urgencyScore 0.74` | `fa:Settlement`, `fa:CutOffArea`, `fa:WellConnectedArea`, `fa:HighPriorityArea`, `fa:PriorityCutOffArea` | Universal (`only`) + Min cardinality (`min 2`) + `owl:AllDifferent` |
| **R4** | **Accessible Well-Connected Town** (`Town/jehangira`) | `rdf:type fa:Town`; connected to 2 distinct `fa:OpenLink`s; `team_alpha assignedTo jehangira`; `urgencyScore 0.45` | `fa:Settlement`, `fa:AccessibleArea`, `fa:WellConnectedArea`, `fa:servedBy team_alpha` (NOT `CutOffArea`, NOT `HighPriorityArea`) | Existential (`some OpenLink`) + Min cardinality (`min 2`) + Inverse (`assignedTo`/`servedBy`) |
| **R5** | **Chained Hospital Isolation** (`Hospital/pabbi_satellite_hospital`) | `rdf:type fa:Hospital`; `fa:locatedIn Town/pabbi` | `fa:ReliefFacility`, `schema:Hospital`, **`fa:IsolatedHospital`** | Chained defined class (`Hospital and locatedIn some CutOffArea`) |
| **R6** | **Transitive Administrative Hierarchy** (`Town/pabbi`) | `pabbi partOf pabbi_uc`; `pabbi_uc partOf nowshera` | **`pabbi fa:partOf District/nowshera`** | `owl:TransitiveProperty(partOf)` |
| **R7** | **SWRL Rule 1 — Overloaded Shelter** (`Shelter/shelter_pabbi_high_school`) | `rdf:type fa:Shelter`; `capacity 300`; `occupancy 420` | **`fa:OverloadedShelter`** (SWRLTab / Drools / Pellet / Python) | `Shelter(?s) ^ capacity(?s,?c) ^ occupancy(?s,?o) ^ swrlb:greaterThan(?o,?c) -> OverloadedShelter(?s)` |
| **R8** | **SWRL Rule 2 — Chained Shelter Alert** (`Town/pabbi`) | `pabbi` inferred `CutOffArea`; `nearestShelter shelter_pabbi_high_school` (inferred `OverloadedShelter`) | **`fa:NeedsAlternativeShelter`** | `CutOffArea(?a) ^ nearestShelter(?a,?s) ^ OverloadedShelter(?s) -> NeedsAlternativeShelter(?a)` |

---

## 2. Deliberate Inconsistency Tests & Repair (`floodaid-inconsistent-test.owl`)

To validate logical integrity, `ontology/floodaid-inconsistent-test.owl` introduces three deliberate contradictions. Running **HermiT** (or **Pellet**) immediately flags the ontology as **Inconsistent**, and clicking **Explain** in Protégé displays the exact minimal justification for each:

1. **Disjoint Class Violation (`Facility/bad_shelter_hospital`):** Asserted as both `fa:Shelter` and `fa:Hospital`, contradicting `owl:AllDisjointClasses(Shelter, Hospital, Depot)`. *Repair:* Remove the erroneous `fa:Shelter` assertion.
2. **Functional Property Violation (`Truck/bad_truck_two_capacities`):** Asserted with two distinct integer values for `fa:capacity` (`5000` and `7500`), contradicting `owl:FunctionalProperty(capacity)`. *Repair:* Retain the verified capacity (`5000`) and delete the conflicting duplicate.
3. **Complement Contradiction (`Bridge/bad_open_and_blocked_bridge`):** Asserted as `fa:OpenLink` (`TransportLink and not BlockedLink`) while also `fa:blockedBy ev_test_contradiction` (which infers `fa:BlockedLink`). *Repair:* Remove the stale `fa:OpenLink` assertion once the flood blockage is recorded (and isolate scenarios in named graphs).

---

## 3. Reasoner Comparison: HermiT vs. Pellet & SWRLTab (Drools)

| Feature | HermiT 1.4 (Protégé & Python `owlready2`) | Pellet / SWRLTab Drools (Protégé 5.6) |
|---|---|---|
| Full OWL 2 DL classification (`CutOffArea`, `IsolatedHospital`, cardinalities, datatype facets) | **Full support** (fast, verified via `pytest`) | **Full support** (identical class & property inferences) |
| Inconsistency detection & justifications | **Full support** (catches all 3 violations) | **Full support** |
| DL-safe SWRL rules without built-ins (`NeedsAlternativeShelterRule`) | **Supported** | **Supported** |
| SWRL built-in atoms (`swrlb:greaterThan` in `OverloadedShelterRule`) | Not supported (`IllegalArgumentException`) | **Executed live in Protégé SWRLTab (Drools)** (2 rules, 687 inferred axioms) & cross-verified in Python (`src/reason.py`, Section 7) |
