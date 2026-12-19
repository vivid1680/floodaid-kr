# FloodAid-KR: Ontology-Driven Flood Relief Planning and Resource Allocation System

**Course:** AI311 Knowledge Representation and Problem Solving (Fall 2026)  
**Instructor:** Engr. Aneeqa Ramzan  
**University:** Ghulam Ishaq Khan Institute of Engineering Sciences and Technology (GIKI)  
**Group Members:**
- Abdul Rehman (Reg. No. 2024026)
- Haseeb Syed (Reg. No. 2024220)
- Nohail Faraz (Reg. No. 2024519)

## Overview

FloodAid-KR is an OWL/RDF knowledge graph and flood-relief decision-support system for **Nowshera District, Khyber Pakhtunkhwa, Pakistan**. It integrates real geographic, census, and historical flood event data with a flagged synthetic operational layer, publishes the graph via a GraphDB SPARQL endpoint, links entities to Wikidata, DBpedia, and GeoNames (5-star Linked Data), validates the graph with SHACL, SPARQL (including federated queries), and OWL/SWRL reasoning (Protégé + Python), and provides a Streamlit demo application on top of the graph.

## Folder Layout

```text
floodaid-kr/
├── app/                # Streamlit bonus application (GraphDB SPARQL backend)
├── data/
│   ├── raw/            # Raw downloaded sources (OSM, census, NDMA/PDMA reports)
│   ├── clean/          # Cleaned CSV tables ready for RDF conversion
│   └── synthetic/      # Seeded synthetic operational data (flagged synthetic=true)
├── docs/
│   ├── PLAYBOOK.md     # Solo build checkpoint playbook
│   ├── PROGRESS.md     # Running build log and decisions
│   ├── proposal.docx   # Approved project proposal
│   ├── evidence/       # "Not already linked data" SPARQL queries and results
│   └── screenshots/    # Screenshots for the report (Protégé, GraphDB, App)
├── ontology/           # OWL files (tbox, hand-annotated, full, inconsistent test)
├── queries/            # SPARQL competency questions (cq01.rq - cq13.rq)
├── rdf/                # Generated Turtle data, links, VoID metadata
│   └── scenarios/      # Named-graph TriG files for scenarios S1-S6
├── report/             # Markdown report sections, figures, and final DOCX exports
├── shapes/             # SHACL validation shapes
├── src/                # Python pipeline (data cleaning, conversion, linking, reasoning, queries)
├── tests/              # pytest test suite
└── requirements.txt    # Python dependencies
```

## Quick Start

```powershell
# Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest
```
