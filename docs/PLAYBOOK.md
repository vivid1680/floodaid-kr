# FloodAid-KR: Solo Build Playbook

Project folder: `C:\Users\nohai\.gemini\antigravity\scratch\floodaid-kr` (open it as your workspace)
Proposal copy: `docs\proposal.docx`

## How to use this playbook

- Do the checkpoints **in order**. Each one has a goal, the files it produces, a **Done when** test, and a **copy-paste prompt**.
- Paste one prompt per step. A new conversation is fine, because every prompt begins with "read `docs/PROGRESS.md`".
- 🧑 marks things **you** do yourself (GUI tools, screenshots, submitting). Save screenshots to `docs/screenshots/` using the given name. The report needs them.
- Don't start the next checkpoint until the current **Done when** is ticked.

> [!IMPORTANT]
> **Ground rules (confirmed 13 Dec 2026)**
> - **Team of 3 on paper, one builder.** Abdul Rehman, Haseeb Syed and Nohail Faraz stay on the cover page, and the proposal's work-division table stays in the report as written. Nohail does all the actual building. Each prompt below is written for one person.
> - **No viva or live presentation.** The examiner sees only what you submit, so every rubric row needs proof *inside the report*: a screenshot, a query with its result, or console output. The bonus app is shown through screenshots plus a short recorded video uploaded with M4. There are no slides and no rehearsal.
> - **M2, M3 and M4 are all due on the same date.** Nothing has to be handed in early. Build straight through, then produce the three documents at the end (CP10). Write them so they agree with each other: M2 = design, M3 = ontology + RDF + modelling decisions + reasoning, M4 = everything.
> - Still required: **hard copies** of the proposal and the final report, plus **soft copies on Teams**.

> [!IMPORTANT]
> **Reduced scope & Proposal Review Adjustments (8.5/10 review, 19 Dec 2026).**
> 1. **KR Core first:** Required rubric items, OWL/SWRL reasoning, SHACL, 5★ linking, and SPARQL (including federated) are the centerpiece. **Dropped:** Bayesian network, OR-Tools CP-SAT, and A*/Dijkstra/BFS benchmarking (explicitly removed per proposal feedback to keep focus on KR; listed as future work).
> 2. **Minimal synthetic data:** Maximize real non-RDF data (OSM settlements, roads, bridges, hospitals, schools/shelters, Rescue 1122/govt buildings + PBS 2023 Census + NDMA/PDMA 2022/2010 reports). Keep synthetic data strictly to per-scenario flood depths/road blockages, shelter occupancy, and depot stock quantities—calibrated to real 2022 totals and flagged `fa:isSynthetic true`.
> 3. **Concrete "not already linked data" evidence:** Live Wikidata/DBpedia SPARQL queries and LOD/LOV/HDX/Kaggle/LinkedGeoData checks saved in `docs/evidence/` in CP1.
> 4. **Bonus Streamlit app (CP9):** Framed as a *Knowledge-Graph & Reasoning Explorer* driven by GraphDB SPARQL + OWL/SWRL inferences, with lightweight SPARQL-driven open-path routing and depot/vehicle matching.

## Overview

```mermaid
flowchart LR
    C0[CP0 Setup] --> C1[CP1 M2 content]
    C1 --> C2[CP2 T-Box ontology]
    C2 --> C3[CP3 Hand individuals and Protege reasoning]
    C2 --> C4[CP4 Data collection]
    C4 --> C5[CP5 RDF conversion and SHACL]
    C3 --> C5
    C5 --> C6[CP6 Linking]
    C6 --> C7[CP7 GraphDB and SPARQL]
    C7 --> C8[CP8 Python reasoning and queries]
    C8 --> C9[CP9 Streamlit app - bonus]
    C9 --> C10[CP10 Report and submission]
```

