"""CP5: Convert data/clean/*.csv and data/synthetic/*.csv into RDF/OWL:
- rdf/floodaid-data.ttl          (base facts: real geography, census, facilities, fleet, supplies)
- rdf/scenarios/S1.trig..S6.trig (named graphs per flood scenario)
- ontology/floodaid-full.owl     (T-Box + base individuals + S3 scenario facts, RDF/XML)

Supports --slice N to test a small slice first (per AI311 project brief tip).
"""
import argparse
import math
from pathlib import Path
import pandas as pd
from rdflib import Dataset, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, XSD

FA = Namespace("http://example.org/floodaid/ontology#")
RES = Namespace("http://example.org/floodaid/resource/")
GRAPH_NS = Namespace("http://example.org/floodaid/graph/scenario/")
WGS84 = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
DCT = Namespace("http://purl.org/dc/terms/")
PROV = Namespace("http://www.w3.org/ns/prov#")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")

CLEAN_DIR = Path("data/clean")
SYN_DIR = Path("data/synthetic")
RDF_DIR = Path("rdf")
SCEN_DIR = RDF_DIR / "scenarios"
TBOX_PATH = Path("ontology/floodaid-tbox.owl")

LICENCE_OSM = URIRef("https://opendatacommons.org/licenses/odbl/1-0/")
LICENCE_CCBY = URIRef("https://creativecommons.org/licenses/by/4.0/")


