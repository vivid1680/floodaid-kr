"""CP3: Build ontology/floodaid-handannotated.owl, ontology/floodaid-inconsistent-test.owl,
and ontology/catalog-v001.xml (for offline Protégé owl:imports resolution).

Hand-annotated individuals exercise EVERY defined class, property characteristic,
closure axiom, and SWRL rule in FloodAid-KR:
- BlockedLink, OpenLink, CutOffArea, AccessibleArea, SingleAccessArea,
  WellConnectedArea, HighPriorityArea, PriorityCutOffArea, IsolatedHospital,
  Settlement, ReliefFacility, transitive partOf, inverse hasRoadAccess & servedBy
- SWRL rules: OverloadedShelter (occupancy > capacity), NeedsAlternativeShelter
- Deliberate inconsistency file: Shelter+Hospital, two capacities, OpenLink+blockedBy
"""
from pathlib import Path
from rdflib import Graph, Namespace, BNode, Literal, URIRef
from rdflib.collection import Collection
from rdflib.namespace import RDF, RDFS, OWL, XSD

FA = Namespace("http://example.org/floodaid/ontology#")
RES = Namespace("http://example.org/floodaid/resource/")
SWRL = Namespace("http://www.w3.org/2003/11/swrl#")
SWRLB = Namespace("http://www.w3.org/2003/11/swrlb#")
DCT = Namespace("http://purl.org/dc/terms/")
WGS84 = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")

TBOX_IRI = URIRef("http://example.org/floodaid/ontology")
HAND_IRI = URIRef("http://example.org/floodaid/handannotated")
SWRL_IRI = URIRef("http://example.org/floodaid/swrl-rules")
INCON_IRI = URIRef("http://example.org/floodaid/inconsistent-test")


def add_list(g: Graph, items: list) -> BNode:
    head = BNode()
    Collection(g, head, items)
    return head


def add_closure_only(g: Graph, ind: URIRef, prop: URIRef, allowed_inds: list[URIRef]):
    """Assert local closure axiom: ind rdf:type (prop only {allowed_inds...})."""
    enum_cls = BNode()
    g.add((enum_cls, RDF.type, OWL.Class))
    g.add((enum_cls, OWL.oneOf, add_list(g, allowed_inds)))
    restr = BNode()
    g.add((restr, RDF.type, OWL.Restriction))
    g.add((restr, OWL.onProperty, prop))
    g.add((restr, OWL.allValuesFrom, enum_cls))
    g.add((ind, RDF.type, restr))


def add_swrl_var(g: Graph, name: str) -> URIRef:
    v = URIRef(f"http://example.org/floodaid/handannotated#{name}")
    g.add((v, RDF.type, SWRL.Variable))
    return v


def add_swrl_class_atom(g: Graph, cls: URIRef, arg1: URIRef) -> BNode:
    a = BNode()
    g.add((a, RDF.type, SWRL.ClassAtom))
    g.add((a, SWRL.classPredicate, cls))
    g.add((a, SWRL.argument1, arg1))
    return a


def add_swrl_obj_atom(g: Graph, prop: URIRef, arg1: URIRef, arg2: URIRef) -> BNode:
    a = BNode()
    g.add((a, RDF.type, SWRL.IndividualPropertyAtom))
    g.add((a, SWRL.propertyPredicate, prop))
    g.add((a, SWRL.argument1, arg1))
    g.add((a, SWRL.argument2, arg2))
    return a


def add_swrl_data_atom(g: Graph, prop: URIRef, arg1: URIRef, arg2: URIRef) -> BNode:
    a = BNode()
    g.add((a, RDF.type, SWRL.DatavaluedPropertyAtom))
    g.add((a, SWRL.propertyPredicate, prop))
    g.add((a, SWRL.argument1, arg1))
    g.add((a, SWRL.argument2, arg2))
    return a


