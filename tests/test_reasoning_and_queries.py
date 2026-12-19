"""CP8 pytest suite: hand-checked reasoning assertions for S1, S3, S6 & SPARQL engine checks."""
from pathlib import Path
from src.reason import reason_scenario
from src.run_queries import load_local_dataset, query_rdflib


def test_reason_s1_mild():
    r = reason_scenario("S1")
    assert r["consistent"] is True
    assert r["owa_cwa_match"] is True
    assert r["inferred"]["CutOffArea"] == []
    assert r["inferred"]["IsolatedHospital"] == []
    assert r["inferred"]["OverloadedShelter_SWRL"] == []
    assert r["owlrl_derived_triples"] > 0


def test_reason_s3_severe():
    r = reason_scenario("S3")
    assert r["consistent"] is True
    assert r["owa_cwa_match"] is True
    assert set(r["inferred"]["CutOffArea"]) == {"kheshgi", "nowshera_kalan", "pir_sabaq"}
    assert r["inferred"]["IsolatedHospital"] == ["hosp_dhq_nowshera"]
    assert set(r["inferred"]["OverloadedShelter_SWRL"]) == {
        "shelter_gghs_nowshera_kalan", "shelter_ghs_pabbi", "shelter_ghs_pir_sabaq"
    }
    assert set(r["inferred"]["NeedsAlternativeShelter_SWRL"]) == {"kheshgi", "nowshera_kalan", "pir_sabaq"}
    assert "nowshera_kalan" in r["inferred"]["PriorityCutOffArea"]
    assert "pir_sabaq" in r["inferred"]["PriorityCutOffArea"]


def test_reason_s6_inconsistent():
    r = reason_scenario("S6")
    assert r["consistent"] is False
    assert "OwlReadyInconsistentOntologyError" in r["error"]


def test_rdflib_local_cqs():
    ds = load_local_dataset()
    cq1 = Path("queries/cq01.rq").read_text(encoding="utf-8")
    cq8 = Path("queries/cq08.rq").read_text(encoding="utf-8")
    cq9 = Path("queries/cq09.rq").read_text(encoding="utf-8")
    assert query_rdflib(ds, cq1, False, False) == 3
    assert query_rdflib(ds, cq8, False, False) == 12
    assert query_rdflib(ds, cq9, False, True) is True
