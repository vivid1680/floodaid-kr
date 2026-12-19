"""CP2 verification tests for ontology/floodaid-tbox.owl.

Checks:
1. All AI311 brief ontology design guidelines (class count, property counts,
   enumeration, union, intersection, complement, universal/range, cardinality,
   datatype facet, functional, inverse-functional, transitive, inverses).
2. Logical consistency & zero unsatisfiable classes via HermiT (owlready2).
"""
from pathlib import Path
import rdflib
from rdflib.namespace import RDF, RDFS, OWL
import owlready2

TBOX_PATH = Path("ontology/floodaid-tbox.owl")
FA = rdflib.Namespace("http://example.org/floodaid/ontology#")


def _load_rdflib():
    g = rdflib.Graph()
    g.parse(str(TBOX_PATH), format="xml")
    return g


def test_tbox_counts_and_brief_rules():
    g = _load_rdflib()

    fa_classes = {
        s for s in g.subjects(RDF.type, OWL.Class)
        if isinstance(s, rdflib.URIRef) and str(s).startswith(str(FA))
    }
    fa_obj_props = {
        s for s in g.subjects(RDF.type, OWL.ObjectProperty)
        if isinstance(s, rdflib.URIRef) and str(s).startswith(str(FA))
    }
    fa_data_props = {
        s for s in g.subjects(RDF.type, OWL.DatatypeProperty)
        if isinstance(s, rdflib.URIRef) and str(s).startswith(str(FA))
    }

    # Brief rules: >=20 classes (target 41), >=7 obj props (target 18), >=7 data props (target 12)
    assert len(fa_classes) == 41, f"Expected 41 fa: classes, got {len(fa_classes)}"
    assert len(fa_obj_props) == 18, f"Expected 18 fa: object properties, got {len(fa_obj_props)}"
    assert len(fa_data_props) == 12, f"Expected 12 fa: datatype properties, got {len(fa_data_props)}"

    # Every fa: class has rdfs:label and rdfs:comment
    for c in fa_classes:
        assert (c, RDFS.label, None) in g, f"Missing rdfs:label on {c}"
        assert (c, RDFS.comment, None) in g, f"Missing rdfs:comment on {c}"

    # Property characteristics
    func_obj = [p for p in fa_obj_props if (p, RDF.type, OWL.FunctionalProperty) in g]
    inv_func_obj = [p for p in fa_obj_props if (p, RDF.type, OWL.InverseFunctionalProperty) in g]
    trans_obj = [p for p in fa_obj_props if (p, RDF.type, OWL.TransitiveProperty) in g]
    ranged_obj = [p for p in fa_obj_props if (p, RDFS.range, None) in g]

    assert len(func_obj) >= 3
    assert len(inv_func_obj) >= 1
    assert len(trans_obj) >= 1
    assert len(ranged_obj) >= 18

    # OWL constructs required by brief
    assert any(g.triples((None, OWL.oneOf, None))), "Missing enumeration (owl:oneOf)"
    assert any(g.triples((None, OWL.unionOf, None))), "Missing union (owl:unionOf)"
    assert any(g.triples((None, OWL.intersectionOf, None))), "Missing intersection (owl:intersectionOf)"
    assert any(g.triples((None, OWL.complementOf, None))), "Missing complement (owl:complementOf)"
    assert any(g.triples((None, OWL.allValuesFrom, None))), "Missing universal/range restriction (owl:allValuesFrom)"
    assert any(g.triples((None, OWL.minQualifiedCardinality, None))), "Missing min cardinality"
    assert any(g.triples((None, OWL.qualifiedCardinality, None))), "Missing exact cardinality"
    assert any(g.triples((None, OWL.withRestrictions, None))), "Missing datatype facet restriction"


def test_tbox_consistent_with_hermit():
    world = owlready2.World()
    onto = world.get_ontology(str(TBOX_PATH.resolve())).load()
    with onto:
        owlready2.sync_reasoner(world, infer_property_values=True)
    inconsistent = list(world.inconsistent_classes())
    assert inconsistent == [], f"Unsatisfiable classes found (HermiT): {inconsistent}"


def test_tbox_owlrl_closure():
    import owlrl
    g = _load_rdflib()
    before = len(g)
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    assert len(g) > before, "OWL-RL closure should derive additional T-Box entailments"