def add_swrl_builtin_atom(g: Graph, builtin: URIRef, args: list) -> BNode:
    a = BNode()
    g.add((a, RDF.type, SWRL.BuiltinAtom))
    g.add((a, SWRL.builtin, builtin))
    g.add((a, SWRL.arguments, add_list(g, args)))
    return a


def add_swrl_rule(g: Graph, label: str, comment: str, body_atoms: list, head_atoms: list):
    imp = BNode()
    g.add((imp, RDF.type, SWRL.Imp))
    g.add((imp, RDFS.label, Literal(label, lang="en")))
    g.add((imp, RDFS.comment, Literal(comment, lang="en")))

    def atom_list(atoms):
        if not atoms:
            return RDF.nil
        node = BNode()
        g.add((node, RDF.type, SWRL.AtomList))
        g.add((node, RDF.first, atoms[0]))
        g.add((node, RDF.rest, atom_list(atoms[1:])))
        return node

    g.add((imp, SWRL.body, atom_list(body_atoms)))
    g.add((imp, SWRL.head, atom_list(head_atoms)))


def new_graph(onto_iri: URIRef, title: str) -> Graph:
    g = Graph()
    g.bind("fa", FA)
    g.bind("res", RES)
    g.bind("owl", OWL)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)
    g.bind("swrl", SWRL)
    g.bind("swrlb", SWRLB)
    g.bind("dct", DCT)
    g.bind("wgs84", WGS84)
    g.add((onto_iri, RDF.type, OWL.Ontology))
    g.add((onto_iri, OWL.imports, TBOX_IRI))
    g.add((onto_iri, DCT.title, Literal(title, lang="en")))
    return g


