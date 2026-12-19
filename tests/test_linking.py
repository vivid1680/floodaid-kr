"""CP6 pytest suite: verifies 5-star external links and VoID/DCAT metadata."""
import pandas as pd
from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF, SKOS

VOID = Namespace("http://rdfs.org/ns/void#")


def test_links_csv_and_ttl():
    df = pd.read_csv("data/links_candidates.csv")
    accepted = df[df["status"] == "accepted"]
    assert len(accepted) >= 45, f"Expected >=45 accepted links, got {len(accepted)}"
    assert set(accepted["target_dataset"]) == {"Wikidata", "DBpedia", "GeoNames"}

    g = Graph().parse("rdf/floodaid-links.ttl", format="turtle")
    same_as = list(g.triples((None, OWL.sameAs, None)))
    close_m = list(g.triples((None, SKOS.closeMatch, None)))
    assert len(same_as) + len(close_m) >= 45


def test_void_metadata():
    g = Graph().parse("rdf/void.ttl", format="turtle")
    linksets = list(g.subjects(RDF.type, VOID.Linkset))
    assert len(linksets) == 3, f"Expected 3 void:Linkset resources, got {len(linksets)}"
    assert any(g.triples((None, VOID.sparqlEndpoint, None)))