| CP | Name | Rubric rows | Effort |
|---|---|---|---|
| 0 | Setup | – | 0.5 day |
| 1 | M2 content (CQs, model, dataset) | 1, 2, 3 | 1 day |
| 2 | T-Box ontology | 4 | 1 day |
| 3 | Hand individuals and Protégé reasoning | 5, 6, 9 | 1 day |
| 4 | Data collection and cleaning | – | 1 day |
| 5 | RDF conversion and SHACL | 7 | 1 day |
| 6 | Linking to Wikidata/DBpedia/GeoNames | 11 | 0.5 day |
| 7 | GraphDB publish and SPARQL | 8, 11, 12 | 1 day |
| 8 | Python reasoning and SPARQL in code | 10, 13 | 1 day |
| 9 | Streamlit app (bonus) | 14 | 1 day |
| 10 | Report, M2/M3 docs, final check | all | 1.5 days |

Total ≈ 10.5 working days. If you're short on time, shrink CP9 first.

---

## CP0: Setup

🧑 **You do:**
1. Install **Python 3.11+** (tick "Add to PATH").
2. Install **Protégé 5.6** (protege.stanford.edu). HermiT is included. Add **Pellet** and **SWRLTab** through *File → Check for plugins*.
3. Install **GraphDB Free** (graphdb.ontotext.com) and start it. It runs at http://localhost:7200.
4. Install **Java 17+** if Protégé or owlready2 asks for it.
5. Open `floodaid-kr` as the active workspace.

**Prompt:**
```
CP0. Project: FloodAid-KR (AI311 KRR semester project). Proposal is in docs/proposal.docx.
Set up the Python project in this folder: create a venv, a requirements.txt (rdflib, owlready2,
owlrl, pyshacl, pandas, SPARQLWrapper, networkx, streamlit, folium, streamlit-folium, pyvis,
pytest, requests, openpyxl), install it, and verify that owlready2 can run HermiT (Java check).
Create docs/PROGRESS.md as a running log (what is done, decisions, next step) and a README.md
with the folder layout. Report anything I need to install manually.
```
**Done when:** ☐ `pip install` succeeds ☐ HermiT runs from Python ☐ Protégé and GraphDB both open ☐ `PROGRESS.md` exists

---

## CP1: M2 content (domain, CQs, conceptual model, dataset, link targets)

**Prompt:**
```
CP1. Read docs/PROGRESS.md and docs/proposal.docx.
Produce the M2 content as report/01_m2.md:
1) Domain description and motivation (short, Nowshera floods, use case).
2) Dataset description table: each source, format, fields used, licence, real vs synthetic.
3) "Not already linked data" evidence plan + run the actual checks you can (Wikidata/DBpedia
   SPARQL queries for Nowshera roads/shelters, LinkedGeoData note) and save the queries and
   results to docs/evidence/. Argue that the integrated graph is new.
4) Final competency questions CQ1-CQ13 (refine wording so each is answerable by SPARQL,
   reasoner or code; mark which).
5) Conceptual model diagram (T-Box + small A-Box example + reused vocabularies + external
   link targets drawn with dotted edges) as a draw.io/diagrams.net file AND a PNG export,
   saved in report/figures/.
6) External link targets with concrete Wikidata QIDs / DBpedia URIs (look them up).
Update PROGRESS.md.
```
🧑 **You do:** open the diagram, check that it reads clearly, and adjust the layout if needed.
**Done when:** ☐ `01_m2.md` contains all 6 parts ☐ diagram PNG exists ☐ real QIDs filled in ☐ evidence screenshots/queries saved
(Not submitted yet. The M2 document is built from this in CP10, after the ontology is final, so the two match.)

---

## CP2: T-Box ontology (no individuals)

