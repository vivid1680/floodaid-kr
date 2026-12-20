"""CP6: 5-Star Linked Data Linker & VoID/DCAT Metadata Generator for FloodAid-KR.

1. Combines live-verified Wikidata/DBpedia/GeoNames matches from CP1 evidence
   with live Wikidata wbsearchentities + coordinate distance scoring for remaining
   Nowshera settlements.
2. Writes data/links_candidates.csv with match scores and acceptance status.
3. Emits accepted links to rdf/floodaid-links.ttl (owl:sameAs / skos:exactMatch / skos:closeMatch).
4. Emits VoID + DCAT dataset & linkset metadata to rdf/void.ttl.
"""
import json
import math
import re
from pathlib import Path
import pandas as pd
import requests
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD

FA = Namespace("http://example.org/floodaid/ontology#")
RES = Namespace("http://example.org/floodaid/resource/")
WD = Namespace("http://www.wikidata.org/entity/")
DBR = Namespace("http://dbpedia.org/resource/")
GN = Namespace("https://sws.geonames.org/")
VOID = Namespace("http://rdfs.org/ns/void#")
DCAT = Namespace("http://www.w3.org/ns/dcat#")
DCT = Namespace("http://purl.org/dc/terms/")
FOAF = Namespace("http://xmlns.com/foaf/0.1/")

EVIDENCE_DIR = Path("docs/evidence")
CLEAN_DIR = Path("data/clean")
RDF_DIR = Path("rdf")
HEADERS = {"User-Agent": "FloodAid-KR-Academic-Project/1.0 (GIKI AI311 KRR)"}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def parse_wkt_point(wkt: str) -> tuple[float, float] | None:
    m = re.match(r"Point\(([-0-9.]+)\s+([-0-9.]+)\)", wkt or "")
    if not m:
        return None
    lon, lat = float(m.group(1)), float(m.group(2))
    return lat, lon


def lookup_extra_settlements(areas_df: pd.DataFrame, already_matched: set[str]) -> list[dict]:
    """Query Wikidata wbsearchentities + P625/P131 SPARQL verification for remaining Nowshera settlements."""
    raw_hits = []
    for _, row in areas_df[areas_df["class"].isin(["Town", "Village"])].iterrows():
        if row["id"] in already_matched:
            continue
        lbl = row["label_en"]
        try:
            r = requests.get(
                "https://www.wikidata.org/w/api.php",
                params={"action": "wbsearchentities", "search": lbl, "language": "en", "format": "json", "limit": 4},
                headers=HEADERS,
                timeout=10,
            ).json()
            for hit in r.get("search", []):
                desc = (hit.get("description") or "").lower()
                if any(k in desc for k in ["pakistan", "khyber", "nowshera", "pakhtunkhwa"]):
                    is_false_type = any(bad in desc for bad in ["river", "railway station", "road", "school"])
                    raw_hits.append((row, hit, is_false_type))
                    break
        except Exception:
            pass

    # Fetch real P625 coordinates & P131 admin units for all discovered QIDs in one SPARQL query
    qids = [h["id"] for _, h, _ in raw_hits]
    wd_meta = {}
    if qids:
        vals = " ".join(f"wd:{q}" for q in qids)
        q_verify = f"""
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?item ?coord ?adminLabel WHERE {{
  VALUES ?item {{ {vals} }}
  OPTIONAL {{ ?item wdt:P625 ?coord . }}
  OPTIONAL {{ ?item wdt:P131 ?admin . ?admin rdfs:label ?adminLabel . FILTER(LANG(?adminLabel)="en") }}
}}
"""
        try:
            resp = requests.get(
                "https://query.wikidata.org/sparql",
                params={"query": q_verify, "format": "json"},
                headers={**HEADERS, "Accept": "application/sparql-results+json"},
                timeout=25,
            ).json()
            for b in resp.get("results", {}).get("bindings", []):
                qid = b["item"]["value"].split("/")[-1]
                wd_meta[qid] = {
                    "coord": parse_wkt_point(b.get("coord", {}).get("value", "")),
                    "admin": b.get("adminLabel", {}).get("value", ""),
                }
        except Exception:
            pass

    extra = []
    for row, hit, is_false_type in raw_hits:
        qid = hit["id"]
        meta = wd_meta.get(qid, {})
        dist = ""
        if meta.get("coord"):
            dist = haversine_km(float(row["lat"]), float(row["lon"]), meta["coord"][0], meta["coord"][1])
        admin_note = f" [admin: {meta['admin']}]" if meta.get("admin") else ""
        extra.append({
            "local_uri": str(RES[f"{row['class']}/{row['id']}"]),
            "local_label": row["label_en"],
            "target_dataset": "Wikidata",
            "target_uri": str(WD[qid]),
            "predicate": "owl:sameAs",
            "label_score": 1.0 if hit.get("label", "").lower() == row["label_en"].lower() else 0.85,
            "distance_km": dist,
            "notes": f"{hit.get('description', '')}{admin_note}",
            "status": "rejected" if is_false_type else "accepted",
        })
    return extra