def build_handannotated() -> Graph:
    g = new_graph(HAND_IRI, "FloodAid-KR Hand-Annotated Individuals & SWRL Rules (CP3)")

    def ind(path: str, cls: URIRef, label: str) -> URIRef:
        u = RES[path]
        g.add((u, RDF.type, OWL.NamedIndividual))
        g.add((u, RDF.type, cls))
        g.add((u, RDFS.label, Literal(label, lang="en")))
        return u

    # Administrative areas (7)
    d_nowshera = ind("District/nowshera", FA.District, "Nowshera District")
    g.add((d_nowshera, FA.population, Literal(1740705, datatype=XSD.integer)))

    uc_pabbi = ind("UnionCouncil/pabbi_uc", FA.UnionCouncil, "Pabbi Union Council")
    g.add((uc_pabbi, FA.partOf, d_nowshera))

    uc_jehangira = ind("UnionCouncil/jehangira_uc", FA.UnionCouncil, "Jehangira Union Council")
    g.add((uc_jehangira, FA.partOf, d_nowshera))

    t_pabbi = ind("Town/pabbi", FA.Town, "Pabbi")
    g.add((t_pabbi, FA.partOf, uc_pabbi))
    g.add((t_pabbi, FA.population, Literal(55200, datatype=XSD.integer)))
    g.add((t_pabbi, FA.urgencyScore, Literal("0.82", datatype=XSD.decimal)))
    g.add((t_pabbi, WGS84.lat, Literal("34.0100", datatype=XSD.decimal)))
    g.add((t_pabbi, WGS84.long, Literal("71.7975", datatype=XSD.decimal)))

    t_jehangira = ind("Town/jehangira", FA.Town, "Jehangira")
    g.add((t_jehangira, FA.partOf, uc_jehangira))
    g.add((t_jehangira, FA.population, Literal(48500, datatype=XSD.integer)))
    g.add((t_jehangira, FA.urgencyScore, Literal("0.45", datatype=XSD.decimal)))
    g.add((t_jehangira, WGS84.lat, Literal("33.9628", datatype=XSD.decimal)))
    g.add((t_jehangira, WGS84.long, Literal("72.2214", datatype=XSD.decimal)))

    v_pir_sabaq = ind("Village/pir_sabaq", FA.Village, "Pir Sabaq")
    g.add((v_pir_sabaq, FA.partOf, uc_pabbi))
    g.add((v_pir_sabaq, FA.population, Literal(18400, datatype=XSD.integer)))
    g.add((v_pir_sabaq, FA.urgencyScore, Literal("0.74", datatype=XSD.decimal)))

    v_azakhel = ind("Village/azakhel", FA.Village, "Azakhel")
    g.add((v_azakhel, FA.partOf, uc_pabbi))
    g.add((v_azakhel, FA.population, Literal(24100, datatype=XSD.integer)))
    g.add((v_azakhel, FA.urgencyScore, Literal("0.52", datatype=XSD.decimal)))

    # River & Flood Event (2)
    r_kabul = ind("River/kabul_river", FA.River, "Kabul River")
    ev_s3 = ind("FloodEvent/ev_s3_kabul", FA.FloodEvent, "Scenario S3 Kabul River Severe Flood")
    g.add((ev_s3, FA.hasSeverity, FA.Critical))
    g.add((ev_s3, FA.overflowedFrom, r_kabul))

    # Transport Links (6: 3 blocked, 3 open)
    l_kabul_bridge = ind("Bridge/bridge_kabul_pabbi", FA.Bridge, "Kabul River Bridge (Pabbi)")
    g.add((l_kabul_bridge, FA.connects, t_pabbi))
    g.add((l_kabul_bridge, FA.blockedBy, ev_s3))
    g.add((l_kabul_bridge, FA.travelTime, Literal("12.5", datatype=XSD.decimal)))

    l_ps_1 = ind("Road/road_pir_sabaq_north", FA.Road, "Pir Sabaq North Road")
    g.add((l_ps_1, FA.connects, v_pir_sabaq))
    g.add((l_ps_1, FA.blockedBy, ev_s3))

    l_ps_2 = ind("Road/road_pir_sabaq_south", FA.Road, "Pir Sabaq South Road")
    g.add((l_ps_2, FA.connects, v_pir_sabaq))
    g.add((l_ps_2, FA.blockedBy, ev_s3))

    l_gt_jeh = ind("Road/road_gt_jehangira", FA.Road, "GT Road (Jehangira Section)")
    g.add((l_gt_jeh, FA.connects, t_jehangira))
    g.add((l_gt_jeh, RDF.type, FA.OpenLink))

    l_attock_br = ind("Bridge/bridge_attock_jehangira", FA.Bridge, "Attock Khurd Bridge (Jehangira)")
    g.add((l_attock_br, FA.connects, t_jehangira))
    g.add((l_attock_br, RDF.type, FA.OpenLink))

    l_gt_aza = ind("Road/road_gt_azakhel", FA.Road, "GT Road (Azakhel Section)")
    g.add((l_gt_aza, FA.connects, v_azakhel))
    g.add((l_gt_aza, RDF.type, FA.OpenLink))

    # Local closure axioms (OWA -> allows CutOffArea & SingleAccessArea to fire!)
    add_closure_only(g, t_pabbi, FA.hasRoadAccess, [l_kabul_bridge])
    add_closure_only(g, v_pir_sabaq, FA.hasRoadAccess, [l_ps_1, l_ps_2])
    add_closure_only(g, t_jehangira, FA.hasRoadAccess, [l_gt_jeh, l_attock_br])
    add_closure_only(g, v_azakhel, FA.hasRoadAccess, [l_gt_aza])

    # Facilities (3: Hospital in CutOffArea, Overloaded Shelter, Depot)
    h_pabbi = ind("Hospital/pabbi_satellite_hospital", FA.Hospital, "Pabbi Satellite Hospital")
    g.add((h_pabbi, FA.locatedIn, t_pabbi))

    s_pabbi = ind("Shelter/shelter_pabbi_high_school", FA.Shelter, "Govt High School Pabbi Shelter")
    g.add((s_pabbi, FA.locatedIn, t_pabbi))
    g.add((s_pabbi, FA.capacity, Literal(300, datatype=XSD.integer)))
    g.add((s_pabbi, FA.occupancy, Literal(420, datatype=XSD.integer)))  # 420 > 300 -> SWRL OverloadedShelter
    g.add((t_pabbi, FA.nearestShelter, s_pabbi))

    dep_nowshera = ind("Depot/rescue1122_nowshera_depot", FA.Depot, "Rescue 1122 Nowshera Depot")
    g.add((dep_nowshera, FA.locatedIn, t_jehangira))

    # Fleet, Team & Supply (3)
    veh_truck = ind("Truck/truck_01", FA.Truck, "Rescue Truck 01")
    g.add((veh_truck, FA.basedAt, dep_nowshera))
    g.add((veh_truck, FA.capacity, Literal(5000, datatype=XSD.integer)))
    g.add((veh_truck, FA.fuelRange, Literal("450.0", datatype=XSD.decimal)))

    team_alpha = ind("RescueTeam/team_alpha", FA.RescueTeam, "Rescue 1122 Team Alpha")
    g.add((team_alpha, FA.operatesVehicle, veh_truck))
    g.add((team_alpha, FA.assignedTo, t_jehangira))

    sup_food = ind("SupplyItem/food_packs_nowshera", FA.SupplyItem, "Emergency Food Packs")
    g.add((sup_food, FA.storedAt, dep_nowshera))
    g.add((sup_food, FA.stockQuantity, Literal(1200, datatype=XSD.integer)))

    # Distinct individuals (essential for cardinality >= 2 and exact 1 under non-UNA!)
    all_inds = [
        d_nowshera, uc_pabbi, uc_jehangira, t_pabbi, t_jehangira, v_pir_sabaq, v_azakhel,
        r_kabul, ev_s3, l_kabul_bridge, l_ps_1, l_ps_2, l_gt_jeh, l_attock_br, l_gt_aza,
        h_pabbi, s_pabbi, dep_nowshera, veh_truck, team_alpha, sup_food,
    ]
    ad = BNode()
    g.add((ad, RDF.type, OWL.AllDifferent))
    g.add((ad, OWL.distinctMembers, add_list(g, all_inds)))

    # DL-safe SWRL Rule (no built-in atoms -> supported by HermiT, Pellet, and Drools):
    # CutOffArea(?a) ^ nearestShelter(?a, ?s) ^ OverloadedShelter(?s) -> NeedsAlternativeShelter(?a)
    v_a = add_swrl_var(g, "a")
    v_s = add_swrl_var(g, "s")
    add_swrl_rule(
        g,
        "NeedsAlternativeShelterRule",
        "Flags a CutOffArea whose nearestShelter is an OverloadedShelter as NeedsAlternativeShelter.",
        body_atoms=[
            add_swrl_class_atom(g, FA.CutOffArea, v_a),
            add_swrl_obj_atom(g, FA.nearestShelter, v_a, v_s),
            add_swrl_class_atom(g, FA.OverloadedShelter, v_s),
        ],
        head_atoms=[add_swrl_class_atom(g, FA.NeedsAlternativeShelter, v_a)],
    )

    return g


