"""CP5 pytest suite: verifies RDF conversion, full OWL file, and pySHACL validation."""
from pathlib import Path
from rdflib import Graph
from src.validate import validate_scenario


def test_rdf_files_exist_and_parse():
    base = Graph().parse("rdf/floodaid-data.ttl", format="turtle")
    assert len(base) >= 900, f"Expected >=900 base triples, got {len(base)}"

    full = Graph().parse("ontology/floodaid-full.owl", format="xml")
    assert len(full) >= 1800, f"Expected >=1800 full OWL triples, got {len(full)}"

    for sid in ["S1", "S2", "S3", "S4", "S5", "S6"]:
        assert Path(f"rdf/scenarios/{sid}.trig").exists()


def test_shacl_s1_to_s5_pass():
    for sid in ["S1", "S2", "S3", "S4", "S5"]:
        conforms, report = validate_scenario(sid)
        assert conforms, f"Scenario {sid} unexpectedly failed SHACL:\n{report}"


def test_shacl_s6_fails_on_purpose():
    conforms, report = validate_scenario("S6")
    assert not conforms, "Scenario S6 must fail SHACL validation on purpose!"
    assert "non-negative integer fa:population" in report
    assert "Hospital" in report
    assert "connect exactly 2 Areas" in report