**Prompt:**
```
CP2. Read docs/PROGRESS.md, report/01_m2.md and section 6 of the proposal.
Build ontology/floodaid-tbox.owl (RDF/XML so Protégé opens it cleanly), namespace
http://example.org/floodaid/ontology#, with:
- >=20 classes (target the proposal's 41), sibling disjointness, rdfs:label/comment on all.
- Defined classes: SeverityLevel (enumeration), Settlement & ReliefFacility (union),
  BlockedLink (intersection), OpenLink (complement), CutOffArea (universal "only"),
  WellConnectedArea / SingleAccessArea (cardinality), HighPriorityArea (datatype facet),
  IsolatedHospital, PriorityCutOffArea.
- >=7 object properties incl. functional (nearestShelter, storedAt, hasSeverity), inverse
  functional (operatesVehicle), transitive partOf, inverses, >=3 with domain/range.
- >=7 datatype properties with ranges.
- Reused vocabularies (geo/wgs84, sosa, time, prov, dct, skos, schema) imported by IRI only.
Then check consistency with HermiT via owlready2, and write report/02_ontology.md with a
checklist table "brief rule -> class/property that satisfies it" plus modelling decisions
(incl. open-world issue for OpenLink/CutOffArea and per-scenario reasoning).
Update PROGRESS.md.
```
🧑 **You do:** open the file in Protégé, run **Reasoner → HermiT → Start**, and take screenshots: `cp2_class_hierarchy.png`, `cp2_object_props.png`, `cp2_data_props.png`, `cp2_defined_class_cutoff.png`, `cp2_ontograf.png`. In WebVOWL (upload the file) take `cp2_webvowl.png`.
**Done when:** ☐ consistent in Protégé ☐ every rule in the checklist is ticked ☐ screenshots saved

---

## CP3: Hand-annotated individuals and reasoning in Protégé

**Prompt:**
```
CP3. Read docs/PROGRESS.md and ontology/floodaid-tbox.owl.
Create ontology/floodaid-handannotated.owl importing the T-Box, with >=12 hand-picked
individuals (e.g. Pabbi, Jehangira, 2 villages, 3 roads, 1 bridge, a shelter, a hospital,
a depot, a truck, a team, a flood event) designed so that the reasoner must infer:
BlockedLink, OpenLink (via explicit assertion), CutOffArea (with closure axioms),
SingleAccessArea, HighPriorityArea, IsolatedHospital, partOf chain, inverse hasRoadAccess.
Also make ontology/floodaid-inconsistent-test.owl (Shelter+Hospital, two capacities, etc.).
Write report/03_reasoning_protege.md: for each scenario -> asserted facts, expected
inference, and the Protégé steps to see it. Add SWRL rules (OverloadedShelter,
NeedsAlternativeShelter) to the hand-annotated file. Update PROGRESS.md.
```
🧑 **You do:** in Protégé, run HermiT, open each individual and take a screenshot of its yellow *inferred* types: `cp3_inferred_cutoff.png`, `cp3_inferred_blocked.png`, `cp3_inferred_isolatedhospital.png`, `cp3_partof_chain.png`. Open the inconsistent file and use **Explain** for `cp3_inconsistency_explained.png`. Run SWRL in SWRLTab for `cp3_swrl.png`. Run Pellet once and compare the results.
**Done when:** ☐ every expected inference appears ☐ inconsistency is detected and explained ☐ screenshots saved

---

## CP4: Data collection and cleaning

🧑 **You may need to do:** download any files that are blocked for me (for example, census PDFs from pbs.gov.pk) and drop them into `data/raw/`.

**Prompt:**
```
CP4. Read docs/PROGRESS.md.
Collect and clean the data for Nowshera district into data/clean/*.csv:
- OSM (Overpass API): settlements, major roads, bridges, hospitals, schools/candidate
  shelters with coordinates and OSM ids. Keep scope ~25-30 zones and 60-90 links.
  Build road links between zones (zone-to-zone edges with length and travel time).
- Census 2023 populations per tehsil/union council (from data/raw if I provided files,
  otherwise best available source; record the source).
- 2010 and 2022 flood event facts from NDMA/PDMA reports (dates, affected figures).
- Synthetic layer in data/synthetic/ (depots, vehicles, teams, stock, shelter capacity/
  occupancy, scenarios S1-S6 with flood levels and blocked links), generated by a seeded
  script src/make_synthetic.py, every row flagged synthetic=true.
Write data/README.md (source, licence, date, cleaning steps per file). Ask me for network
permission if needed. Update PROGRESS.md.
```
**Done when:** ☐ the clean CSVs load without errors ☐ every zone has a population ☐ the road graph is connected in S1 ☐ the synthetic rows are flagged