def build_swrl_rules_onto() -> Graph:
    """Companion SWRL ontology adding the swrlb:greaterThan built-in rule for Protégé SWRLTab/Drools & Pellet."""
    g = new_graph(SWRL_IRI, "FloodAid-KR SWRL Built-in Rules (Protégé SWRLTab / Pellet)")
    g.remove((SWRL_IRI, OWL.imports, TBOX_IRI))
    g.add((SWRL_IRI, OWL.imports, HAND_IRI))

    v_s = add_swrl_var(g, "s")
    v_c = add_swrl_var(g, "c")
    v_o = add_swrl_var(g, "o")
    add_swrl_rule(
        g,
        "OverloadedShelterRule",
        "Classifies any Shelter whose occupancy exceeds its capacity as OverloadedShelter (uses swrlb:greaterThan).",
        body_atoms=[
            add_swrl_class_atom(g, FA.Shelter, v_s),
            add_swrl_data_atom(g, FA.capacity, v_s, v_c),
            add_swrl_data_atom(g, FA.occupancy, v_s, v_o),
            add_swrl_builtin_atom(g, SWRLB.greaterThan, [v_o, v_c]),
        ],
        head_atoms=[add_swrl_class_atom(g, FA.OverloadedShelter, v_s)],
    )
    return g