def build_candidates_and_links():
    areas_df = pd.read_csv(CLEAN_DIR / "areas.csv")
    area_coords = {r["id"]: (float(r["lat"]), float(r["lon"])) for _, r in areas_df.iterrows()}

    # Load live-verified CP1 evidence coordinates where available
    wd_pk = json.loads((EVIDENCE_DIR / "wd_lookup_entities_pk.json").read_text(encoding="utf-8"))
    wd_coords = {}
    for b in wd_pk.get("sample_bindings", []):
        qid = b["item"]["value"].split("/")[-1]
        if "coord" in b:
            pt = parse_wkt_point(b["coord"]["value"])
            if pt:
                wd_coords[qid] = pt

    # Verified core entities from CP1 (local_uri, local_label, area_id_or_None, wd_qid, dbr_slug, gn_id, pred)
    verified_core = [
        # Local Nowshera & KP entities
        (RES["Province/khyber_pakhtunkhwa"], "Khyber Pakhtunkhwa", "khyber_pakhtunkhwa", "Q183314", "Khyber_Pakhtunkhwa", "1168873", "owl:sameAs"),
        (RES["District/nowshera"], "Nowshera District", "nowshera", "Q1585944", "Nowshera_District", "7419052", "owl:sameAs"),
        (RES["Town/nowshera_city"], "Nowshera", "nowshera_city", "Q2003745", "Nowshera,_Pakistan", "1168864", "owl:sameAs"),
        (RES["Town/pabbi"], "Pabbi", "pabbi", "Q3045006", "Pabbi", "1168680", "owl:sameAs"),
        (RES["Town/jehangira"], "Jehangira", "jehangira", "Q4159993", "Jehangira", "1176452", "owl:sameAs"),
        (RES["Town/akora_khattak"], "Akora Khattak", "akora_khattak", "Q2475251", "Akora_Khattak", "1184752", "owl:sameAs"),
        (RES["Town/risalpur"], "Risalpur", "risalpur", "Q1740709", "Risalpur", "1448637", "owl:sameAs"),
        (RES["Town/cherat"], "Cherat", "cherat", "Q3695863", "Cherat", "1181327", "owl:sameAs"),
        # Rivers
        (RES["River/kabul_river"], "Kabul River", None, "Q8515", "Kabul_River", "1138944", "owl:sameAs"),
        (RES["River/indus_river"], "Indus River", None, "Q7348", "Indus_River", "1115007", "owl:sameAs"),
        (RES["River/bara_river"], "Bara River", None, "Q4858050", "Bara_River", "1183377", "owl:sameAs"),
        # Historical Floods (exact national event links)
        (RES["FloodEvent/pakistan_floods_2022"], "2022 Pakistan Floods (Nowshera Impact)", None, "Q113288859", "2022_Pakistan_floods", None, "skos:closeMatch"),
        (RES["FloodEvent/pakistan_floods_2010"], "2010 Pakistan Floods (Nowshera Impact)", None, "Q333463", "2010_Pakistan_floods", None, "skos:closeMatch"),
        # Neighboring Districts (for CQ12 mutual-aid federated queries)
        (RES["District/peshawar"], "Peshawar District", None, "Q549467", "Peshawar_District", "1168195", "owl:sameAs"),
        (RES["District/charsadda"], "Charsadda District", None, "Q2379089", "Charsadda_District,_Pakistan", "7419051", "owl:sameAs"),
        (RES["District/mardan"], "Mardan District", None, "Q2379056", "Mardan_District", "1170875", "owl:sameAs"),
        (RES["District/swabi"], "Swabi District", None, "Q281247", "Swabi_District", "7419055", "owl:sameAs"),
        (RES["District/kohat"], "Kohat District", None, "Q1250340", "Kohat_District", "1173489", "owl:sameAs"),
        (RES["District/attock"], "Attock District", None, "Q2283119", "Attock_District", "1184248", "owl:sameAs"),
    ]

    candidates = []
    already_matched = set()
    for luri, llbl, aid, qid, dbr_slug, gn_id, pred in verified_core:
        if aid:
            already_matched.add(aid)
        dist = ""
        if aid and aid in area_coords and qid in wd_coords:
            dist = haversine_km(area_coords[aid][0], area_coords[aid][1], wd_coords[qid][0], wd_coords[qid][1])

        if qid:
            candidates.append({
                "local_uri": str(luri), "local_label": llbl, "target_dataset": "Wikidata",
                "target_uri": str(WD[qid]), "predicate": pred,
                "label_score": 1.0, "distance_km": dist, "notes": "Live-verified via Wikidata SPARQL/API",
                "status": "accepted",
            })
        if dbr_slug:
            candidates.append({
                "local_uri": str(luri), "local_label": llbl, "target_dataset": "DBpedia",
                "target_uri": str(DBR[dbr_slug]), "predicate": pred,
                "label_score": 1.0, "distance_km": dist, "notes": "Canonical enwiki/DBpedia resource",
                "status": "accepted",
            })
        if gn_id:
            candidates.append({
                "local_uri": str(luri), "local_label": llbl, "target_dataset": "GeoNames",
                "target_uri": f"https://sws.geonames.org/{gn_id}/", "predicate": pred,
                "label_score": 1.0, "distance_km": dist, "notes": "Verified via Wikidata P1566",
                "status": "accepted",
            })

    # Also query Wikidata for remaining Nowshera villages/towns
    candidates.extend(lookup_extra_settlements(areas_df, already_matched))

    cand_df = pd.DataFrame(candidates)
    cand_df.to_csv("data/links_candidates.csv", index=False, encoding="utf-8")
    print(f"[OK] data/links_candidates.csv ({len(cand_df)} candidate/accepted links)")

    # Write rdf/floodaid-links.ttl
    g = Graph()
    g.bind("fa", FA)
    g.bind("res", RES)
    g.bind("wd", WD)
    g.bind("dbr", DBR)
    g.bind("gn", GN)
    g.bind("owl", OWL)
    g.bind("skos", SKOS)
    g.bind("rdfs", RDFS)

    # Declare neighboring districts as fa:District individuals & bordering links
    neighbors = [
        ("peshawar", "Peshawar District"),
        ("charsadda", "Charsadda District"),
        ("mardan", "Mardan District"),
        ("swabi", "Swabi District"),
        ("kohat", "Kohat District"),
        ("attock", "Attock District"),
    ]
    for slug, lbl in neighbors:
        u = RES[f"District/{slug}"]
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA.District))
        g.add((u, RDFS.label, Literal(lbl, lang="en")))
        g.add((u, FA.isSynthetic, Literal(False, datatype=XSD.boolean)))
        if slug != "attock":
            g.add((u, FA.partOf, RES["Province/khyber_pakhtunkhwa"]))

    pred_map = {
        "owl:sameAs": OWL.sameAs,
        "skos:exactMatch": SKOS.exactMatch,
        "skos:closeMatch": SKOS.closeMatch,
    }
    accepted = cand_df[cand_df["status"] == "accepted"]
    for _, r in accepted.iterrows():
        s = URIRef(r["local_uri"])
        p = pred_map[r["predicate"]]
        o = URIRef(r["target_uri"])
        g.add((s, p, o))

    out_links = RDF_DIR / "floodaid-links.ttl"
    g.serialize(destination=str(out_links), format="turtle")
    print(f"[OK] {out_links} ({len(g)} triples, {len(accepted)} external links)")
    return cand_df, g


