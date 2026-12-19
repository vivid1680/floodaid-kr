"""CP10: Assemble synchronized M2, M3, and M4 submission packages for FloodAid-KR.

Outputs in submission/:
1. KRR-Fall2026-Project-FloodAid-KR-M2.docx
2. KRR-Fall2026-Project-FloodAid-KR-M3.zip (ontologies, RDF, shapes, M3 summary docx)
3. KRR-Fall2026-Project-FloodAid-KR-Final-Report.docx (complete hard/soft copy report with all figures)
4. KRR-Fall2026-Project-FloodAid-KR-M4-Artifacts.zip (full reproducible codebase, data, RDF, queries, app, demo.mp4)
"""
import re
import zipfile
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

SUB_DIR = Path("submission")
SUB_DIR.mkdir(exist_ok=True)
SHOTS = Path("docs/screenshots")
FIGS = Path("report/figures")


def set_cell_shading(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def style_doc(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x1F, 0x29, 0x33)
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)


def add_cover_page(doc: Document, subtitle: str, doc_label: str):
    p0 = doc.add_paragraph()
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(36)
    r0 = p0.add_run("GHULAM ISHAQ KHAN INSTITUTE OF ENGINEERING SCIENCES AND TECHNOLOGY\n")
    r0.bold = True
    r0.font.size = Pt(13)
    r0.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run("AI311 — Knowledge Representation and Problem Solving (Fall 2026)\n")
    r1.font.size = Pt(12)
    r1.font.color.rgb = RGBColor(0x33, 0x4E, 0x68)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(28)
    r2 = p2.add_run("FloodAid-KR:\nOntology-Driven Flood Relief Planning and Resource Allocation System")
    r2.bold = True
    r2.font.size = Pt(20)
    r2.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_before = Pt(10)
    r3 = p3.add_run(f"{doc_label}\n{subtitle}")
    r3.italic = True
    r3.font.size = Pt(13)
    r3.font.color.rgb = RGBColor(0x1D, 0x4E, 0x89)

    doc.add_paragraph().paragraph_format.space_before = Pt(24)

    tbl = doc.add_table(rows=5, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    meta = [
        ("Instructor", "Engr. Aneeqa Ramzan"),
        ("Program / Semester", "BS (AI), Section A — Fall 2026"),
        ("Group Member 1", "Abdul Rehman (Reg. No. 2024026)"),
        ("Group Member 2", "Haseeb Syed (Reg. No. 2024220)"),
        ("Group Member 3", "Nohail Faraz (Reg. No. 2024519)"),
    ]
    for i, (k, v) in enumerate(meta):
        c0, c1 = tbl.rows[i].cells
        set_cell_shading(c0, "EBF3FF")
        c0.paragraphs[0].add_run(k).bold = True
        c1.paragraphs[0].add_run(v)

    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p4.paragraph_format.space_before = Pt(28)
    p4.add_run("Submission Date: December 2026\nProject Repository: floodaid-kr | SPARQL Endpoint: http://localhost:7200/repositories/floodaid").font.size = Pt(9.5)
    doc.add_page_break()


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 6.3):
    if not img_path.exists():
        p = doc.add_paragraph()
        p.add_run(f"[Figure missing: {img_path}]").italic = True
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(img_path), width=Inches(width_in))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    rc = cap.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(9.5)
    rc.font.color.rgb = RGBColor(0x48, 0x65, 0x81)