---

## CP5: RDF conversion and SHACL validation

**Prompt:**
```
CP5. Read docs/PROGRESS.md, data/README.md and the ontology.
Write src/convert.py (pandas + rdflib) that maps data/clean + data/synthetic to RDF using
the URI scheme .../resource/<Class>/<slug>, language-tagged labels, dct:source per entity,
wgs84 lat/long. Output rdf/floodaid-data.ttl (base facts) and rdf/scenarios/S1..S6.trig
(one named graph each). Also build ontology/floodaid-full.owl (T-Box + all individuals).
Test on a 5-row slice first. Write shapes/floodaid-shapes.ttl (population >=0, capacity
functional, every link connects 2 areas, etc.) and src/validate.py using pyshacl; S6 must
fail on purpose. Add pytest tests. Write report/04_conversion.md with mapping table
(CSV column -> property) and triple counts. Update PROGRESS.md.
```
🧑 **You do:** open `floodaid-full.owl` in Protégé (it may be slow, so try a sample if needed) and take `cp5_full_individuals.png`.
**Done when:** ☐ the script runs from scratch ☐ SHACL passes for S1–S5 and fails for S6 ☐ the tests pass

---

## CP6: Linking (5★)

**Prompt:**
```
CP6. Read docs/PROGRESS.md.
Write src/link.py that matches our districts, towns, rivers, hospitals and flood events to
Wikidata (SPARQL), DBpedia and GeoNames by label + coordinate distance, writes candidates
to data/links_candidates.csv with a score, and after I approve, writes rdf/floodaid-links.ttl
(owl:sameAs for exact entities, skos:closeMatch otherwise). Also write rdf/void.ttl with
VoID/DCAT metadata (triple counts, linksets, licence). Add a link-count table to
report/05_linking.md. Ask for network permission if needed. Update PROGRESS.md.
```
🧑 **You do:** check the candidate CSV and mark which matches to accept.
**Done when:** ☐ at least 15 checked links ☐ `void.ttl` exists ☐ link table is in the report

---

## CP7: Publish in GraphDB and run the SPARQL queries

**Prompt:**
```
CP7. Read docs/PROGRESS.md.
1) Write queries/cq01.rq ... cq13.rq answering each competency question (cq11-13 use
   SERVICE <https://query.wikidata.org/sparql> / DBpedia). Include ASK, CONSTRUCT,
   aggregation and property-path examples. Comment each query.
2) Write step-by-step instructions in docs/graphdb_steps.md for me: create repository
   "floodaid" (ruleset OWL2-RL), import tbox, data, scenarios (named graphs), links, void;
   enable federation; where to find the endpoint URL; how to make Visual Graph views.
3) Write report/06_sparql.md with each CQ, its query, and a placeholder for the result
   screenshot. Update PROGRESS.md.
```
🧑 **You do:** follow `graphdb_steps.md`. Run every CQ in the Workbench and screenshot each one (`cp7_cq01.png` … `cp7_cq13.png`). Also take `cp7_repo_overview.png`, `cp7_endpoint.png`, and 2–3 Visual Graph shots (`cp7_visual_cutoff.png`, `cp7_visual_sameas.png`).
**Done when:** ☐ the repository is loaded ☐ all 13 CQs return sensible results ☐ federated queries work (or cached results are documented) ☐ screenshots saved

---

## CP8: Reasoning and SPARQL in Python

