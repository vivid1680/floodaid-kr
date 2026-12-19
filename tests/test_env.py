"""Environment sanity check for FloodAid-KR (CP0)."""
import owlready2
import rdflib
import pyshacl
import owlrl
import networkx
import pandas
import SPARQLWrapper


def test_hermit_reasoner():
    onto = owlready2.get_ontology("http://example.org/test-env.owl")
    with onto:
        class Place(owlready2.Thing):
            pass

        class Village(Place):
            pass

        v = Village("test_village")

    owlready2.sync_reasoner(onto, infer_property_values=True)
    assert Village in v.is_a
    assert Place in v.INDIRECT_is_a