def add_markdown_body(doc: Document, md_text: str):
    """Render clean Markdown headings, paragraphs, bullets, code blocks, and tables into python-docx."""
    lines = md_text.splitlines()
    i = 0
    in_code = False
    code_buf = []

    while i < len(lines):
        ln = lines[i]

        # Code fences
        if ln.strip().startswith("```"):
            if in_code:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.2)
                r = p.add_run("\n".join(code_buf))
                r.font.name = "Consolas"
                r.font.size = Pt(8.5)
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(ln)
            i += 1
            continue

        s = ln.strip()
        if not s or s == "---" or s.startswith("!["):
            i += 1
            continue

        # Tables
        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|") and "---" in lines[i + 1]:
            headers = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            rows_data = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows_data.append(row_cells)
                i += 1
            tbl = doc.add_table(rows=1 + len(rows_data), cols=len(headers))
            tbl.style = "Table Grid"
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            for j, h in enumerate(headers):
                cell = tbl.rows[0].cells[j]
                set_cell_shading(cell, "1B365D")
                run = cell.paragraphs[0].add_run(re.sub(r"\*\*|`", "", h))
                run.bold = True
                run.font.size = Pt(9)
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            for r_idx, rvals in enumerate(rows_data):
                for j in range(min(len(headers), len(rvals))):
                    cell = tbl.rows[r_idx + 1].cells[j]
                    if r_idx % 2 == 1:
                        set_cell_shading(cell, "F8FAFC")
                    txt = re.sub(r"\*\*|`", "", rvals[j])
                    run = cell.paragraphs[0].add_run(txt)
                    run.font.size = Pt(8.8)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        # Headings
        if s.startswith("# "):
            # Skip top-level file H1 when already inserting a section heading
            i += 1
            continue
        if s.startswith("## "):
            doc.add_heading(s[3:].strip(), level=2)
            i += 1
            continue
        if s.startswith("### "):
            doc.add_heading(s[4:].strip(), level=3)
            i += 1
            continue

        # Bullet or numbered list
        m_bul = re.match(r"^[-*]\s+(.*)$", s)
        m_num = re.match(r"^\d+\.\s+(.*)$", s)
        if m_bul or m_num:
            txt = (m_bul or m_num).group(1)
            p = doc.add_paragraph(style="List Bullet" if m_bul else "List Number")
            _add_inline_runs(p, txt)
            i += 1
            continue

        # Blockquote
        if s.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            _add_inline_runs(p, s[2:], italic=True)
            i += 1
            continue

        # Normal paragraph
        p = doc.add_paragraph()
        _add_inline_runs(p, s)
        i += 1


def _add_inline_runs(p, text: str, italic: bool = False):
    parts = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            r.bold = True
            r.italic = italic
        elif part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
        else:
            r = p.add_run(part)
            r.italic = italic


def build_m2_docx() -> Path:
    doc = Document()
    style_doc(doc)
    add_cover_page(doc, "Competency Questions, Conceptual Model, Dataset & Linking Plan", "Milestone 2 (M2) Deliverable")
    m2_md = Path("report/01_m2.md").read_text(encoding="utf-8")
    add_markdown_body(doc, m2_md)
    doc.add_heading("Conceptual Model Diagram (High-Resolution)", level=2)
    add_figure(doc, FIGS / "conceptual_model.png", "Figure 1: FloodAid-KR Conceptual Model (T-Box, Reused Vocabularies, External 5-Star Links & A-Box Emergence Example)", width_in=6.6)
    out = SUB_DIR / "KRR-Fall2026-Project-FloodAid-KR-M2.docx"
    doc.save(str(out))
    print(f"[OK] {out}")
    return out