def build_void(cand_df: pd.DataFrame, links_g: Graph):
    base_triples = len(Graph().parse("rdf/floodaid-data.ttl", format="turtle"))
    tbox_triples = len(Graph().parse("ontology/floodaid-tbox.owl", format="xml"))
    link_triples = len(links_g)

    accepted = cand_df[cand_df["status"] == "accepted"]
    wd_count = int((accepted["target_dataset"] == "Wikidata").sum())
    dbp_count = int((accepted["target_dataset"] == "DBpedia").sum())
    gn_count = int((accepted["target_dataset"] == "GeoNames").sum())

    g = Graph()
    g.bind("void", VOID)
    g.bind("dcat", DCAT)
    g.bind("dct", DCT)
    g.bind("foaf", FOAF)
    g.bind("owl", OWL)
    g.bind("xsd", XSD)
    g.bind("fa", FA)

    ds = URIRef("http://example.org/floodaid/dataset/floodaid-kr")
    g.add((ds, RDF.type, VOID.Dataset))
    g.add((ds, RDF.type, DCAT.Dataset))
    g.add((ds, DCT.title, Literal("FloodAid-KR: Nowshera Flood Relief Knowledge Graph", lang="en")))
    g.add((ds, DCT.description, Literal(
        "5-star Linked Open Data knowledge graph for flood relief planning in Nowshera District, "
        "Khyber Pakhtunkhwa, Pakistan, integrating OpenStreetMap, PBS 2023 Census, NDMA/PDMA flood "
        "records, and a flagged operational scenario overlay.",
        lang="en",
    )))
    g.add((ds, DCT.creator, Literal("Abdul Rehman, Haseeb Syed, Nohail Faraz (GIKI AI311 Fall 2026)")))
    g.add((ds, DCT.license, URIRef("https://creativecommons.org/licenses/by/4.0/")))
    g.add((ds, DCT.issued, Literal("2026-12-19", datatype=XSD.date)))
    g.add((ds, VOID.sparqlEndpoint, URIRef("http://localhost:7200/repositories/floodaid")))
    g.add((ds, VOID.uriSpace, Literal("http://example.org/floodaid/resource/")))
    g.add((ds, VOID.vocabulary, URIRef("http://example.org/floodaid/ontology#")))
    g.add((ds, VOID.vocabulary, URIRef("http://www.opengis.net/ont/geosparql#")))
    g.add((ds, VOID.vocabulary, URIRef("http://www.w3.org/ns/sosa/")))
    g.add((ds, VOID.vocabulary, URIRef("http://www.w3.org/2006/time#")))
    g.add((ds, VOID.vocabulary, URIRef("http://www.w3.org/ns/prov#")))
    g.add((ds, VOID.triples, Literal(tbox_triples + base_triples + link_triples, datatype=XSD.integer)))
    g.add((ds, VOID.classes, Literal(41, datatype=XSD.integer)))
    g.add((ds, VOID.properties, Literal(30, datatype=XSD.integer)))
    g.add((ds, DCAT.keyword, Literal("flood relief", lang="en")))
    g.add((ds, DCAT.keyword, Literal("Nowshera", lang="en")))
    g.add((ds, DCAT.keyword, Literal("knowledge graph", lang="en")))

    # Linksets
    linksets = [
        ("linkset-wikidata", "Wikidata", URIRef("http://www.wikidata.org/"), wd_count),
        ("linkset-dbpedia", "DBpedia", URIRef("http://dbpedia.org/"), dbp_count),
        ("linkset-geonames", "GeoNames", URIRef("https://www.geonames.org/"), gn_count),
    ]
    for slug, name, target_ds, count in linksets:
        ls = URIRef(f"http://example.org/floodaid/dataset/{slug}")
        g.add((ls, RDF.type, VOID.Linkset))
        g.add((ls, DCT.title, Literal(f"FloodAid-KR to {name} Linkset", lang="en")))
        g.add((ls, VOID.subjectsTarget, ds))
        g.add((ls, VOID.objectsTarget, target_ds))
        g.add((ls, VOID.linkPredicate, OWL.sameAs))
        g.add((ls, VOID.triples, Literal(count, datatype=XSD.integer)))
        g.add((ds, VOID.subset, ls))

    out_void = RDF_DIR / "void.ttl"
    g.serialize(destination=str(out_void), format="turtle")
    print(f"[OK] {out_void} ({len(g)} triples; linksets: WD={wd_count}, DBP={dbp_count}, GN={gn_count})")


def main():
    cand_df, links_g = build_candidates_and_links()
    build_void(cand_df, links_g)


if __name__ == "__main__":
    main()
