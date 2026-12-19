"""CP2: Build ontology/floodaid-tbox.owl (RDF/XML) for FloodAid-KR.

Meets every ontology design guideline in the AI311 Project Brief:
- 41 classes (27 primitive + 14 defined/rule-target) with rdfs:label & rdfs:comment
- Enumeration (SeverityLevel), Union (Settlement, ReliefFacility),
  Intersection (BlockedLink, PriorityCutOffArea), Complement (OpenLink),
  Universal/range restriction (CutOffArea), Cardinality (WellConnectedArea, SingleAccessArea),
  Datatype facet restriction (HighPriorityArea), Chained defined class (IsolatedHospital)
- 18 object properties (3 functional, 1 inverse-functional, 1 transitive, 2 inverse pairs,
  all 18 with explicit rdfs:domain & rdfs:range)
- 12 datatype properties (+ wgs84:lat/long referenced by IRI)
- Sibling disjointness via owl:AllDisjointClasses
- Reused vocabularies referenced by IRI (geo, wgs84, sosa, time, prov, dct, skos, schema)
"""
from pathlib import Path
from rdflib import Graph, Namespace, BNode, Literal, URIRef
from rdflib.collection import Collection
from rdflib.namespace import RDF, RDFS, OWL, XSD

FA = Namespace("http://example.org/floodaid/ontology#")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")
WGS84 = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
SOSA = Namespace("http://www.w3.org/ns/sosa/")
TIME = Namespace("http://www.w3.org/2006/time#")
PROV = Namespace("http://www.w3.org/ns/prov#")
DCT = Namespace("http://purl.org/dc/terms/")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
SCHEMA = Namespace("http://schema.org/")

ONTOLOGY_IRI = URIRef("http://example.org/floodaid/ontology")


def add_list(g: Graph, items: list) -> BNode:
    head = BNode()
    Collection(g, head, items)
    return head


def add_class(g: Graph, name: str, label: str, comment: str, parents: list | None = None) -> URIRef:
    cls = FA[name]
    g.add((cls, RDF.type, OWL.Class))
    g.add((cls, RDFS.label, Literal(label, lang="en")))
    g.add((cls, RDFS.comment, Literal(comment, lang="en")))
    for p in (parents or []):
        g.add((cls, RDFS.subClassOf, p))
    return cls


def add_disjoint_group(g: Graph, classes: list[URIRef]):
    bn = BNode()
    g.add((bn, RDF.type, OWL.AllDisjointClasses))
    g.add((bn, OWL.members, add_list(g, classes)))


def add_restriction(
    g: Graph,
    prop: URIRef,
    *,
    some_values_from=None,
    all_values_from=None,
    min_qual_card: tuple[int, URIRef] | None = None,
    exact_qual_card: tuple[int, URIRef] | None = None,
) -> BNode:
    r = BNode()
    g.add((r, RDF.type, OWL.Restriction))
    g.add((r, OWL.onProperty, prop))
    if some_values_from is not None:
        g.add((r, OWL.someValuesFrom, some_values_from))
    if all_values_from is not None:
        g.add((r, OWL.allValuesFrom, all_values_from))
    if min_qual_card is not None:
        n, target = min_qual_card
        g.add((r, OWL.minQualifiedCardinality, Literal(n, datatype=XSD.nonNegativeInteger)))
        g.add((r, OWL.onClass, target))
    if exact_qual_card is not None:
        n, target = exact_qual_card
        g.add((r, OWL.qualifiedCardinality, Literal(n, datatype=XSD.nonNegativeInteger)))
        g.add((r, OWL.onClass, target))
    return r


def add_intersection(g: Graph, members: list) -> BNode:
    bn = BNode()
    g.add((bn, RDF.type, OWL.Class))
    g.add((bn, OWL.intersectionOf, add_list(g, members)))
    return bn


def add_union(g: Graph, members: list) -> BNode:
    bn = BNode()
    g.add((bn, RDF.type, OWL.Class))
    g.add((bn, OWL.unionOf, add_list(g, members)))
    return bn