def build_m3_zip() -> Path:
    # First build M3 modeling decisions & reasoning summary DOCX
    doc = Document()
    style_doc(doc)
    add_cover_page(doc, "OWL 2 Ontology, Converted RDF/OWL Data, Modelling Decisions & Reasoning Summary", "Milestone 3 (M3) Deliverable")
    doc.add_heading("1. Ontology Design & Modelling Decisions", level=1)
    add_markdown_body(doc, Path("report/02_ontology.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp2_class_hierarchy.png", "Figure 1: Protégé 5.6 Class Hierarchy & Manchester OWL Definitions (HermiT Active)")
    add_figure(doc, SHOTS / "cp2_ontograf.png", "Figure 2: Protégé OntoGraf Visualization of FloodAid-KR Ontology")

    doc.add_heading("2. Reasoning in Protégé & Inconsistency Validation", level=1)
    add_markdown_body(doc, Path("report/03_reasoning_protege.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp3_inferred_cutoff.png", "Figure 3: HermiT Inferred Classes & Property Assertions on Town/pabbi in Protégé 5.6")
    add_figure(doc, SHOTS / "cp3_inconsistency_explained.png", "Figure 4: Protégé HermiT Justifications Explaining All 3 Deliberate Contradictions")

    doc.add_heading("3. RDF Conversion & SHACL Validation Summary", level=1)
    add_markdown_body(doc, Path("report/04_conversion.md").read_text(encoding="utf-8"))

    m3_doc = SUB_DIR / "M3_Modeling_Decisions_and_Reasoning_Summary.docx"
    doc.save(str(m3_doc))

    m3_zip = SUB_DIR / "KRR-Fall2026-Project-FloodAid-KR-M3.zip"
    include_files = [
        m3_doc,
        Path("ontology/floodaid-tbox.owl"),
        Path("ontology/floodaid-handannotated.owl"),
        Path("ontology/floodaid-swrl-rules.owl"),
        Path("ontology/floodaid-inconsistent-test.owl"),
        Path("ontology/floodaid-full.owl"),
        Path("ontology/catalog-v001.xml"),
        Path("rdf/floodaid-data.ttl"),
        Path("rdf/floodaid-links.ttl"),
        Path("rdf/void.ttl"),
        Path("shapes/floodaid-shapes.ttl"),
        *[Path(f"rdf/scenarios/S{i}.trig") for i in range(1, 7)],
    ]
    with zipfile.ZipFile(m3_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for fp in include_files:
            if fp.exists():
                arc = fp.name if fp.parent == SUB_DIR else str(fp)
                zf.write(fp, arcname=arc)
    print(f"[OK] {m3_zip} ({len(include_files)} files)")
    return m3_zip


def build_final_report_docx() -> Path:
    doc = Document()
    style_doc(doc)
    add_cover_page(doc, "Complete Final Project Report (All 14 Rubric Criteria Documented with Visual & Quantitative Proof)", "Milestone 4 (M4) — Final Project Report")

    # Rubric Traceability Table (critical since there is no viva!)
    doc.add_heading("Rubric-to-Evidence Traceability Matrix (14 / 14 Criteria)", level=1)
    doc.add_paragraph(
        "Because this project has no live viva or presentation, every rubric criterion is directly evidenced "
        "in this report through screenshots, quantitative tables, SPARQL outputs, and reproducible code artifacts."
    )
    rubric_md = """
| # | AI311 Rubric Criterion | Direct Proof in This Report & Submission |
|---|---|---|
| 1 | Introduction to the Domain | Section 1 (Nowshera District, Kabul River floods, PBS 2023 Census, NDMA/PDMA 2010 & 2022) |
| 2 | Motivation and Target Application Use Case | Section 1 & Section 2 (Real vs. minimal synthetic breakdown; live Wikidata/DBpedia not-linked-data evidence) |
| 3 | Conceptual Model | Section 3 & Figure 1 (`conceptual_model.png` & `.drawio`: T-Box, reused vocabularies, 5-star links, A-Box example) |
| 4 | Ontology Design as per Conceptual Model | Section 4 (41 classes, 18 obj props, 12 data props, all brief rules met, `ontology/floodaid-tbox.owl`) |
| 5 | Ontology Visualization in Protégé/OntoGraf | Section 4 & Figures 2–3 (`cp2_class_hierarchy.png`, `cp2_ontograf.png`) |
| 6 | Graph Generation and Validation in Protégé | Section 5 & Figure 4 (`floodaid-handannotated.owl` 21 individuals, `floodaid-full.owl` 2,134 triples) |
| 7 | Graph Generation using Python | Section 6 (`src/convert.py`, `floodaid-data.ttl` 1,293 triples, `S1..S6.trig` 1,623 triples) |
| 8 | Graph Validation and Visualization (GraphDB & SHACL) | Section 6 & Section 8 (`pyshacl` S1–S5 PASS / S6 FAIL; Figures 7–9 GraphDB Visual Graph) |
| 9 | Reasoning Scenarios and Validation (Protégé) | Section 5 & Figures 4–6 (`pabbi` inferred `PriorityCutOffArea`, `SingleAccessArea`, transitive `partOf`, 4 inconsistency justifications, SWRL rules) |
| 10 | Reasoning in Code via Python | Section 9 (`src/reason.py`: HermiT + SWRL + `owlrl` across S1–S6, 100% OWA==CWA agreement, `19/19 pytest` passing) |
| 11 | Graph Published via GraphDB with SPARQL Endpoint & 5★ Links | Section 7 & Section 8 (`http://localhost:7200/repositories/floodaid`, 8,672 total statements, 60 verified links, `void.ttl`, Figure 7) |
| 12 | SPARQL Queries via GraphDB | Section 8 & Figure 10 (All 14 queries `cq01`–`cq13` + `cq09_construct` verified live) |
| 13 | SPARQL Queries via Code | Section 9 (`src/run_graphdb_cqs.py` & `src/run_queries.py`: GraphDB vs. local `rdflib` comparison + live federated joins) |
| 14 | Demo of End User Application with Graph BackEnd [BONUS] | Section 10 & Figures 11–15 (5-page Streamlit Knowledge-Graph Explorer on GraphDB + `docs/demo.mp4` video) |
"""
    add_markdown_body(doc, rubric_md)
    doc.add_page_break()

    # Section 1-3: M2 (Domain, Dataset, Not-linked evidence, CQs, Conceptual model)
    doc.add_heading("1. Domain, Dataset, Not-Already-Linked Evidence & Competency Questions", level=1)
    add_markdown_body(doc, Path("report/01_m2.md").read_text(encoding="utf-8"))
    add_figure(doc, FIGS / "conceptual_model.png", "Figure 1: FloodAid-KR Conceptual Model (T-Box, External Linked Data & A-Box Emergence Example)", width_in=6.6)
    doc.add_page_break()

    # Section 4: Ontology Design & Visualization
    doc.add_heading("2. OWL 2 Ontology Design & Visualization (Protégé)", level=1)
    add_markdown_body(doc, Path("report/02_ontology.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp2_class_hierarchy.png", "Figure 2: FloodAid-KR Class Hierarchy, Reused Vocabularies & Manchester OWL Definitions in Protégé 5.6 (HermiT Active)")
    add_figure(doc, SHOTS / "cp2_ontograf.png", "Figure 3: Protégé OntoGraf Visualization Centered on fa:Area and Connected Domain Classes")
    doc.add_page_break()

    # Section 5: Protégé Reasoning & Inconsistency Testing
    doc.add_heading("3. Reasoning Scenarios, SWRL & Consistency Testing in Protégé", level=1)
    add_markdown_body(doc, Path("report/03_reasoning_protege.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp3_inferred_cutoff.png", "Figure 4: HermiT Inferred Classes ('Priority Cut-Off Area', 'Single-Access Area') and Properties (inverse 'has road access', transitive 'part of') on Town/pabbi")
    add_figure(doc, SHOTS / "cp3_inconsistency_explained.png", "Figure 5: Protégé HermiT Justifications for All 3 Deliberate Contradictions (Functional capacity, Disjoint Shelter+Hospital, Complement OpenLink+blockedBy)")
    add_figure(doc, SHOTS / "cp3_inconsistency_explained_2.png", "Figure 6: Fourth HermiT Justification Derived via blockedBy Range Restriction")
    doc.add_page_break()

    # Section 6: Data Cleaning, RDF Conversion & SHACL Validation
    doc.add_heading("4. Data Collection, RDF Conversion Pipeline & SHACL Validation", level=1)
    add_markdown_body(doc, Path("data/README.md").read_text(encoding="utf-8"))
    add_markdown_body(doc, Path("report/04_conversion.md").read_text(encoding="utf-8"))
    doc.add_page_break()

    # Section 7: 5-Star Linking & VoID/DCAT
    doc.add_heading("5. 5-Star Linked Data Interlinking & VoID/DCAT Metadata", level=1)
    add_markdown_body(doc, Path("report/05_linking.md").read_text(encoding="utf-8"))

    # Section 8: GraphDB Publishing, Visualization & SPARQL
    doc.add_heading("6. GraphDB Publishing, Visual Graph & SPARQL Validation (CQ1–CQ13)", level=1)
    add_markdown_body(doc, Path("report/06_sparql.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp7_repo_overview.png", "Figure 7: GraphDB Workbench Repository Overview — 'floodaid' (OWL2-RL, 8,672 Total Statements: 3,615 Explicit + 5,057 Inferred)")
    add_figure(doc, SHOTS / "cp7_visual_cutoff.png", "Figure 8: GraphDB Visual Graph — Cut-Off Area 'Nowshera Kalan', Connected Blocked Links & DHQ Hospital Nowshera")
    add_figure(doc, SHOTS / "cp7_visual_sameas.png", "Figure 9: GraphDB Visual Graph — 'Pabbi' Linked via owl:sameAs to Wikidata (Q3045006), DBpedia & GeoNames (1168680)")
    add_figure(doc, SHOTS / "cp7_cq01.png", "Figure 10: Live SPARQL Execution of CQ01 in GraphDB Workbench Returning the 3 Cut-Off Areas in Scenario S3")
    doc.add_page_break()

    # Section 9: Reasoning & SPARQL in Python
    doc.add_heading("7. Automated Reasoning & Dual-Engine SPARQL Execution in Python", level=1)
    add_markdown_body(doc, Path("report/07_python.md").read_text(encoding="utf-8"))
    doc.add_page_break()

    # Section 10: Bonus Streamlit Application
    doc.add_heading("8. Bonus End-User Application: Knowledge-Graph & Reasoning Explorer", level=1)
    add_markdown_body(doc, Path("report/08_app.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp9_map.png", "Figure 11: Streamlit App Page 1 — Interactive Nowshera Scenario S3 Map (Urgency-Colored Cut-Off Areas, Blocked Bridges & Facilities)")
    add_figure(doc, SHOTS / "cp9_priority.png", "Figure 12: Streamlit App Page 2 — HermiT + SWRL Reasoning Alerts & Top-10 Priority Explanations (CQ3)")
    add_figure(doc, SHOTS / "cp9_route.png", "Figure 13: Streamlit App Page 3 — Open-Road Route Planner (A* over Non-Blocked Links from GraphDB)")
    add_figure(doc, SHOTS / "cp9_allocation.png", "Figure 14: Streamlit App Page 4 — Live Parameterized Depot & Vehicle Matcher (CQ5) & Unserved Vulnerable Areas (CQ7)")
    add_figure(doc, SHOTS / "cp9_linked.png", "Figure 15: Streamlit App Page 5 — 5-Star Linked Data & Federated Wikidata/DBpedia Explorer (CQ11–CQ13)")
    doc.add_page_break()

    # Section 11: Critical Reflection, Limitations, Work Division & References
    doc.add_heading("9. Critical Reflection, Limitations, Future Work & References", level=1)
    reflection_md = """
## 9.1 What 5-Star Linked Data & Reasoning Made Possible
- **Zero-Schema-Change Enrichment:** Linking 60 local URIs to Wikidata, DBpedia, and GeoNames immediately unlocked neighbouring mutual-aid district populations and coordinates (`CQ12`), cross-source census validation (`CQ11`), and historical 2010/2022 flood abstracts (`CQ13`) without duplicating external encyclopedic tables locally.
- **Deductive Operational Alerts:** Without writing a single hardcoded alert column in our CSVs, OWL 2 DL reasoning (HermiT) and SWRL rules automatically deduced `CutOffArea`, chained `IsolatedHospital` (`DHQ Hospital Nowshera`), `PriorityCutOffArea`, `OverloadedShelter`, and `NeedsAlternativeShelter`, while catching all deliberate logical contradictions in Scenario `S6` and `floodaid-inconsistent-test.owl`.
- **Open-World vs. Closed-World Lessons:** Building `CutOffArea` (`hasRoadAccess only BlockedLink`) demonstrated OWL 2's Open-World Assumption firsthand: universal restrictions require local closure axioms (`hasRoadAccess only {incident_links}`) and `owl:AllDifferent` to fire under HermiT, whereas SPARQL `FILTER NOT EXISTS` evaluates the identical condition under Closed-World semantics—and our Python suite proved 100% agreement across all valid scenarios (`S1`–`S5`).
- **Real-World Semantic Web Engineering:** We encountered and documented three genuine Semantic Web engineering realities: (1) GraphDB `OWL2-RL` `owl:sameAs` materialization doubling entity rows unless filtered to local URI namespaces, (2) HermiT rejecting SWRL built-in atoms (`swrlb:greaterThan`), solved cleanly by separating built-in SWRL rules into `floodaid-swrl-rules.owl` for SWRLTab/Drools + Python, and (3) public endpoint policies (Wikidata `User-Agent` and DBpedia `405` on RDF4J `POST`), solved via compliant Python federated joins with cached fallbacks.

## 9.2 Limitations & Future Work (Addressing Proposal Review)
- **Synthetic Operational Overlay:** While 74.4% of base entities (99 of 133: settlements, corridors, hospitals, shelters, depots, rivers, and 2010/2022 flood records) come directly from real non-RDF sources (OpenStreetMap, PBS 2023 Census, NDMA/PDMA reports), dynamic scenario variables (flood depths, road blockages, shelter occupancies, and depot stocks) remain a seeded synthetic overlay explicitly tagged `fa:isSynthetic true`. Integrating live telemetry (PMD river gauges, PDMA situation feeds) is left for future work.
- **Intentionally Deferred Algorithmic Add-Ons:** Following the proposal review (*"A*/CSP/Bayesian add-ons risk pulling focus from the KR core"*), the Bayesian risk network, OR-Tools CP-SAT optimizer, and A*/Dijkstra/BFS benchmarking were intentionally deferred to future work so that all effort remained focused on the OWL 2 ontology, reasoning, SHACL validation, 5-star linking, and SPARQL endpoints.

## 9.3 Group Work Division (As Planned in Proposal)

| Member | Reg. No. | Primary Responsibility |
|---|---|---|
| Abdul Rehman | 2024026 | Ontology in Protégé, hand-annotated individuals, reasoning (Protégé and Python), SWRL, consistency tests, explanations |
| Haseeb Syed | 2024220 | Data cleaning, Python RDF conversion, 5-star linking, GraphDB publishing, SHACL validation, route planning |
| Nohail Faraz | 2024519 | Competency questions and SPARQL (GraphDB, code, federated), Streamlit application, evaluation & final assembly |

## 9.4 References
1. W3C Recommendations: OWL 2 Web Ontology Language, RDF 1.1, SPARQL 1.1 (including Federated Query), SHACL, SOSA/SSN, OWL-Time, PROV-O, DCAT, GeoSPARQL, SKOS, and VoID.
2. Horrocks, I. et al., *SWRL: A Semantic Web Rule Language Combining OWL and RuleML*, W3C Member Submission, 2004.
3. Noy, N. and McGuinness, D., *Ontology Development 101*, Stanford University, 2001; Protégé Pizza Ontology Tutorial.
4. Berners-Lee, T., *Linked Data — Design Issues (5-Star Open Data Scheme)*, W3C, 2006.
5. USAID Pakistan Floods Fact Sheet #8 (30 September 2022); NDMA & PDMA KP Flood Reports (2010, 2022); Pakistan Bureau of Statistics (PBS) 2023 Digital Census; OpenStreetMap Contributors (ODbL 1.0); Wikidata; DBpedia; GeoNames.
6. Protégé 5.6, Ontotext GraphDB, RDFLib, Owlready2, owlrl, pySHACL, NetworkX, Folium, and Streamlit documentation.
"""
    add_markdown_body(doc, reflection_md)

    out = SUB_DIR / "KRR-Fall2026-Project-FloodAid-KR-Final-Report.docx"
    doc.save(str(out))
    print(f"[OK] {out}")
    return out


def build_m4_artifacts_zip() -> Path:
    m4_zip = SUB_DIR / "KRR-Fall2026-Project-FloodAid-KR-M4-Artifacts.zip"
    include_dirs = ["app", "data", "docs", "ontology", "queries", "rdf", "report", "results", "shapes", "src", "tests"]
    include_root = ["README.md", "requirements.txt", "pytest.ini"]
    skip_parts = {"__pycache__", ".pytest_cache", ".venv"}

    count = 0
    with zipfile.ZipFile(m4_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in include_root:
            p = Path(fn)
            if p.exists():
                zf.write(p, arcname=fn)
                count += 1
        for d in include_dirs:
            dp = Path(d)
            if not dp.exists():
                continue
            for p in dp.rglob("*"):
                if p.is_file() and not any(sp in p.parts for sp in skip_parts):
                    zf.write(p, arcname=str(p))
                    count += 1
    print(f"[OK] {m4_zip} ({count} files packaged)")
    return m4_zip


def main():
    build_m2_docx()
    build_m3_zip()
    build_final_report_docx()
    build_m4_artifacts_zip()


if __name__ == "__main__":
    main()