def bind_prefixes(g: Graph):
    g.bind("fa", FA)
    g.bind("res", RES)
    g.bind("wgs84", WGS84)
    g.bind("dct", DCT)
    g.bind("prov", PROV)
    g.bind("geo", GEO)
    g.bind("owl", OWL)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def build_base_graph(slice_n: int | None = None) -> tuple[Graph, dict[str, URIRef], dict[str, URIRef]]:
    g = Graph()
    bind_prefixes(g)

    areas_df = pd.read_csv(CLEAN_DIR / "areas.csv")
    links_df = pd.read_csv(CLEAN_DIR / "transport_links.csv")
    facs_df = pd.read_csv(CLEAN_DIR / "facilities.csv")
    rivers_df = pd.read_csv(CLEAN_DIR / "rivers.csv")
    floods_df = pd.read_csv(CLEAN_DIR / "historical_floods.csv")

    vehicles_df = pd.read_csv(SYN_DIR / "vehicles.csv")
    teams_df = pd.read_csv(SYN_DIR / "teams.csv")
    supplies_df = pd.read_csv(SYN_DIR / "supplies.csv")
    shelter_status_df = pd.read_csv(SYN_DIR / "shelter_status.csv")
    vuln_df = pd.read_csv(SYN_DIR / "vulnerable_groups.csv")

    if slice_n is not None:
        # Keep admin parents + first slice_n settlements so links/refs stay valid
        admin = areas_df[~areas_df["class"].isin(["Town", "Village"])]
        settle = areas_df[areas_df["class"].isin(["Town", "Village"])].head(slice_n)
        areas_df = pd.concat([admin, settle], ignore_index=True)
        valid_areas = set(areas_df["id"])
        links_df = links_df[links_df["area_a"].isin(valid_areas) & links_df["area_b"].isin(valid_areas)]
        facs_df = facs_df[facs_df["located_in"].isin(valid_areas)]
        vuln_df = vuln_df[vuln_df["area_id"].isin(valid_areas)]

    area_uri: dict[str, URIRef] = {}
    link_uri: dict[str, URIRef] = {}
    fac_uri: dict[str, URIRef] = {}
    river_uri: dict[str, URIRef] = {}
    veh_uri: dict[str, URIRef] = {}

    # 1. Areas (Province, District, UnionCouncil, Town, Village)
    for _, r in areas_df.iterrows():
        u = RES[f"{r['class']}/{r['id']}"]
        area_uri[r["id"]] = u
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA[r["class"]]))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        if pd.notna(r["label_ur"]) and str(r["label_ur"]).strip():
            g.add((u, RDFS.label, Literal(str(r["label_ur"]), lang="ur")))
        g.add((u, FA.population, Literal(int(r["population"]), datatype=XSD.integer)))
        g.add((u, WGS84.lat, Literal(f"{float(r['lat']):.6f}", datatype=XSD.decimal)))
        g.add((u, WGS84.long, Literal(f"{float(r['lon']):.6f}", datatype=XSD.decimal)))
        g.add((u, DCT.source, Literal(f"{r['source']} ({r['osm_ref']})")))
        g.add((u, DCT.license, LICENCE_OSM))
        g.add((u, FA.isSynthetic, Literal(False, datatype=XSD.boolean)))

    for _, r in areas_df.iterrows():
        if pd.notna(r["part_of"]) and str(r["part_of"]).strip() in area_uri:
            g.add((area_uri[r["id"]], FA.partOf, area_uri[str(r["part_of"]).strip()]))

    # 2. Transport Links (Roads & Bridges)
    for _, r in links_df.iterrows():
        u = RES[f"{r['class']}/{r['id']}"]
        link_uri[r["id"]] = u
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA[r["class"]]))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        g.add((u, FA.connects, area_uri[r["area_a"]]))
        g.add((u, FA.connects, area_uri[r["area_b"]]))
        g.add((u, FA.lengthKm, Literal(f"{float(r['length_km']):.2f}", datatype=XSD.decimal)))
        g.add((u, FA.travelTime, Literal(f"{float(r['travel_time_min']):.1f}", datatype=XSD.decimal)))
        g.add((u, DCT.source, Literal(f"{r['source']} ({r['corridor']})")))
        g.add((u, DCT.license, LICENCE_OSM))
        g.add((u, FA.isSynthetic, Literal(False, datatype=XSD.boolean)))

    # 3. Facilities (Hospitals, Shelters, Depots)
    cap_map = dict(zip(shelter_status_df["shelter_id"], shelter_status_df["capacity"]))
    shelters_coords = []
    for _, r in facs_df.iterrows():
        u = RES[f"{r['class']}/{r['id']}"]
        fac_uri[r["id"]] = u
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA[r["class"]]))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        g.add((u, FA.locatedIn, area_uri[r["located_in"]]))
        g.add((u, WGS84.lat, Literal(f"{float(r['lat']):.6f}", datatype=XSD.decimal)))
        g.add((u, WGS84.long, Literal(f"{float(r['lon']):.6f}", datatype=XSD.decimal)))
        g.add((u, DCT.source, Literal(f"{r['source']} ({r['osm_ref']})")))
        g.add((u, DCT.license, LICENCE_OSM))
        g.add((u, FA.isSynthetic, Literal(False, datatype=XSD.boolean)))
        if r["class"] == "Shelter" and r["id"] in cap_map:
            g.add((u, FA.capacity, Literal(int(cap_map[r["id"]]), datatype=XSD.integer)))
            shelters_coords.append((u, float(r["lat"]), float(r["lon"])))

    # Assign nearestShelter (functional) for every settlement
    if shelters_coords:
        for _, r in areas_df[areas_df["class"].isin(["Town", "Village"])].iterrows():
            best_s = min(
                shelters_coords,
                key=lambda s: haversine_km(float(r["lat"]), float(r["lon"]), s[1], s[2]),
            )[0]
            g.add((area_uri[r["id"]], FA.nearestShelter, best_s))

    # 4. Rivers
    for _, r in rivers_df.iterrows():
        u = RES[f"River/{r['id']}"]
        river_uri[r["id"]] = u
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA.River))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        g.add((u, RDFS.label, Literal(str(r["label_ur"]), lang="ur")))
        g.add((u, DCT.source, Literal(str(r["source"]))))
        g.add((u, FA.isSynthetic, Literal(False, datatype=XSD.boolean)))

    # 5. Real Historical Flood Events (2010 & 2022)
    for _, r in floods_df.iterrows():
        u = RES[f"FloodEvent/{r['id']}"]
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA.FloodEvent))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        g.add((u, FA.hasSeverity, FA[str(r["severity"])]))
        g.add((u, FA.overflowedFrom, river_uri[r["river_id"]]))
        g.add((u, DCT.source, Literal(str(r["source"]))))
        g.add((u, FA.isSynthetic, Literal(False, datatype=XSD.boolean)))

    # 6. Synthetic Operational Overlay (flagged fa:isSynthetic true)
    for _, r in vehicles_df.iterrows():
        if r["based_at"] not in fac_uri:
            continue
        u = RES[f"{r['class']}/{r['id']}"]
        veh_uri[r["id"]] = u
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA[r["class"]]))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        g.add((u, FA.basedAt, fac_uri[r["based_at"]]))
        g.add((u, FA.capacity, Literal(int(r["capacity"]), datatype=XSD.integer)))
        g.add((u, FA.fuelRange, Literal(f"{float(r['fuel_range_km']):.1f}", datatype=XSD.decimal)))
        g.add((u, DCT.source, Literal("FloodAid-KR Synthetic Operational Layer (seed=42)")))
        g.add((u, DCT.license, LICENCE_CCBY))
        g.add((u, FA.isSynthetic, Literal(True, datatype=XSD.boolean)))

    for _, r in teams_df.iterrows():
        if r["operates_vehicle"] not in veh_uri or r["assigned_to"] not in area_uri:
            continue
        u = RES[f"{r['class']}/{r['id']}"]
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA[r["class"]]))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        g.add((u, FA.operatesVehicle, veh_uri[r["operates_vehicle"]]))
        g.add((u, FA.assignedTo, area_uri[r["assigned_to"]]))
        g.add((u, DCT.source, Literal("FloodAid-KR Synthetic Operational Layer (seed=42)")))
        g.add((u, DCT.license, LICENCE_CCBY))
        g.add((u, FA.isSynthetic, Literal(True, datatype=XSD.boolean)))

    for _, r in supplies_df.iterrows():
        if r["stored_at"] not in fac_uri:
            continue
        u = RES[f"SupplyItem/{r['id']}"]
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA.SupplyItem))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        g.add((u, FA.storedAt, fac_uri[r["stored_at"]]))
        g.add((u, FA.stockQuantity, Literal(int(r["stock_quantity"]), datatype=XSD.integer)))
        g.add((u, DCT.source, Literal("FloodAid-KR Synthetic Operational Layer (seed=42)")))
        g.add((u, DCT.license, LICENCE_CCBY))
        g.add((u, FA.isSynthetic, Literal(True, datatype=XSD.boolean)))

    for _, r in vuln_df.iterrows():
        if r["area_id"] not in area_uri:
            continue
        u = RES[f"VulnerableGroup/{r['id']}"]
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, FA.VulnerableGroup))
        g.add((u, RDFS.label, Literal(str(r["label_en"]), lang="en")))
        g.add((u, FA.vulnerableCount, Literal(int(r["vulnerable_count"]), datatype=XSD.integer)))
        g.add((area_uri[r["area_id"]], FA.hasVulnerableGroup, u))
        g.add((u, DCT.source, Literal("FloodAid-KR Synthetic Operational Layer (seed=42)")))
        g.add((u, DCT.license, LICENCE_CCBY))
        g.add((u, FA.isSynthetic, Literal(True, datatype=XSD.boolean)))

    return g, area_uri, link_uri