def build_inconsistent_test() -> Graph:
    """Deliberately inconsistent ontology for Protégé Explain & HermiT inconsistency tests."""
    g = new_graph(INCON_IRI, "FloodAid-KR Deliberate Inconsistency Test (CP3)")

    # Violation 1: Disjoint classes (Shelter AND Hospital)
    bad_fac = RES["Facility/bad_shelter_hospital"]
    g.add((bad_fac, RDF.type, OWL.NamedIndividual))
    g.add((bad_fac, RDF.type, FA.Shelter))
    g.add((bad_fac, RDF.type, FA.Hospital))
    g.add((bad_fac, RDFS.label, Literal("Conflicting Shelter-Hospital Facility", lang="en")))

    # Violation 2: Functional datatype property (two distinct capacities)
    bad_veh = RES["Truck/bad_truck_two_capacities"]
    g.add((bad_veh, RDF.type, OWL.NamedIndividual))
    g.add((bad_veh, RDF.type, FA.Truck))
    g.add((bad_veh, FA.capacity, Literal(5000, datatype=XSD.integer)))
    g.add((bad_veh, FA.capacity, Literal(7500, datatype=XSD.integer)))
    g.add((bad_veh, RDFS.label, Literal("Truck with Two Conflicting Capacities", lang="en")))

    # Violation 3: Complement contradiction (OpenLink AND blockedBy a FloodEvent)
    ev_bad = RES["FloodEvent/ev_test_contradiction"]
    g.add((ev_bad, RDF.type, OWL.NamedIndividual))
    g.add((ev_bad, RDF.type, FA.FloodEvent))
    g.add((ev_bad, RDFS.label, Literal("Test Flood Event", lang="en")))

    bad_link = RES["Bridge/bad_open_and_blocked_bridge"]
    g.add((bad_link, RDF.type, OWL.NamedIndividual))
    g.add((bad_link, RDF.type, FA.Bridge))
    g.add((bad_link, RDF.type, FA.OpenLink))
    g.add((bad_link, FA.blockedBy, ev_bad))
    g.add((bad_link, RDFS.label, Literal("Contradictory Open-and-Blocked Bridge", lang="en")))

    return g


def write_protege_catalog():
    catalog_xml = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<catalog prefer="public" xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
    <uri name="http://example.org/floodaid/ontology" uri="floodaid-tbox.owl"/>
    <uri name="http://example.org/floodaid/handannotated" uri="floodaid-handannotated.owl"/>
</catalog>
"""
    Path("ontology/catalog-v001.xml").write_text(catalog_xml, encoding="utf-8")
    print("[OK] Wrote ontology/catalog-v001.xml")


def main():
    Path("ontology").mkdir(exist_ok=True)
    write_protege_catalog()

    g_hand = build_handannotated()
    p_hand = Path("ontology/floodaid-handannotated.owl")
    g_hand.serialize(destination=str(p_hand), format="xml")
    print(f"[OK] Wrote {p_hand} ({len(g_hand)} triples)")

    g_swrl = build_swrl_rules_onto()
    p_swrl = Path("ontology/floodaid-swrl-rules.owl")
    g_swrl.serialize(destination=str(p_swrl), format="xml")
    print(f"[OK] Wrote {p_swrl} ({len(g_swrl)} triples)")

    g_inc = build_inconsistent_test()
    p_inc = Path("ontology/floodaid-inconsistent-test.owl")
    g_inc.serialize(destination=str(p_inc), format="xml")
    print(f"[OK] Wrote {p_inc} ({len(g_inc)} triples)")


if __name__ == "__main__":
    main()
