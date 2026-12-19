# FloodAid-KR: Running Progress Log

**Project:** Ontology-Driven Flood Relief Planning and Resource Allocation System (AI311 KRR, Fall 2026)  
**Group Members:** Abdul Rehman (2024026), Haseeb Syed (2024220), Nohail Faraz (2024519)  
**Team Number:** None assigned (`FloodAid-KR` used in submission filenames)  
**Submission Mode:** No viva / live presentation; M2, M3, and M4 share the same deadline; hard copies required for Proposal and Final Report + soft copies on MS Teams.

---

## Checkpoint Status — ALL COMPLETE (CP0–CP10)

| CP | Name | Status | Notes |
|---|---|---|---|
| CP0 | Setup | **Done** | Python 3.13.14 `.venv`, Java 17, Protégé 5.6.5, and GraphDB (licensed) all installed; HermiT verified |
| CP1 | M2 content (CQs, model, dataset, link targets) | **Done** | Live Wikidata/DBpedia evidence saved (`docs/evidence/`); 19 external link targets verified; `conceptual_model.png` & `.drawio` rendered; `report/01_m2.md` written |
| CP2 | T-Box ontology (`floodaid-tbox.owl`) | **Done** | 41 classes, 18 obj props, 12 data props (569 triples); verified consistent with HermiT + `owlrl`; Protégé hierarchy & OntoGraf screenshots saved |
| CP3 | Hand individuals & Protégé reasoning | **Done** | `floodaid-handannotated.owl` (21 individuals + closure axioms + DL-safe SWRL), `floodaid-swrl-rules.owl` (`swrlb:greaterThan`), `floodaid-inconsistent-test.owl` (3 violations), `catalog-v001.xml`; HermiT tests passing; Protégé inferred & explanation screenshots saved |
| CP4 | Data collection & cleaning | **Done** | 99 real Nowshera entities (74.4% of base graph) from OSM Nominatim + PBS 2023 Census + NDMA/PDMA in `data/clean/*.csv`, plus minimal flagged synthetic overlay (`seed=42`) in `data/synthetic/*.csv`; `tests/test_data.py` (4/4 passing); `data/README.md` written |
| CP5 | RDF conversion & SHACL validation | **Done** | `src/convert.py` → `rdf/floodaid-data.ttl` (1,293 triples), `S1..S6.trig` (1,623 triples), `ontology/floodaid-full.owl` (2,134 triples); `shapes/floodaid-shapes.ttl` & `src/validate.py` (`pyshacl`: S1–S5 PASS, S6 FAIL); `report/04_conversion.md` written |
| CP6 | Linking (Wikidata, DBpedia, GeoNames) & VoID | **Done** | `src/link.py` → 60 verified 5-star links (24 Wikidata, 19 DBpedia, 17 GeoNames; 2 false positives rejected) in `rdf/floodaid-links.ttl`, VoID/DCAT metadata in `rdf/void.ttl`; `tests/test_linking.py` passing; `report/05_linking.md` written |
| CP7 | GraphDB publish & SPARQL (CQ1–CQ13) | **Done** | `floodaid` repo loaded in GraphDB (`OWL2-RL`, 8,672 total statements: 3,615 explicit + 5,057 inferred); all 14 queries (`cq01`–`cq13` + `cq09_construct`) verified live; 4 GraphDB Workbench screenshots saved |
| CP8 | Python reasoning & SPARQL in code | **Done** | `src/reason.py` (HermiT + SWRL + `owlrl`, 100% OWA==CWA match on S1–S5, S6 inconsistent), `src/run_queries.py` (GraphDB vs `rdflib`), `tests/test_reasoning_and_queries.py` (4/4 passing), `report/07_python.md` written |
| CP9 | Streamlit app (bonus) | **Done** | `app/app.py` (5-page Knowledge-Graph & Reasoning Explorer backed by GraphDB SPARQL), all 5 app screenshots + `docs/demo.mp4` video captured, `docs/demo_script.md` & `report/08_app.md` written |
| CP10 | Final report, M2/M3 docs & submission packages | **Done** | Synchronized M2 `.docx`, M3 `.zip`, Final Report `.docx` (15 embedded figures + 14/14 rubric traceability table), and M4 `.zip` (154 files) built in `submission/`; 19/19 pytest passing |

---

## Final Submission Checklist (Ready for MS Teams + Hard Copy)

- [x] **M2:** `submission/KRR-Fall2026-Project-FloodAid-KR-M2.docx`
- [x] **M3:** `submission/KRR-Fall2026-Project-FloodAid-KR-M3.zip` (and standalone `submission/M3_Modeling_Decisions_and_Reasoning_Summary.docx`)
- [x] **M4 Final Report (Print Hard Copy + Upload Soft Copy):** `submission/KRR-Fall2026-Project-FloodAid-KR-Final-Report.docx`
- [x] **M4 Complete Artifacts & Demo Video:** `submission/KRR-Fall2026-Project-FloodAid-KR-M4-Artifacts.zip` (includes `docs/demo.mp4`)
- [x] **Proposal (Print Hard Copy):** `docs/proposal.docx`
- [x] **All 14/14 Rubric Criteria Verified** & **19/19 `pytest` Tests Passing**