def build_scenario_graphs(area_uri: dict[str, URIRef], link_uri: dict[str, URIRef]) -> dict[str, Graph]:
    areas_df = pd.read_csv(CLEAN_DIR / "areas.csv")
    links_df = pd.read_csv(CLEAN_DIR / "transport_links.csv")
    scenarios_df = pd.read_csv(SYN_DIR / "scenarios.csv")
    blockages_df = pd.read_csv(SYN_DIR / "scenario_blockages.csv")
    obs_df = pd.read_csv(SYN_DIR / "scenario_observations.csv")
    shelter_status_df = pd.read_csv(SYN_DIR / "shelter_status.csv")
    vuln_areas = set(pd.read_csv(SYN_DIR / "vulnerable_groups.csv")["area_id"])

    settle_df = areas_df[areas_df["class"].isin(["Town", "Village"])]
    max_pop = float(settle_df["population"].max())
    pop_map = dict(zip(settle_df["id"], settle_df["population"]))

    # Map area -> incident link ids
    inc_links: dict[str, list[str]] = {aid: [] for aid in settle_df["id"]}
    for _, r in links_df.iterrows():
        if r["area_a"] in inc_links:
            inc_links[r["area_a"]].append(r["id"])
        if r["area_b"] in inc_links:
            inc_links[r["area_b"]].append(r["id"])

    SCEN_DIR.mkdir(parents=True, exist_ok=True)
    scenario_graphs: dict[str, Graph] = {}

    for _, sc in scenarios_df.iterrows():
        sid = sc["id"]
        ds = Dataset()
        bind_prefixes(ds)
        ng_iri = GRAPH_NS[sid]
        ng = ds.graph(ng_iri)
        bind_prefixes(ng)

        sc_u = RES[f"FloodScenario/{sid}"]
        ev_u = RES[f"FloodEvent/ev_{sid.lower()}_kabul"]
        ng.add((sc_u, RDF.type, OWL.NamedIndividual))
        ng.add((sc_u, RDF.type, FA.FloodScenario))
        ng.add((sc_u, RDFS.label, Literal(str(sc["label_en"]), lang="en")))
        ng.add((sc_u, RDFS.comment, Literal(str(sc["description"]), lang="en")))
        ng.add((sc_u, FA.isSynthetic, Literal(True, datatype=XSD.boolean)))

        ng.add((ev_u, RDF.type, OWL.NamedIndividual))
        ng.add((ev_u, RDF.type, FA.FloodEvent))
        ng.add((ev_u, RDFS.label, Literal(f"{sid} Kabul River Flood Event", lang="en")))
        ng.add((ev_u, FA.partOfScenario, sc_u))
        ng.add((ev_u, FA.hasSeverity, FA[str(sc["severity"])]))
        ng.add((ev_u, FA.overflowedFrom, RES[f"River/{sc['river_id']}"]))
        ng.add((ev_u, FA.isSynthetic, Literal(True, datatype=XSD.boolean)))

        # Blocked links & OpenLink assertions
        blocked_set = set(blockages_df[blockages_df["scenario_id"] == sid]["link_id"])
        for lid, lu in link_uri.items():
            if lid in blocked_set:
                ng.add((lu, FA.blockedBy, ev_u))
                ng.add((lu, FA.isBlocked, Literal(True, datatype=XSD.boolean)))
            else:
                ng.add((lu, RDF.type, FA.OpenLink))
                ng.add((lu, FA.isBlocked, Literal(False, datatype=XSD.boolean)))

        # Flood depth observations & urgencyScore (0.30*P + 0.30*F + 0.20*V + 0.20*C)
        sc_obs = obs_df[obs_df["scenario_id"] == sid]
        max_depth = max(0.1, float(sc_obs["flood_level_m"].max()))
        for _, ob in sc_obs.iterrows():
            aid = ob["area_id"]
            if aid not in area_uri:
                continue
            au = area_uri[aid]
            ou = RES[f"FloodObservation/{ob['obs_id']}"]
            depth = float(ob["flood_level_m"])
            ng.add((ou, RDF.type, OWL.NamedIndividual))
            ng.add((ou, RDF.type, FA.FloodObservation))
            ng.add((ou, FA.observationOf, au))
            ng.add((ou, FA.floodLevel, Literal(f"{depth:.2f}", datatype=XSD.decimal)))
            ng.add((ou, FA.isSynthetic, Literal(True, datatype=XSD.boolean)))
            if depth >= 1.0:
                ng.add((au, FA.affectedBy, ev_u))

            # Urgency score
            p_norm = pop_map.get(aid, 0) / max_pop
            f_norm = depth / max_depth
            v_flag = 1.0 if aid in vuln_areas else 0.0
            c_flag = 1.0 if (inc_links.get(aid) and all(l in blocked_set for l in inc_links[aid])) else 0.0
            score = round(0.30 * p_norm + 0.30 * f_norm + 0.20 * v_flag + 0.20 * c_flag, 3)
            ng.add((au, FA.urgencyScore, Literal(f"{score:.3f}", datatype=XSD.decimal)))

        # Shelter occupancies per scenario (S3 & S5 overload Pabbi, Pir Sabaq, Nowshera Kalan)
        occ_col = "occupancy_s3" if sid in ("S3", "S5") else "occupancy_s1"
        for _, sh in shelter_status_df.iterrows():
            su = RES[f"Shelter/{sh['shelter_id']}"]
            ng.add((su, FA.occupancy, Literal(int(sh[occ_col]), datatype=XSD.integer)))

        # S6: Deliberate SHACL + OWL violations for validation testing
        if sid == "S6":
            bad_area = RES["Village/bad_negative_pop_village"]
            ng.add((bad_area, RDF.type, OWL.NamedIndividual))
            ng.add((bad_area, RDF.type, FA.Village))
            ng.add((bad_area, RDFS.label, Literal("Invalid Negative-Population Village (S6 Test)", lang="en")))
            ng.add((bad_area, FA.population, Literal(-500, datatype=XSD.integer)))  # SHACL violation: pop < 0
            ng.add((bad_area, FA.urgencyScore, Literal("1.45", datatype=XSD.decimal)))  # SHACL violation: > 1.0

            bad_fac = RES["Shelter/bad_shelter_hospital_s6"]
            ng.add((bad_fac, RDF.type, OWL.NamedIndividual))
            ng.add((bad_fac, RDF.type, FA.Shelter))
            ng.add((bad_fac, RDF.type, FA.Hospital))  # OWL disjoint + SHACL violation
            ng.add((bad_fac, FA.capacity, Literal(100, datatype=XSD.integer)))
            ng.add((bad_fac, FA.occupancy, Literal(-10, datatype=XSD.integer)))  # SHACL violation: occ < 0

            bad_link = RES["Road/bad_dangling_road_s6"]
            ng.add((bad_link, RDF.type, OWL.NamedIndividual))
            ng.add((bad_link, RDF.type, FA.Road))
            ng.add((bad_link, FA.connects, area_uri["pabbi"]))  # SHACL violation: only 1 area (needs 2)
            ng.add((bad_link, FA.lengthKm, Literal("-2.5", datatype=XSD.decimal)))  # SHACL violation: <= 0

        out_trig = SCEN_DIR / f"{sid}.trig"
        ds.serialize(destination=str(out_trig), format="trig")
        scenario_graphs[sid] = ng
        print(f"[OK] {out_trig} ({len(ng)} triples)")

    return scenario_graphs