def add_complement(g: Graph, target: URIRef) -> BNode:
    bn = BNode()
    g.add((bn, RDF.type, OWL.Class))
    g.add((bn, OWL.complementOf, target))
    return bn


def build_tbox() -> Graph:
    g = Graph()
    g.bind("fa", FA)
    g.bind("owl", OWL)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)
    g.bind("geo", GEO)
    g.bind("wgs84", WGS84)
    g.bind("sosa", SOSA)
    g.bind("time", TIME)
    g.bind("prov", PROV)
    g.bind("dct", DCT)
    g.bind("skos", SKOS)
    g.bind("schema", SCHEMA)

    # Ontology header metadata
    g.add((ONTOLOGY_IRI, RDF.type, OWL.Ontology))
    g.add((ONTOLOGY_IRI, DCT.title, Literal("FloodAid-KR Flood Relief Ontology (T-Box)", lang="en")))
    g.add((ONTOLOGY_IRI, DCT.description, Literal(
        "OWL 2 T-Box ontology for flood relief planning, road accessibility reasoning, "
        "and resource coordination in Nowshera District, Khyber Pakhtunkhwa, Pakistan.",
        lang="en",
    )))
    g.add((ONTOLOGY_IRI, DCT.creator, Literal("Abdul Rehman, Haseeb Syed, Nohail Faraz (GIKI AI311 Fall 2026)")))
    g.add((ONTOLOGY_IRI, DCT.license, URIRef("https://creativecommons.org/licenses/by/4.0/")))
    g.add((ONTOLOGY_IRI, OWL.versionInfo, Literal("1.0.0")))

    # External vocabulary classes declared by IRI (keeps Protégé offline-friendly)
    for ext_cls, lbl in [
        (GEO.Feature, "GeoSPARQL Feature"),
        (SOSA.Observation, "SOSA Observation"),
        (TIME.TemporalEntity, "OWL-Time Temporal Entity"),
        (PROV.Entity, "PROV-O Entity"),
        (SCHEMA.Hospital, "Schema.org Hospital"),
    ]:
        g.add((ext_cls, RDF.type, OWL.Class))
        g.add((ext_cls, RDFS.label, Literal(lbl, lang="en")))

    # External annotation/datatype/object properties referenced by IRI
    for ext_ap in [DCT.source, DCT.license, DCT.title, DCT.description, SKOS.exactMatch, SKOS.closeMatch]:
        g.add((ext_ap, RDF.type, OWL.AnnotationProperty))
    g.add((PROV.wasDerivedFrom, RDF.type, OWL.ObjectProperty))
    for coord_p in [WGS84.lat, WGS84.long]:
        g.add((coord_p, RDF.type, OWL.DatatypeProperty))
        g.add((coord_p, RDFS.range, XSD.decimal))

    # =========================================================================
    # 1. PRIMITIVE CLASSES (27)
    # =========================================================================
    # Area hierarchy (6)
    c_area = add_class(g, "Area", "Area", "A geographic or administrative area in the flood-relief region.", [GEO.Feature])
    c_village = add_class(g, "Village", "Village", "A rural village settlement within a union council.", [c_area])
    c_town = add_class(g, "Town", "Town", "An urban or semi-urban town settlement.", [c_area])
    c_uc = add_class(g, "UnionCouncil", "Union Council", "An administrative union council subdivision of a tehsil/district.", [c_area])
    c_district = add_class(g, "District", "District", "An administrative district (e.g., Nowshera District).", [c_area])
    c_province = add_class(g, "Province", "Province", "A provincial administrative division (e.g., Khyber Pakhtunkhwa).", [c_area])

    # River (1)
    c_river = add_class(g, "River", "River", "A river or major waterway capable of overflowing during floods.", [GEO.Feature])

    # Facility hierarchy (4)
    c_facility = add_class(g, "Facility", "Facility", "A physical facility relevant to flood relief operations.", [GEO.Feature])
    c_shelter = add_class(g, "Shelter", "Shelter", "A designated or candidate emergency relief shelter (e.g., school, community hall).", [c_facility])
    c_hospital = add_class(g, "Hospital", "Hospital", "A medical hospital or health facility.", [c_facility])
    g.add((c_hospital, OWL.equivalentClass, SCHEMA.Hospital))
    c_depot = add_class(g, "Depot", "Depot", "A logistics depot or Rescue 1122 station storing relief supplies and vehicles.", [c_facility])

    # TransportLink hierarchy (3)
    c_link = add_class(g, "TransportLink", "Transport Link", "A road or bridge link connecting two areas in the transport network.", [GEO.Feature])
    c_road = add_class(g, "Road", "Road", "A road segment connecting two areas.", [c_link])
    c_bridge = add_class(g, "Bridge", "Bridge", "A bridge crossing a river or nullah between two areas.", [c_link])

    # Vehicle hierarchy (4)
    c_vehicle = add_class(g, "Vehicle", "Vehicle", "A relief vehicle used to transport teams or supplies.")
    c_truck = add_class(g, "Truck", "Truck", "A heavy relief truck for carrying bulk supplies.", [c_vehicle])
    c_boat = add_class(g, "Boat", "Boat", "A rescue boat capable of navigating flooded zones.", [c_vehicle])
    c_ambulance = add_class(g, "Ambulance", "Ambulance", "An emergency medical ambulance.", [c_vehicle])

    # ReliefTeam hierarchy (3)
    c_team = add_class(g, "ReliefTeam", "Relief Team", "An emergency response team deployed during floods.")
    c_med_team = add_class(g, "MedicalTeam", "Medical Team", "A relief team providing emergency medical care.", [c_team])
    c_rescue_team = add_class(g, "RescueTeam", "Rescue Team", "A search-and-rescue or evacuation team.", [c_team])

    # Operational, Event & Provenance classes (6)
    c_supply = add_class(g, "SupplyItem", "Supply Item", "A relief supply stock item (e.g., food packs, tents, medicine) stored at a depot.")
    c_scenario = add_class(g, "FloodScenario", "Flood Scenario", "A named flood scenario (S1-S6) encapsulating flood events and blockages.")
    c_event = add_class(g, "FloodEvent", "Flood Event", "A real or scenario flood event affecting areas and transport links.", [TIME.TemporalEntity])
    c_obs = add_class(g, "FloodObservation", "Flood Observation", "An observation recording flood water depth at a specific area.", [SOSA.Observation])
    c_vuln = add_class(g, "VulnerableGroup", "Vulnerable Group", "A vulnerable population group (e.g., elderly, children, disabled) residing in an area.")
    c_source = add_class(g, "DataSource", "Data Source", "A provenance record describing the origin and licence of data in the graph.", [PROV.Entity])

    # =========================================================================
    # 2. OBJECT PROPERTIES (18)
    # =========================================================================
    obj_props = [
        ("connects", "connects", "Links a transport link (road or bridge) to an area it connects.", c_link, c_area, []),
        ("hasRoadAccess", "has road access", "Inverse of connects; links an area to a transport link serving it.", c_area, c_link, []),
        ("partOf", "part of", "Transitive administrative containment (e.g., Village partOf UnionCouncil partOf District).", c_area, c_area, [OWL.TransitiveProperty]),
        ("locatedIn", "located in", "Links a facility to the area in which it is situated.", c_facility, c_area, []),
        ("nearestShelter", "nearest shelter", "Functional link from an area to its primary designated nearest shelter.", c_area, c_shelter, [OWL.FunctionalProperty]),
        ("assignedTo", "assigned to", "Links a relief team to an area it is currently assigned to serve.", c_team, c_area, []),
        ("servedBy", "served by", "Inverse of assignedTo; links an area to a relief team serving it.", c_area, c_team, []),
        ("operatesVehicle", "operates vehicle", "Inverse-functional link from a relief team to a vehicle it operates (each vehicle has at most one operating team).", c_team, c_vehicle, [OWL.InverseFunctionalProperty]),
        ("carries", "carries", "Links a vehicle to a supply item it carries.", c_vehicle, c_supply, []),
        ("storedAt", "stored at", "Functional link from a supply stock item to the depot where it is stored.", c_supply, c_depot, [OWL.FunctionalProperty]),
        ("basedAt", "based at", "Links a vehicle to the depot where it is stationed.", c_vehicle, c_depot, []),
        ("blockedBy", "blocked by", "Links a transport link to a flood event that renders it impassable.", c_link, c_event, []),
        ("affectedBy", "affected by", "Links an area to a flood event affecting it.", c_area, c_event, []),
        ("hasSeverity", "has severity", "Functional link from a flood event to its enumerated SeverityLevel.", c_event, FA.SeverityLevel, [OWL.FunctionalProperty]),
        ("hasVulnerableGroup", "has vulnerable group", "Links an area to a vulnerable population group located there.", c_area, c_vuln, []),
        ("partOfScenario", "part of scenario", "Links a flood event to the flood scenario it belongs to.", c_event, c_scenario, []),
        ("overflowedFrom", "overflowed from", "Links a flood event to the river that overflowed.", c_event, c_river, []),
        ("observationOf", "observation of", "Links a flood observation to the area where flood depth was measured.", c_obs, c_area, []),
    ]
    for pname, lbl, cmt, dom, rng, extra_types in obj_props:
        p = FA[pname]
        g.add((p, RDF.type, OWL.ObjectProperty))
        for et in extra_types:
            g.add((p, RDF.type, et))
        g.add((p, RDFS.label, Literal(lbl, lang="en")))
        g.add((p, RDFS.comment, Literal(cmt, lang="en")))
        g.add((p, RDFS.domain, dom))
        g.add((p, RDFS.range, rng))

    # Inverse pairs
    g.add((FA.connects, OWL.inverseOf, FA.hasRoadAccess))
    g.add((FA.assignedTo, OWL.inverseOf, FA.servedBy))

    # =========================================================================
    # 3. DATATYPE PROPERTIES (12)
    # =========================================================================
    data_props = [
        ("population", "population", "Resident population of an area (PBS 2023 Census).", c_area, XSD.integer, True),
        ("floodLevel", "flood level (m)", "Observed or scenario flood water depth in meters.", c_obs, XSD.decimal, True),
        ("capacity", "capacity", "Maximum capacity of a shelter (persons) or vehicle (kg/persons); functional.", None, XSD.integer, True),
        ("occupancy", "occupancy", "Current number of displaced persons occupying a shelter.", c_shelter, XSD.integer, True),
        ("travelTime", "travel time (min)", "Normal travel time along a transport link in minutes.", c_link, XSD.decimal, True),
        ("lengthKm", "length (km)", "Physical length of a road or bridge link in kilometers.", c_link, XSD.decimal, True),
        ("fuelRange", "fuel range (km)", "Maximum operational range of a vehicle in kilometers.", c_vehicle, XSD.decimal, True),
        ("stockQuantity", "stock quantity", "Available units of a relief supply item at a depot.", c_supply, XSD.integer, True),
        ("urgencyScore", "urgency score", "Normalized flood relief urgency score in [0.0, 1.0].", c_area, XSD.decimal, True),
        ("vulnerableCount", "vulnerable count", "Number of vulnerable individuals in a vulnerable group.", c_vuln, XSD.integer, True),
        ("isBlocked", "is blocked", "Boolean flag indicating whether a transport link is blocked in a scenario.", c_link, XSD.boolean, True),
        ("isSynthetic", "is synthetic", "Provenance flag marking operational overlay values synthesized for scenarios.", None, XSD.boolean, False),
    ]
    for pname, lbl, cmt, dom, rng, is_func in data_props:
        p = FA[pname]
        g.add((p, RDF.type, OWL.DatatypeProperty))
        if is_func:
            g.add((p, RDF.type, OWL.FunctionalProperty))
        g.add((p, RDFS.label, Literal(lbl, lang="en")))
        g.add((p, RDFS.comment, Literal(cmt, lang="en")))
        if dom is not None:
            g.add((p, RDFS.domain, dom))
        g.add((p, RDFS.range, rng))

    # =========================================================================
    # 4. DEFINED & RULE-TARGET CLASSES (14)
    # =========================================================================
    # 4.1 Enumeration: SeverityLevel == {Low, Moderate, High, Critical}
    c_sev = add_class(g, "SeverityLevel", "Severity Level", "Enumerated flood severity level: Low, Moderate, High, or Critical.")
    sev_inds = [FA.Low, FA.Moderate, FA.High, FA.Critical]
    for ind, lbl in zip(sev_inds, ["Low", "Moderate", "High", "Critical"]):
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, c_sev))
        g.add((ind, RDFS.label, Literal(lbl, lang="en")))
    g.add((c_sev, OWL.equivalentClass, BNode()))
    # Attach owl:oneOf properly
    sev_enum = BNode()
    g.remove((c_sev, OWL.equivalentClass, None))
    g.add((sev_enum, RDF.type, OWL.Class))
    g.add((sev_enum, OWL.oneOf, add_list(g, sev_inds)))
    g.add((c_sev, OWL.equivalentClass, sev_enum))
    # Distinct nominals
    all_diff = BNode()
    g.add((all_diff, RDF.type, OWL.AllDifferent))
    g.add((all_diff, OWL.distinctMembers, add_list(g, sev_inds)))

    # 4.2 Union: Settlement == Village or Town
    c_settlement = add_class(g, "Settlement", "Settlement", "A populated settlement, defined as the union of Village and Town.", [c_area])
    g.add((c_settlement, OWL.equivalentClass, add_union(g, [c_village, c_town])))

    # 4.3 Union: ReliefFacility == Shelter or Hospital or Depot
    c_rel_fac = add_class(g, "ReliefFacility", "Relief Facility", "Any operational relief facility, defined as the union of Shelter, Hospital, and Depot.", [c_facility])
    g.add((c_rel_fac, OWL.equivalentClass, add_union(g, [c_shelter, c_hospital, c_depot])))

    # 4.4 Intersection: BlockedLink == TransportLink and (blockedBy some FloodEvent)
    c_blocked = add_class(g, "BlockedLink", "Blocked Link", "A transport link that is blocked by at least one flood event.", [c_link])
    r_blocked_by = add_restriction(g, FA.blockedBy, some_values_from=c_event)
    g.add((c_blocked, OWL.equivalentClass, add_intersection(g, [c_link, r_blocked_by])))

    # 4.5 Complement: OpenLink == TransportLink and (not BlockedLink)
    c_open = add_class(g, "OpenLink", "Open Link", "A transport link that is not a BlockedLink (open for relief traffic).", [c_link])
    g.add((c_open, OWL.equivalentClass, add_intersection(g, [c_link, add_complement(g, c_blocked)])))

    # 4.6 Universal / Range restriction: CutOffArea == Area and (hasRoadAccess some TransportLink) and (hasRoadAccess only BlockedLink)
    c_cutoff = add_class(g, "CutOffArea", "Cut-Off Area", "An area that has road access links, all of which are BlockedLinks.", [c_area])
    r_has_some_link = add_restriction(g, FA.hasRoadAccess, some_values_from=c_link)
    r_only_blocked = add_restriction(g, FA.hasRoadAccess, all_values_from=c_blocked)
    g.add((c_cutoff, OWL.equivalentClass, add_intersection(g, [c_area, r_has_some_link, r_only_blocked])))

    # 4.7 Existential: AccessibleArea == Area and (hasRoadAccess some OpenLink)
    c_accessible = add_class(g, "AccessibleArea", "Accessible Area", "An area with at least one open transport link.", [c_area])
    r_some_open = add_restriction(g, FA.hasRoadAccess, some_values_from=c_open)
    g.add((c_accessible, OWL.equivalentClass, add_intersection(g, [c_area, r_some_open])))

    # 4.8 Min Cardinality: WellConnectedArea == Area and (hasRoadAccess min 2 TransportLink)
    c_well_conn = add_class(g, "WellConnectedArea", "Well-Connected Area", "An area served by at least two distinct transport links.", [c_area])
    r_min2 = add_restriction(g, FA.hasRoadAccess, min_qual_card=(2, c_link))
    g.add((c_well_conn, OWL.equivalentClass, add_intersection(g, [c_area, r_min2])))

    # 4.9 Exact Cardinality: SingleAccessArea == Area and (hasRoadAccess exactly 1 TransportLink)
    c_single = add_class(g, "SingleAccessArea", "Single-Access Area", "An area connected by exactly one transport link (high cut-off vulnerability).", [c_area])
    r_exact1 = add_restriction(g, FA.hasRoadAccess, exact_qual_card=(1, c_link))
    g.add((c_single, OWL.equivalentClass, add_intersection(g, [c_area, r_exact1])))

    # 4.10 Datatype Facet Restriction: HighPriorityArea == Area and (urgencyScore some xsd:decimal[>= 0.60])
    c_high_prio = add_class(g, "HighPriorityArea", "High-Priority Area", "An area with an urgencyScore greater than or equal to 0.60.", [c_area])
    dt_range = BNode()
    g.add((dt_range, RDF.type, RDFS.Datatype))
    g.add((dt_range, OWL.onDatatype, XSD.decimal))
    facet = BNode()
    g.add((facet, XSD.minInclusive, Literal("0.60", datatype=XSD.decimal)))
    g.add((dt_range, OWL.withRestrictions, add_list(g, [facet])))
    r_high_urg = add_restriction(g, FA.urgencyScore, some_values_from=dt_range)
    g.add((c_high_prio, OWL.equivalentClass, add_intersection(g, [c_area, r_high_urg])))

    # 4.11 Chained Defined Class: IsolatedHospital == Hospital and (locatedIn some CutOffArea)
    c_iso_hosp = add_class(g, "IsolatedHospital", "Isolated Hospital", "A hospital located in an area inferred to be a CutOffArea.", [c_hospital])
    r_in_cutoff = add_restriction(g, FA.locatedIn, some_values_from=c_cutoff)
    g.add((c_iso_hosp, OWL.equivalentClass, add_intersection(g, [c_hospital, r_in_cutoff])))

    # 4.12 Intersection of Defined Classes: PriorityCutOffArea == CutOffArea and HighPriorityArea
    c_prio_cutoff = add_class(g, "PriorityCutOffArea", "Priority Cut-Off Area", "An area that is both a CutOffArea and a HighPriorityArea.", [c_cutoff, c_high_prio])
    g.add((c_prio_cutoff, OWL.equivalentClass, add_intersection(g, [c_cutoff, c_high_prio])))

    # 4.13 & 4.14 SWRL Rule-Target Classes
    c_overloaded = add_class(
        g, "OverloadedShelter", "Overloaded Shelter",
        "A shelter whose current occupancy exceeds its capacity (inferred via SWRL rule).",
        [c_shelter],
    )
    add_class(
        g, "NeedsAlternativeShelter", "Needs Alternative Shelter",
        "A CutOffArea whose nearestShelter is an OverloadedShelter (inferred via SWRL rule).",
        [c_cutoff],
    )

    # =========================================================================
    # 5. SIBLING DISJOINTNESS AXIOMS
    # =========================================================================
    add_disjoint_group(g, [
        c_area, c_river, c_facility, c_link, c_vehicle, c_team,
        c_supply, c_scenario, c_event, c_obs, c_vuln, c_source, c_sev,
    ])
    add_disjoint_group(g, [c_village, c_town, c_uc, c_district, c_province])
    add_disjoint_group(g, [c_shelter, c_hospital, c_depot])
    add_disjoint_group(g, [c_road, c_bridge])
    add_disjoint_group(g, [c_truck, c_boat, c_ambulance])
    add_disjoint_group(g, [c_med_team, c_rescue_team])

    return g


def main():
    g = build_tbox()
    out_path = Path("ontology/floodaid-tbox.owl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(out_path), format="xml")
    print(f"[OK] Wrote {out_path} ({len(g)} triples)")


if __name__ == "__main__":
    main()
