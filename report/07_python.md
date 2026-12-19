# Reasoning & SPARQL Execution in Python (CP8)

**Scripts & Test Suites:**
- `src/reason.py` — Per-scenario HermiT (`owlready2`) + SWRL rule engine + `owlrl` fallback + SPARQL `FILTER NOT EXISTS` Closed-World comparison (`results/python_reasoning_summary.json`, `results/python_reasoning_report.md`)
- `src/run_queries.py` — Dual-engine SPARQL runner comparing live **GraphDB** (`http://localhost:7200/repositories/floodaid`) against a local **`rdflib.Dataset`** (`results/query_engine_comparison.csv`)
- `tests/test_reasoning_and_queries.py` — Hand-checked pytest suite for `S1`, `S3`, `S6`, and local CQs (`4 passed in 9.57s`)

---

## 1. Per-Scenario Reasoning Results (`src/reason.py`)

| Scenario | HermiT Consistent? | Inferred `CutOffArea` (OWL + Closure) | SPARQL `NOT EXISTS` (CWA) | OWA == CWA? | Inferred `IsolatedHospital` | SWRL `OverloadedShelter` | SWRL `NeedsAlternativeShelter` |
|---|---|---|---|---|---|---|---|
| **S1** (Mild) | **Yes** | *(none)* | *(none)* | **True** | *(none)* | *(none)* | *(none)* |
| **S2** (Moderate) | **Yes** | *(none)* | *(none)* | **True** | *(none)* | *(none)* | *(none)* |
| **S3** (Severe) | **Yes** | `kheshgi`, `nowshera_kalan`, `pir_sabaq` | `kheshgi`, `nowshera_kalan`, `pir_sabaq` | **True** | `hosp_dhq_nowshera` | `shelter_gghs_nowshera_kalan`, `shelter_ghs_pabbi`, `shelter_ghs_pir_sabaq` | `kheshgi`, `nowshera_kalan`, `pir_sabaq` |
| **S4** (Bridge Failure) | **Yes** | *(none)* | *(none)* | **True** | *(none)* | *(none)* | *(none)* |
| **S5** (Scarce Resources) | **Yes** | `kheshgi`, `pir_sabaq` | `kheshgi`, `pir_sabaq` | **True** | *(none)* | `shelter_gghs_nowshera_kalan`, `shelter_ghs_pabbi`, `shelter_ghs_pir_sabaq` | `kheshgi`, `pir_sabaq` |
| **S6** (Validation Test) | **No (Expected)** | `OwlReadyInconsistentOntologyError` | *(contradiction flagged)* | N/A | N/A | N/A | N/A |

---

## 2. What the Reasoner Inferred That No Source Stated

None of the source CSVs (OpenStreetMap, PBS 2023 Census, NDMA/PDMA reports, or the synthetic overlay) contain a single column asserting `CutOffArea`, `IsolatedHospital`, `PriorityCutOffArea`, `OverloadedShelter`, or `NeedsAlternativeShelter`. Every operational alert below was derived purely by logical deduction:

| Derived Knowledge (Never Stored in Raw Data) | Concrete Example in Scenario S3 | Logical Proof Chain |
|---|---|---|
| **Road Cut-Off Status (`fa:CutOffArea`)** | `res:Town/nowshera_kalan`, `res:Village/kheshgi`, `res:Village/pir_sabaq` | Every incident link is inferred `BlockedLink` (`blockedBy some FloodEvent`), and local closure axiom `hasRoadAccess only {incident_links}` proves no unblocked link exists. |
| **Chained Hospital Isolation (`fa:IsolatedHospital`)** | `res:Hospital/hosp_dhq_nowshera` | `DHQ Hospital Nowshera` is `locatedIn` `Nowshera Kalan` (real OSM fact), which was inferred `CutOffArea` → HermiT chains `Hospital and locatedIn some CutOffArea`. |
| **Priority Escalation (`fa:PriorityCutOffArea`)** | `res:Town/nowshera_kalan` (`0.834`), `res:Village/pir_sabaq` (`0.759`), `res:Village/kheshgi` (`0.742`) | Datatype facet `urgencyScore >= 0.60` infers `HighPriorityArea`, intersected with `CutOffArea`. |
| **Overloaded Shelters (`fa:OverloadedShelter`)** | `GGHS Nowshera Kalan` (`640 > 500`), `GHS Pabbi` (`470 > 350`), `GHS Pir Sabaq` (`360 > 280`) | SWRL Rule 1 compares numeric `occupancy > capacity`. |
| **Chained Evacuation Alert (`fa:NeedsAlternativeShelter`)** | `nowshera_kalan`, `kheshgi`, `pir_sabaq` | SWRL Rule 2 chains OWL-inferred `CutOffArea` + `nearestShelter` + SWRL-inferred `OverloadedShelter`. |
| **Transitive Containment (`fa:partOf`)** | All 12 villages → `Nowshera District` → `Khyber Pakhtunkhwa` | Derived via `owl:TransitiveProperty(fa:partOf)` without storing direct village→province links. |
| **Logical Contradictions (`S6`)** | `bad_shelter_hospital_s6` | HermiT proves unsatisfiability via `owl:AllDisjointClasses(Shelter, Hospital, Depot)`. |

---

## 3. GraphDB vs. Local `rdflib` Query Comparison (`src/run_queries.py`)

| Query | Kind | GraphDB (`OWL2-RL`) | Local `rdflib` (Unreasoned) | Comparison |
|---|---|---:|---:|---|
| `cq01` | SELECT | 3 | 3 | Exact match |
| `cq02` | SELECT | 3 | 3 | Exact match |
| `cq03` | SELECT | 10 | 10 | Exact match |
| `cq04` | SELECT | 8 | 4 | GraphDB OWL2-RL expands `owl:sameAs` aliases on linked areas; `rdflib` evaluates explicit triples only |
| `cq05` | SELECT | 9 | 9 | Exact match |
| `cq06` | SELECT | 5 | 2 | GraphDB evaluates `VALUES ?g` over all 5 scenario named graphs including 0-count rows; `rdflib` drops empty groups |
| `cq07` | SELECT | 6 | 6 | Exact match |
| `cq08` | SELECT | 12 | 12 | Exact match |
| `cq09` | ASK | `True` | `True` | Exact match |
| `cq09_construct` | CONSTRUCT | 228 lines | 228 lines | Exact match |
| `cq10` | SELECT | 79 | 79 | Exact match |

---

## 4. Console Proof Screenshots (`docs/screenshots/`)
- `cp8_reason_output.png` — Terminal output of `python src/reason.py`
- `cp8_queries_output.png` — Terminal output of `python src/run_queries.py`
- `cp8_pytest.png` — Terminal output of `pytest -v` (all 16 project tests passing!)