def build_full_owl(base_g: Graph, s3_g: Graph):
    """Build ontology/floodaid-full.owl (T-Box + base individuals + Scenario S3 facts, RDF/XML)."""
    full = Graph()
    full.parse(str(TBOX_PATH), format="xml")
    for t in base_g:
        full.add(t)
    for t in s3_g:
        full.add(t)
    out = Path("ontology/floodaid-full.owl")
    full.serialize(destination=str(out), format="xml")
    print(f"[OK] {out} ({len(full)} triples)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slice", type=int, default=None, help="Convert only first N settlements as a test slice")
    args = parser.parse_args()

    RDF_DIR.mkdir(parents=True, exist_ok=True)
    base_g, area_uri, link_uri = build_base_graph(slice_n=args.slice)

    if args.slice is not None:
        out_slice = RDF_DIR / f"floodaid-slice-{args.slice}.ttl"
        base_g.serialize(destination=str(out_slice), format="turtle")
        print(f"[OK] Test slice {out_slice} ({len(base_g)} triples)")
        return

    out_base = RDF_DIR / "floodaid-data.ttl"
    base_g.serialize(destination=str(out_base), format="turtle")
    print(f"[OK] {out_base} ({len(base_g)} triples)")

    scen_graphs = build_scenario_graphs(area_uri, link_uri)
    build_full_owl(base_g, scen_graphs["S3"])


if __name__ == "__main__":
    main()
