"""CP10: Assemble synchronized M2, M3, and M4 submission packages for FloodAid-KR.

Clean academic print styling:
- Pure black headings and body text (#000000), crisp light-gray table headers (#E6E6E6)
- Independent per-list numbering (every numbered list restarts at 1.)
- Exact section & figure traceability across all 14 rubric criteria and 20 figures
"""
import re
import zipfile
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor

SUB_DIR = Path("submission")
SUB_DIR.mkdir(exist_ok=True)
SHOTS = Path("docs/screenshots")
FIGS = Path("report/figures")

BLACK = RGBColor(0x00, 0x00, 0x00)
DARK_GRAY = RGBColor(0x22, 0x22, 0x22)


def set_cell_shading(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def style_doc(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = BLACK

    for hname, sz in [("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11)]:
        st = doc.styles[hname]
        st.font.name = "Calibri"
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = BLACK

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
    r0.font.color.rgb = BLACK

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run("AI311 — Knowledge Representation and Problem Solving (Fall 2026)\n")
    r1.font.size = Pt(12)
    r1.font.color.rgb = DARK_GRAY

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(28)
    r2 = p2.add_run("FloodAid-KR:\nOntology-Driven Flood Relief Planning and Resource Allocation System")
    r2.bold = True
    r2.font.size = Pt(20)
    r2.font.color.rgb = BLACK

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_before = Pt(10)
    r3 = p3.add_run(f"{doc_label}\n{subtitle}")
    r3.italic = True
    r3.font.size = Pt(12.5)
    r3.font.color.rgb = DARK_GRAY

    doc.add_paragraph().paragraph_format.space_before = Pt(24)

    tbl = doc.add_table(rows=6, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    meta = [
        ("Instructor", "Engr. Aneeqa Ramzan"),
        ("Program / Semester", "BS (AI), Section A — Fall 2026"),
        ("Group Member 1", "Abdul Rehman (Reg. No. 2024026)"),
        ("Group Member 2", "Haseeb Syed (Reg. No. 2024220)"),
        ("Group Member 3", "Nohail Faraz (Reg. No. 2024519)"),
        ("GitHub Repository", "https://github.com/vivid1680/floodaid-kr"),
    ]
    for i, (k, v) in enumerate(meta):
        c0, c1 = tbl.rows[i].cells
        set_cell_shading(c0, "EAEAEA")
        rk = c0.paragraphs[0].add_run(k)
        rk.bold = True
        rk.font.color.rgb = BLACK
        rv = c1.paragraphs[0].add_run(v)
        rv.font.color.rgb = BLACK

    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p4.paragraph_format.space_before = Pt(28)
    r4 = p4.add_run("Submission Date: December 2026\nLocal SPARQL Endpoint: http://localhost:7200/repositories/floodaid")
    r4.font.size = Pt(9.5)
    r4.font.color.rgb = DARK_GRAY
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
    rc.font.color.rgb = DARK_GRAY


def _add_inline_runs(p, text: str, italic: bool = False):
    parts = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            r.bold = True
            r.italic = italic
            r.font.color.rgb = BLACK
        elif part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
            r.font.color.rgb = BLACK
        else:
            r = p.add_run(part)
            r.italic = italic
            r.font.color.rgb = BLACK


def add_markdown_body(doc: Document, md_text: str):
    """Render Markdown headings, paragraphs, bullets, per-list numbered items, code blocks, and tables."""
    lines = md_text.splitlines()
    i = 0
    in_code = False
    code_buf = []
    num_counter = 0  # Resets to 0 whenever a non-numbered line is encountered

    while i < len(lines):
        ln = lines[i]

        if ln.strip().startswith("```"):
            num_counter = 0
            if in_code:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.2)
                r = p.add_run("\n".join(code_buf))
                r.font.name = "Consolas"
                r.font.size = Pt(8.5)
                r.font.color.rgb = BLACK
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
            if not s or s == "---":
                # Keep num_counter only across blank lines if next non-empty line is also numbered?
                # Safer: reset on horizontal rules & headings, check lookahead on blank lines
                if s == "---":
                    num_counter = 0
            i += 1
            continue

        # Tables
        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|") and "---" in lines[i + 1]:
            num_counter = 0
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
                set_cell_shading(cell, "E6E6E6")
                run = cell.paragraphs[0].add_run(re.sub(r"\*\*|`", "", h))
                run.bold = True
                run.font.size = Pt(9)
                run.font.color.rgb = BLACK
            for r_idx, rvals in enumerate(rows_data):
                for j in range(min(len(headers), len(rvals))):
                    cell = tbl.rows[r_idx + 1].cells[j]
                    if r_idx % 2 == 1:
                        set_cell_shading(cell, "F7F7F7")
                    txt = re.sub(r"\*\*|`", "", rvals[j])
                    run = cell.paragraphs[0].add_run(txt)
                    run.font.size = Pt(8.8)
                    run.font.color.rgb = BLACK
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        # Headings
        if s.startswith("# "):
            num_counter = 0
            i += 1
            continue
        if s.startswith("## "):
            num_counter = 0
            doc.add_heading(s[3:].strip(), level=2)
            i += 1
            continue
        if s.startswith("### "):
            num_counter = 0
            doc.add_heading(s[4:].strip(), level=3)
            i += 1
            continue

        # Bullet list
        m_bul = re.match(r"^[-*]\s+(.*)$", s)
        if m_bul:
            # Sub-bullets under a numbered list shouldn't necessarily reset if indented,
            # but top-level bullets start a new list
            if not ln.startswith("  "):
                num_counter = 0
            p = doc.add_paragraph(style="List Bullet")
            if ln.startswith("  "):
                p.paragraph_format.left_indent = Inches(0.55)
            _add_inline_runs(p, m_bul.group(1))
            i += 1
            continue

        # Numbered list (explicit local numbering so every list starts at 1.!)
        m_num = re.match(r"^\d+\.\s+(.*)$", s)
        if m_num:
            num_counter += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.32)
            p.paragraph_format.first_line_indent = Inches(-0.22)
            p.paragraph_format.space_after = Pt(3)
            rn = p.add_run(f"{num_counter}. ")
            rn.bold = True
            rn.font.color.rgb = BLACK
            _add_inline_runs(p, m_num.group(1))
            i += 1
            continue

        # Blockquote
        if s.startswith("> "):
            num_counter = 0
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            _add_inline_runs(p, s[2:], italic=True)
            i += 1
            continue

        # Normal paragraph
        num_counter = 0
        p = doc.add_paragraph()
        _add_inline_runs(p, s)
        i += 1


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
    doc = Document()
    style_doc(doc)
    add_cover_page(doc, "OWL 2 Ontology, Converted RDF/OWL Data, Modelling Decisions & Reasoning Summary", "Milestone 3 (M3) Deliverable")
    doc.add_heading("1. Ontology Design & Modelling Decisions", level=1)
    add_markdown_body(doc, Path("report/02_ontology.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp2_class_hierarchy.png", "Figure 1: Protégé 5.6 Class Hierarchy & Manchester OWL Definitions (HermiT Active)")
    add_figure(doc, SHOTS / "cp2_ontograf.png", "Figure 2: Protégé OntoGraf Visualization of FloodAid-KR Ontology")

    doc.add_heading("2. Reasoning in Protégé & Inconsistency Validation", level=1)
    add_markdown_body(doc, Path("report/03_reasoning_protege.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp3_inferred_cutoff.png", "Figure 3: HermiT Inferred Classes & Property Assertions on Town/pabbi (21-individual Protégé test fixture)")
    add_figure(doc, SHOTS / "cp3_inconsistency_explained.png", "Figure 4: Protégé HermiT Justifications 1–3 for the 3 Deliberate Contradictions")
    add_figure(doc, SHOTS / "cp3_inconsistency_explained_2.png", "Figure 5: Fourth HermiT Justification Derived via blockedBy Range Restriction")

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

    # Rubric Traceability Table — 100% aligned with Sections 1-9 and Figures 1-20
    doc.add_heading("Rubric-to-Evidence Traceability Matrix (14 / 14 Criteria)", level=1)
    doc.add_paragraph(
        "Because this project has no live viva or presentation, every rubric criterion is directly evidenced "
        "in this report through verified screenshots (Figures 1–20), quantitative tables, SPARQL outputs, "
        "and reproducible code artifacts."
    )
    rubric_md = """
| # | AI311 Rubric Criterion | Direct Proof in This Report & Submission |
|---|---|---|
| 1 | Introduction to the Domain | Section 1 (Nowshera District, Kabul River floods, PBS 2023 Census, NDMA/PDMA 2010 & 2022) |
| 2 | Motivation and Target Application Use Case | Section 1 (74.4% real base entities vs. flagged synthetic overlay; live Wikidata/DBpedia not-linked-data evidence) |
| 3 | Conceptual Model | Section 1 & Figure 1 (`conceptual_model.png` & `.drawio`: T-Box, reused vocabularies, 5-star links, A-Box example) |
| 4 | Ontology Design as per Conceptual Model | Section 2 (41 classes, 18 object properties, 12 datatype properties, all brief rules met, `ontology/floodaid-tbox.owl`) |
| 5 | Ontology Visualization in Protégé/OntoGraf | Section 2 & Figures 2–3 (`cp2_class_hierarchy.png`, `cp2_ontograf.png`) |
| 6 | Graph Generation and Validation in Protégé | Section 3 & Figure 4 (`floodaid-handannotated.owl` 21 individuals; `floodaid-full.owl` 2,134 triples) |
| 7 | Graph Generation using Python | Section 4 (`src/convert.py`, `floodaid-data.ttl` 1,293 triples, `S1..S6.trig` 1,623 triples) |
| 8 | Graph Validation and Visualization (GraphDB & SHACL) | Section 4 (`pyshacl` S1–S5 PASS / S6 FAIL) & Section 6 (Figures 7–9 GraphDB Visual Graph) |
| 9 | Reasoning Scenarios and Validation (Protégé) | Section 3 & Figures 4–6 (HermiT inferred classes & properties; 3 deliberate contradictions yielding 4 justifications; SWRL rules authored in `floodaid-swrl-rules.owl` & verified in Section 7) |
| 10 | Reasoning in Code via Python | Section 7 & Figures 14–15 (`src/reason.py`: HermiT + SWRL + `owlrl` across S1–S6, 100% OWA==CWA agreement, 19/19 `pytest` passing) |
| 11 | Graph Published via GraphDB with SPARQL Endpoint & 5★ Links | Section 5 & Section 6, Figure 7 (`http://localhost:7200/repositories/floodaid`, 8,672 total statements, 60 verified links, `void.ttl`) |
| 12 | SPARQL Queries via GraphDB | Section 6 & Figures 10–13 (Live rendered GraphDB Workbench results for CQ1, CQ3, CQ4, CQ8 + all 14 queries verified) |
| 13 | SPARQL Queries via Code | Section 7 (`src/run_graphdb_cqs.py` & `src/run_queries.py`: 11/11 exact match GraphDB vs. `rdflib` + client-side federated joins for CQ11–CQ13) |
| 14 | Demo of End User Application with Graph BackEnd [BONUS] | Section 8 & Figures 16–20 (5-page Streamlit Knowledge-Graph Explorer on GraphDB + `docs/demo.mp4` video) |
"""
    add_markdown_body(doc, rubric_md)
    doc.add_page_break()

    # Section 1: M2 (Domain, Dataset, Not-linked evidence, CQs, Conceptual model)
    doc.add_heading("1. Domain, Dataset, Not-Already-Linked Evidence, Competency Questions & Conceptual Model", level=1)
    add_markdown_body(doc, Path("report/01_m2.md").read_text(encoding="utf-8"))
    add_figure(doc, FIGS / "conceptual_model.png", "Figure 1: FloodAid-KR Conceptual Model (T-Box, External 5-Star Linked Data & Scenario S3 A-Box Emergence Example)", width_in=6.6)
    doc.add_page_break()

    # Section 2: Ontology Design & Visualization
    doc.add_heading("2. OWL 2 Ontology Design & Visualization (Protégé)", level=1)
    add_markdown_body(doc, Path("report/02_ontology.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp2_class_hierarchy.png", "Figure 2: FloodAid-KR Class Hierarchy, Reused Vocabularies & Manchester OWL Definitions in Protégé 5.6 (HermiT Active)")
    add_figure(doc, SHOTS / "cp2_ontograf.png", "Figure 3: Protégé OntoGraf Visualization Centered on fa:Area and Connected Domain Classes")
    doc.add_page_break()

    # Section 3: Protégé Reasoning & Inconsistency Testing
    doc.add_heading("3. Reasoning Scenarios, SWRL & Consistency Testing in Protégé", level=1)
    add_markdown_body(doc, Path("report/03_reasoning_protege.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp3_inferred_cutoff.png", "Figure 4: HermiT Inferred Classes ('Priority Cut-Off Area', 'Single-Access Area') and Properties (inverse 'has road access', transitive 'part of') on Town/pabbi in the 21-Individual Protégé Fixture")
    add_figure(doc, SHOTS / "cp3_inconsistency_explained.png", "Figure 5: Protégé HermiT Justifications 1–3 Explaining the 3 Deliberate Contradictions (Functional capacity, Disjoint Shelter+Hospital, Complement OpenLink+blockedBy)")
    add_figure(doc, SHOTS / "cp3_inconsistency_explained_2.png", "Figure 6: Fourth HermiT Justification Derived via blockedBy Range Restriction")
    doc.add_page_break()

    # Section 4: Data Cleaning, RDF Conversion & SHACL Validation
    doc.add_heading("4. Data Collection, RDF Conversion Pipeline & SHACL Validation", level=1)
    add_markdown_body(doc, Path("data/README.md").read_text(encoding="utf-8"))
    add_markdown_body(doc, Path("report/04_conversion.md").read_text(encoding="utf-8"))
    doc.add_page_break()

    # Section 5: 5-Star Linking & VoID/DCAT
    doc.add_heading("5. 5-Star Linked Data Interlinking & VoID/DCAT Metadata", level=1)
    add_markdown_body(doc, Path("report/05_linking.md").read_text(encoding="utf-8"))

    # Section 6: GraphDB Publishing, Visualization & SPARQL
    doc.add_heading("6. GraphDB Publishing, Visual Graph & SPARQL Validation (CQ1–CQ13)", level=1)
    add_markdown_body(doc, Path("report/06_sparql.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp7_repo_overview.png", "Figure 7: GraphDB Workbench Repository Overview — 'floodaid' (OWL2-RL, 8,672 Total Statements: 3,615 Explicit + 5,057 Inferred)")
    add_figure(doc, SHOTS / "cp7_visual_cutoff.png", "Figure 8: GraphDB Visual Graph — Cut-Off Area 'Nowshera Kalan', Connected Blocked Links & DHQ Hospital Nowshera")
    add_figure(doc, SHOTS / "cp7_visual_sameas.png", "Figure 9: GraphDB Visual Graph — 'Pabbi' Linked via owl:sameAs to Wikidata (Q3045006), DBpedia & GeoNames (1168680)")
    add_figure(doc, SHOTS / "cp7_cq01.png", "Figure 10: Live SPARQL Execution of CQ01 in GraphDB Workbench Returning All 3 Cut-Off Areas in Scenario S3 (126,300 Residents)")
    add_figure(doc, SHOTS / "cp7_cq03.png", "Figure 11: Live SPARQL Execution of CQ03 in GraphDB Workbench Returning the Top-10 Urgency-Ranked Areas in Scenario S3")
    add_figure(doc, SHOTS / "cp7_cq04.png", "Figure 12: Live SPARQL Execution of CQ04 in GraphDB Workbench Returning 4 Deduplicated Alert Rows (1 IsolatedHospital + 3 OverloadedShelters)")
    add_figure(doc, SHOTS / "cp7_cq08.png", "Figure 13: Live SPARQL Execution of CQ08 in GraphDB Workbench Resolving All 12 Villages via Transitive fa:partOf+")
    doc.add_page_break()

    # Section 7: Reasoning & SPARQL in Python
    doc.add_heading("7. Automated Reasoning & Dual-Engine SPARQL Execution in Python", level=1)
    add_markdown_body(doc, Path("report/07_python.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp8_reason_output.png", "Figure 14: Live Python Console Output of src/reason.py (HermiT + SWRL + OWA==CWA Verification Across Scenarios S1–S6)")
    add_figure(doc, SHOTS / "cp8_pytest.png", "Figure 15: Live Python Console Output of pytest -v Confirming All 19 Automated Tests Pass")
    doc.add_page_break()

    # Section 8: Bonus Streamlit Application
    doc.add_heading("8. Bonus End-User Application: Knowledge-Graph & Reasoning Explorer", level=1)
    add_markdown_body(doc, Path("report/08_app.md").read_text(encoding="utf-8"))
    add_figure(doc, SHOTS / "cp9_map.png", "Figure 16: Streamlit App Page 1 — Interactive Nowshera Scenario S3 Map (Urgency-Colored Cut-Off Areas, Blocked Bridges & Facilities)")
    add_figure(doc, SHOTS / "cp9_priority.png", "Figure 17: Streamlit App Page 2 — HermiT + SWRL Reasoning Alerts & Top-10 Priority Explanations (CQ3)")
    add_figure(doc, SHOTS / "cp9_route.png", "Figure 18: Streamlit App Page 3 — Open-Road Route Planner (A* over Non-Blocked Links from GraphDB)")
    add_figure(doc, SHOTS / "cp9_allocation.png", "Figure 19: Streamlit App Page 4 — Live Parameterized Depot & Vehicle Matcher (CQ5) & Unserved Vulnerable Areas (CQ7)")
    add_figure(doc, SHOTS / "cp9_linked.png", "Figure 20: Streamlit App Page 5 — 5-Star Linked Data Explorer (CQ11–CQ13 Client-Side Federated Results)")
    doc.add_page_break()

    # Section 9: Critical Reflection, Limitations, Work Division & References
    doc.add_heading("9. Critical Reflection, Limitations, Future Work & References", level=1)
    reflection_md = """
## 9.1 What 5-Star Linked Data & Reasoning Made Possible
- **Zero-Schema-Change Enrichment:** Linking 60 local URIs to Wikidata, DBpedia, and GeoNames unlocked neighbouring mutual-aid district populations and coordinates (`CQ12`), cross-source census validation (`CQ11`), and historical 2010/2022 flood abstracts (`CQ13`) without duplicating external encyclopedic tables locally.
- **Deductive Operational Alerts:** Without storing any hardcoded alert columns in our CSVs, OWL 2 DL reasoning (HermiT) and SWRL rules automatically deduced `CutOffArea`, chained `IsolatedHospital` (`DHQ Hospital Nowshera`), `PriorityCutOffArea`, `OverloadedShelter`, and `NeedsAlternativeShelter`, while catching all 3 deliberate contradictions in `floodaid-inconsistent-test.owl` (producing 4 minimal justifications) and Scenario `S6`.
- **Open-World vs. Closed-World Lessons:** Building `CutOffArea` (`hasRoadAccess only BlockedLink`) demonstrated OWL 2's Open-World Assumption firsthand: universal restrictions require local closure axioms (`hasRoadAccess only {incident_links}`) and `owl:AllDifferent` to fire under HermiT, whereas SPARQL `FILTER NOT EXISTS` evaluates the identical condition under Closed-World semantics—and our Python suite proved 100% agreement across all valid scenarios (`S1`–`S5`).
- **Real-World Semantic Web Engineering:** We encountered and solved four concrete Semantic Web challenges: (1) GraphDB `OWL2-RL` `owl:sameAs` materialization duplicating entity rows unless filtered to local URI namespaces (fixed across CQ1–CQ8, achieving 11/11 exact parity with `rdflib`), (2) isolating disconnected `S6` validation-test nodes (`population = -500`) from cross-scenario aggregations (`CQ6`), (3) HermiT rejecting SWRL built-in atoms (`swrlb:greaterThan`), handled cleanly by separating built-in SWRL rules into `floodaid-swrl-rules.owl` and verifying both SWRL rules in Python (`src/reason.py`), and (4) Wikidata's custom `User-Agent` policy blocking GraphDB's default JVM client, solved via compliant client-side federated joins in Python while preserving standard `SERVICE` query text in `queries/cq11.rq`–`cq13.rq`.

## 9.2 Limitations & Future Work (Addressing Proposal Review)
- **Synthetic Operational Overlay:** Exactly **74.4% of base entities (99 of 133)** come directly from real non-RDF sources (OpenStreetMap Nominatim, PBS 2023 Census, NDMA/PDMA reports), while dynamic scenario variables (flood depths, road blockages, shelter occupancies, depot stocks) remain a seeded synthetic overlay explicitly tagged `fa:isSynthetic true`. Integrating live telemetry (PMD river gauges, PDMA situation feeds) is left for future work.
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
    try:
        doc.save(str(out))
    except PermissionError:
        out = SUB_DIR / "KRR-Fall2026-Project-FloodAid-KR-Final-Report-Fixed.docx"
        doc.save(str(out))
        print(f"[WARN] Original DOCX is open in Word; saved updated copy to {out}")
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