**Prompt:**
```
CP8. Read docs/PROGRESS.md.
1) src/reason.py: per scenario, load T-Box + base + that scenario into owlready2, run
   HermiT (Pellet with SWRL if available), list inferred class memberships; owlrl fallback;
   compare with SPARQL NOT EXISTS closed-world results; save outputs to results/.
2) src/urgency.py: compute urgencyScore (0.3P+0.3F+0.2V+0.2C), write back as triples.
3) src/run_queries.py: run all queries/*.rq against GraphDB endpoint (SPARQLWrapper) and
   against the local rdflib graph; save CSVs to results/ and compare.
4) pytest tests with hand-checked expected answers for S1 and S3.
5) report/07_python.md describing reasoning results and the "what the reasoner inferred
   that no source stated" table. Update PROGRESS.md.
```
🧑 **You do:** run the scripts once yourself and take `cp8_reason_output.png`, `cp8_queries_output.png`, `cp8_pytest.png`.
**Done when:** ☐ the Python inferences match Protégé ☐ every query runs from code ☐ the tests pass

---

## CP9: Streamlit app (bonus)

**Prompt:**
```
CP9. Read docs/PROGRESS.md.
Build app/app.py (Streamlit) using GraphDB as backend via SPARQL only:
pages: (1) scenario map (folium) coloured by urgency, cut-off areas highlighted;
(2) priority list with "why" (the facts behind the score); (3) route planner with A*
on the open road graph (networkx) from a depot to an area; (4) simple greedy allocation
of vehicles/teams to top-priority areas with constraints (capacity, fuel range, stock);
(5) linked-data page running the federated Wikidata/DBpedia queries (with cache fallback).
There is no viva, so write docs/demo_script.md as a 3-minute narration for a screen recording,
and write report/08_app.md (architecture, which SPARQL query powers each page, screenshots).
Update PROGRESS.md.
```
🧑 **You do:** run `streamlit run app/app.py` (outside the sandbox) and take a screenshot of each page: `cp9_map.png`, `cp9_priority.png`, `cp9_route.png`, `cp9_allocation.png`, `cp9_linked.png`. Record a 3-minute screen video (`docs/demo.mp4`). This video takes the place of the live demo.
**Done when:** ☐ all 5 pages work with GraphDB running ☐ screenshots saved ☐ video recorded

---

## CP10: Report, M2/M3 documents and final check

**Prompt:**
```
CP10. Read docs/PROGRESS.md and all report/*.md files.
1) Assemble the final report as report/KRR-Fall2026-Project-<TeamNo>-Final.docx following
   the outline: Intro, Motivation, Dataset+evidence, CQs, Conceptual model, Ontology design
   (rule checklist), Ontology visualisation, Graph generation (Protégé + Python), Validation
   & visualisation (GraphDB, SHACL), Reasoning (Protégé + Python), Publishing & linking,
   SPARQL (GraphDB + code), Bonus app, Reflection, Limitations & future work, References,
   Appendices. Insert screenshots from docs/screenshots.
2) Produce the separate M2 doc (KRR-Fall2026-Project-<TeamNo>.docx) and an M3 zip
   (ontology files, RDF files, modelling decisions, reasoning summary).
3) Produce the final submission zip (code, data, ontology, rdf, shapes, queries, app,
   README with run instructions).
4) Check everything against the rubric (14 rows) and the brief's ontology rules; list gaps.
   There is no viva, so every rubric row must point to a figure/table/listing in the report.
5) Make sure M2, M3 and M4 agree (same class names, CQ numbering, file names), because all
   three are submitted on the same date.
```
🧑 **You do:** fill in the team number, read the report through once, print the hard copies (proposal and final report), and upload M2, M3 and M4 plus the demo video to Teams. Aim to finish **at least one day before** the shared deadline, because late submissions are not accepted.
**Done when:** ☐ no rubric gaps ☐ hard copies printed ☐ all three uploads and the video done

---

## Screenshot checklist (for the report)

| Checkpoint | Screenshots |
|---|---|
| CP2 | class hierarchy, object props, data props, CutOffArea definition, OntoGraf, WebVOWL |
| CP3 | inferred CutOff / Blocked / IsolatedHospital, partOf chain, inconsistency explanation, SWRL |
| CP5 | full individuals in Protégé |
| CP7 | repository, endpoint, CQ1–CQ13 results, Visual Graph ×2–3 |
| CP8 | reasoning output, query output, pytest |
| CP9 | 5 app pages |
