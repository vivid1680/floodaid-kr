"""Generate FloodAid-KR Conceptual Model (T-Box + A-Box example + External Links)
as both draw.io XML (.drawio) and high-resolution PNG (.png) in report/figures/.
"""
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("report/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_font(size: int, bold: bool = False):
    candidates = (
        [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/calibrib.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibri.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# Nodes: id -> (x, y, w, h, title, subtitle, fill, border, category)
# Canvas: 2200 x 1500
NODES = {
    # Core T-Box (blue)
    "ReliefTeam": (310, 150, 260, 95, "fa:ReliefTeam", "(MedicalTeam, RescueTeam)", "#EBF3FF", "#2B5B84", "tbox"),
    "Vehicle": (780, 150, 270, 95, "fa:Vehicle", "(Truck, Boat, Ambulance)", "#EBF3FF", "#2B5B84", "tbox"),
    "SupplyItem": (1260, 150, 240, 95, "fa:SupplyItem", "stockQuantity, unit", "#EBF3FF", "#2B5B84", "tbox"),
    "TransportLink": (110, 410, 280, 105, "fa:TransportLink [geo:Feature]", "(Road, Bridge) | travelTime", "#EBF3FF", "#2B5B84", "tbox"),
    "Area": (620, 395, 360, 130, "fa:Area [geo:Feature]", "(Village, Town, UnionCouncil, District)\npopulation, urgencyScore, wgs84:lat/long", "#DCEBFF", "#1D4E89", "tbox"),
    "Facility": (1220, 410, 310, 105, "fa:Facility [geo:Feature]", "(Shelter, Hospital ≡ schema:Hospital, Depot)\ncapacity, occupancy", "#EBF3FF", "#2B5B84", "tbox"),
    "FloodEvent": (45, 690, 345, 105, "fa:FloodEvent [time:TemporalEntity]", "startDate, endDate, affectedCount", "#FFF4E5", "#C06C00", "event"),
    "SeverityLevel": (545, 700, 235, 95, "fa:SeverityLevel [Enum]", "{Low, Moderate, High, Critical}", "#FFF4E5", "#C06C00", "event"),
    "VulnerableGroup": (825, 700, 235, 95, "fa:VulnerableGroup", "vulnerableCount", "#EBF3FF", "#2B5B84", "tbox"),
    "FloodObservation": (1115, 690, 365, 105, "fa:FloodObservation [sosa:Observation]", "floodLevel (depth), observedAt", "#FFF4E5", "#C06C00", "event"),
    "FloodScenario": (180, 920, 275, 90, "fa:FloodScenario", "Named Graphs: S1 - S6", "#FFF4E5", "#C06C00", "event"),
    "River": (540, 920, 235, 90, "fa:River [geo:Feature]", "Kabul, Indus, Bara", "#EBF3FF", "#2B5B84", "tbox"),
    "DataSource": (1190, 920, 275, 90, "fa:DataSource [prov:Entity]", "dct:source, isSynthetic", "#F3EEFF", "#5B3E96", "prov"),

    # Defined / Inferred Classes box (green)
    "DefinedClasses": (
        1580, 150, 560, 445,
        "Defined & Inferred Classes (Manchester OWL + SWRL)",
        "- fa:SeverityLevel  ==  {Low, Moderate, High, Critical}\n"
        "- fa:Settlement  ==  Village or Town\n"
        "- fa:ReliefFacility  ==  Shelter or Hospital or Depot\n"
        "- fa:BlockedLink  ==  TransportLink and (blockedBy some FloodEvent)\n"
        "- fa:OpenLink  ==  TransportLink and (not BlockedLink)\n"
        "- fa:CutOffArea  ==  Area and (hasRoadAccess some Link)\n"
        "                     and (hasRoadAccess only BlockedLink)\n"
        "- fa:WellConnectedArea  ==  Area and (hasRoadAccess min 2 Link)\n"
        "- fa:SingleAccessArea  ==  Area and (hasRoadAccess exactly 1 Link)\n"
        "- fa:HighPriorityArea  ==  Area and (urgencyScore some decimal[>= 0.60])\n"
        "- fa:IsolatedHospital  ==  Hospital and (locatedIn some CutOffArea)\n"
        "- fa:PriorityCutOffArea  ==  CutOffArea and HighPriorityArea\n"
        "- fa:OverloadedShelter  (SWRL: occupancy > capacity)\n"
        "- fa:NeedsAlternativeShelter  (SWRL: CutOff + Overloaded shelter)",
        "#E9F7EF", "#1E7E34", "defined"
    ),

    # Reused Vocabularies box (purple)
    "Vocabularies": (
        1580, 625, 560, 245,
        "Reused Vocabularies (Imported by IRI)",
        "- geo / wgs84: geo:Feature, wgs84:lat, wgs84:long\n"
        "- sosa / time: sosa:Observation, time:TemporalEntity\n"
        "- prov / dct: prov:Entity, dct:source, dct:license\n"
        "- skos / schema: skos:exactMatch, schema:Hospital\n"
        "- void / dcat: Dataset metadata & linksets (5-Star LOD)",
        "#F3EEFF", "#5B3E96", "vocab"
    ),

    # External Linked Datasets (teal, dotted links)
    "OSM": (80, 1130, 290, 85, "OpenStreetMap (Non-RDF)", "dct:source (OSM element IDs)", "#E8F8F5", "#117A65", "ext"),
    "DBpedia": (430, 1130, 355, 85, "DBpedia (5-Star Linked Data)", "dbr:Nowshera_District, dbr:2022_Pakistan_floods", "#E8F8F5", "#117A65", "ext"),
    "Wikidata": (845, 1130, 345, 85, "Wikidata (5-Star Linked Data)", "wd:Q1585944, wd:Q3045006, wd:Q8515", "#E8F8F5", "#117A65", "ext"),
    "GeoNames": (1250, 1130, 325, 85, "GeoNames (5-Star Linked Data)", "gn:7419052, gn:1168864, gn:1168680", "#E8F8F5", "#117A65", "ext"),
}

# Edges: (src, dst, label, style, anchor_hint)
# style: "solid" or "dashed"
EDGES = [
    ("ReliefTeam", "Vehicle", "operatesVehicle (InvFunc)", "solid", "R-L"),
    ("Vehicle", "SupplyItem", "carries", "solid", "R-L"),
    ("SupplyItem", "Facility", "storedAt (Func)", "solid", "B-T"),
    ("ReliefTeam", "Area", "assignedTo / inv: servedBy", "solid", "B-T"),
    ("TransportLink", "Area", "connects / inv: hasRoadAccess", "solid", "R-L"),
    ("Area", "Facility", "nearestShelter (Func)", "solid", "R-L-top"),
    ("Facility", "Area", "locatedIn", "solid", "L-R-bot"),
    ("TransportLink", "FloodEvent", "blockedBy", "solid", "B-T"),
    ("Area", "FloodEvent", "affectedBy", "solid", "BL-TR"),
    ("FloodEvent", "SeverityLevel", "hasSeverity (Func)", "solid", "R-L"),
    ("Area", "VulnerableGroup", "hasVulnerableGroup", "solid", "B-T"),
    ("FloodObservation", "Area", "observationOf", "solid", "TL-BR"),
    ("FloodEvent", "FloodScenario", "partOfScenario", "solid", "B-T"),
    ("FloodEvent", "River", "overflowedFrom", "solid", "BR-TL"),
    ("FloodObservation", "DataSource", "prov:wasDerivedFrom", "solid", "B-T"),
    # External links (dashed)
    ("TransportLink", "OSM", "dct:source", "dashed", "B-T-left"),
    ("FloodEvent", "DBpedia", "skos:closeMatch", "dashed", "B-T"),
    ("River", "Wikidata", "owl:sameAs", "dashed", "BR-TL"),
    ("Area", "Wikidata", "owl:sameAs", "dashed", "B-T-mid"),
    ("Area", "GeoNames", "owl:sameAs", "dashed", "BR-T"),
]


def box_anchor(node_id: str, side: str):
    x, y, w, h = NODES[node_id][:4]
    if side == "T":
        return (x + w / 2, y)
    if side == "B":
        return (x + w / 2, y + h)
    if side == "L":
        return (x, y + h / 2)
    if side == "R":
        return (x + w, y + h / 2)
    if side == "TL":
        return (x + w * 0.25, y)
    if side == "TR":
        return (x + w * 0.75, y)
    if side == "BL":
        return (x + w * 0.25, y + h)
    if side == "BR":
        return (x + w * 0.75, y + h)
    return (x + w / 2, y + h / 2)


def draw_dashed_line(draw, p1, p2, fill, width=2, dash=10, gap=7):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line(
            [(p1[0] + ux * pos, p1[1] + uy * pos), (p1[0] + ux * end, p1[1] + uy * end)],
            fill=fill,
            width=width,
        )
        pos += dash + gap


def draw_arrowhead(draw, p1, p2, fill, size=12):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    tip = p2
    left = (tip[0] - ux * size + px * size * 0.48, tip[1] - uy * size + py * size * 0.48)
    right = (tip[0] - ux * size - px * size * 0.48, tip[1] - uy * size - py * size * 0.48)
    draw.polygon([tip, left, right], fill=fill)


def render_png():
    W, H = 2200, 1520
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    f_header = get_font(34, bold=True)
    f_subhdr = get_font(20, bold=False)
    f_title = get_font(19, bold=True)
    f_body = get_font(16, bold=False)
    f_edge = get_font(15, bold=True)
    f_abox_t = get_font(18, bold=True)

    # Title banner
    draw.rectangle([0, 0, W, 105], fill="#1B365D")
    draw.text((40, 20), "FloodAid-KR Conceptual Model (T-Box, External Linked Data & A-Box Example)", fill="#FFFFFF", font=f_header)
    draw.text((40, 66), "Namespace: fa: <http://example.org/floodaid/ontology#>   |   Solid arrows: OWL Object Properties   |   Dashed arrows: External 5-Star Links / Provenance", fill="#D6E4F0", font=f_subhdr)

    # Self-loop for Area --partOf (Transitive)--> Area
    ax, ay, aw, ah = NODES["Area"][:4]
    loop_pts = [(ax + aw * 0.65, ay), (ax + aw * 0.65, ay - 42), (ax + aw * 0.90, ay - 42), (ax + aw * 0.90, ay)]
    draw.line(loop_pts, fill="#334E68", width=3)
    draw_arrowhead(draw, loop_pts[-2], loop_pts[-1], "#334E68", size=12)
    draw.rectangle([ax + aw * 0.56, ay - 70, ax + aw * 0.99, ay - 45], fill="#FFFFFF")
    draw.text((ax + aw * 0.58, ay - 68), "partOf (Transitive)", fill="#1D4E89", font=f_edge)

    # Draw edges first (behind boxes)
    for src, dst, label, style, hint in EDGES:
        color = "#117A65" if style == "dashed" else "#334E68"
        if hint == "R-L-top":
            p1 = (NODES[src][0] + NODES[src][2], NODES[src][1] + 35)
            p2 = (NODES[dst][0], NODES[dst][1] + 25)
        elif hint == "L-R-bot":
            p1 = (NODES[src][0], NODES[src][1] + 75)
            p2 = (NODES[dst][0] + NODES[dst][2], NODES[dst][1] + 95)
        elif hint == "B-T-left":
            p1 = (NODES[src][0] + 45, NODES[src][1] + NODES[src][3])
            p2 = (NODES[dst][0] + 80, NODES[dst][1])
        elif hint == "BR-TL":
            p1 = (NODES[src][0] + NODES[src][2] * 0.78, NODES[src][1] + NODES[src][3])
            p2 = (NODES[dst][0] + NODES[dst][2] * 0.18, NODES[dst][1])
        elif hint == "B-T-mid":
            p1 = (NODES[src][0] + NODES[src][2] * 0.56, NODES[src][1] + NODES[src][3])
            p2 = (NODES[dst][0] + NODES[dst][2] * 0.58, NODES[dst][1])
        elif hint == "BR-T":
            p1 = (NODES[src][0] + NODES[src][2] * 0.88, NODES[src][1] + NODES[src][3])
            p2 = (NODES[dst][0] + NODES[dst][2] * 0.52, NODES[dst][1])
        else:
            s_side, d_side = hint.split("-")
            p1 = box_anchor(src, s_side)
            p2 = box_anchor(dst, d_side)

        if style == "dashed":
            draw_dashed_line(draw, p1, p2, fill=color, width=2)
        else:
            draw.line([p1, p2], fill=color, width=3)
        draw_arrowhead(draw, p1, p2, color, size=12)

        # Label with clean white pill
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        if hint == "R-L-top":
            my -= 18
        elif hint == "L-R-bot":
            my += 16
        elif hint == "BR-TL":
            if label == "overflowedFrom":
                my = 860
                mx = 485
            else:
                my = 1072
                mx = 825
        elif hint == "B-T" and dst == "DBpedia":
            my = 1072
            mx = 540
        elif hint == "B-T-mid":
            my = 1072
            mx = 1045
        elif hint == "BR-T":
            my = 1072
            mx = 1435
        bbox = draw.textbbox((0, 0), label, font=f_edge)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rectangle([mx - tw / 2 - 5, my - th / 2 - 3, mx + tw / 2 + 5, my + th / 2 + 3], fill="#FFFFFF")
        draw.text((mx - tw / 2, my - th / 2), label, fill=color, font=f_edge)

    # Draw node boxes
    for nid, (x, y, w, h, title, sub, fill, border, cat) in NODES.items():
        draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=fill, outline=border, width=3)
        if cat in ("defined", "vocab"):
            draw.rounded_rectangle([x, y, x + w, y + 40], radius=10, fill=border, outline=border, width=1)
            draw.text((x + 14, y + 9), title, fill="#FFFFFF", font=f_title)
            draw.multiline_text((x + 14, y + 48), sub, fill="#1F2933", font=f_body, spacing=6)
        else:
            tb = draw.textbbox((0, 0), title, font=f_title)
            tw = tb[2] - tb[0]
            draw.text((x + (w - tw) / 2, y + 12), title, fill="#102A43", font=f_title)
            lines = sub.split("\n")
            cy = y + 42
            for ln in lines:
                lb = draw.textbbox((0, 0), ln, font=f_body)
                lw = lb[2] - lb[0]
                draw.text((x + (w - lw) / 2, cy), ln, fill="#334E68", font=f_body)
                cy += 24

    # A-Box Emergence Example Panel (bottom)
    draw.rounded_rectangle([90, 1265, 2130, 1480], radius=14, fill="#F8FAFC", outline="#1D4E89", width=3)
    draw.rounded_rectangle([90, 1265, 2130, 1308], radius=12, fill="#1D4E89", outline="#1D4E89", width=1)
    draw.text((110, 1275), "A-Box Emergence Example (Scenario S3 - Severe Flood): Asserted Individuals -> OWL Reasoner Inferences", fill="#FFFFFF", font=f_abox_t)

    abox_nodes = [
        (120, 1335, 375, 115, "res:Town/nowshera_kalan", "rdf:type fa:Town | partOf uc_nowshera\nfa:population 68400 | fa:urgencyScore 0.834\nfa:nearestShelter shelter_gghs_nowshera_kalan", "#DCEBFF", "#1D4E89"),
        (560, 1335, 345, 115, "res:Bridge/bridge_kalan_kheshgi", "rdf:type fa:Bridge (all 4 links blocked)\nfa:connects res:Town/nowshera_kalan\nfa:blockedBy res:FloodEvent/ev_s3_kabul", "#FFF4E5", "#C06C00"),
        (970, 1335, 375, 115, "res:Hospital/hosp_dhq_nowshera", "rdf:type fa:Hospital (schema:Hospital)\nfa:locatedIn res:Town/nowshera_kalan\ndct:source OpenStreetMap (node/4273483395)", "#EBF3FF", "#2B5B84"),
        (1420, 1335, 680, 115, "Inferred by HermiT / SWRL (Not Explicitly Asserted)", "[Inferred] bridge_kalan_kheshgi  isA  fa:BlockedLink\n[Inferred] nowshera_kalan  isA  fa:CutOffArea, fa:HighPriorityArea, fa:PriorityCutOffArea\n[Inferred] hosp_dhq_nowshera  isA  fa:IsolatedHospital | SWRL: NeedsAlternativeShelter", "#E9F7EF", "#1E7E34"),
    ]
    for bx, by, bw, bh, bt, bs, bf, bb in abox_nodes:
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10, fill=bf, outline=bb, width=2)
        draw.text((bx + 12, by + 8), bt, fill="#102A43", font=f_edge)
        draw.multiline_text((bx + 12, by + 32), bs, fill="#1F2933", font=f_body, spacing=4)

    # Arrows between A-Box boxes
    for (x1, x2) in [(495, 560), (905, 970), (1345, 1420)]:
        draw.line([(x1, 1392), (x2, 1392)], fill="#1E7E34" if x1 == 1340 else "#334E68", width=3)
        draw_arrowhead(draw, (x1, 1392), (x2, 1392), "#1E7E34" if x1 == 1340 else "#334E68", size=12)

    out_png = OUT_DIR / "conceptual_model.png"
    img.save(out_png, "PNG")
    print(f"[OK] Saved {out_png}")


def render_drawio():
    mxfile = ET.Element("mxfile", host="app.diagrams.net", version="24.7.17")
    diagram = ET.SubElement(mxfile, "diagram", id="floodaid-cm", name="FloodAid-KR Conceptual Model")
    model = ET.SubElement(diagram, "mxGraphModel", dx="1600", dy="1000", grid="1", gridSize="10", guides="1", tooltips="1", connect="1", arrows="1", fold="1", page="1", pageScale="1", pageWidth="2200", pageHeight="1520")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    id_map = {}
    cid = 2
    for nid, (x, y, w, h, title, sub, fill, border, cat) in NODES.items():
        cell_id = str(cid)
        id_map[nid] = cell_id
        cid += 1
        align = "left" if cat in ("defined", "vocab") else "center"
        val = f"<b>{title}</b><br/>{sub.replace(chr(10), '<br/>')}"
        style = f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={border};strokeWidth=2;align={align};verticalAlign=top;spacing=6;"
        cell = ET.SubElement(root, "mxCell", id=cell_id, value=val, style=style, vertex="1", parent="1")
        ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})

    for src, dst, label, style_kind, _ in EDGES:
        cell_id = str(cid)
        cid += 1
        dashed = "1" if style_kind == "dashed" else "0"
        stroke = "#117A65" if style_kind == "dashed" else "#334E68"
        style = f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;dashed={dashed};strokeColor={stroke};strokeWidth=2;endArrow=classic;"
        cell = ET.SubElement(root, "mxCell", id=cell_id, value=label, style=style, edge="1", parent="1", source=id_map[src], target=id_map[dst])
        ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})

    out_drawio = OUT_DIR / "conceptual_model.drawio"
    ET.ElementTree(mxfile).write(out_drawio, encoding="utf-8", xml_declaration=True)
    print(f"[OK] Saved {out_drawio}")


if __name__ == "__main__":
    render_png()
    render_drawio()
