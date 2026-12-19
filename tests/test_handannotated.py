"""CP3 verification tests for floodaid-handannotated.owl & floodaid-inconsistent-test.owl.

Verifies with HermiT (owlready2):
1. All expected OWL 2 inferences fire on the 21 hand-annotated individuals:
   - BlockedLink, CutOffArea, SingleAccessArea, WellConnectedArea, AccessibleArea,
     HighPriorityArea, PriorityCutOffArea, IsolatedHospital, Settlement, ReliefFacility
   - Transitive partOf chain (pabbi -> pabbi_uc -> nowshera)
   - Inverse properties (connects -> hasRoadAccess, assignedTo -> servedBy)
2. Deliberate inconsistency ontology raises OwlReadyInconsistentOntologyError.
"""
from pathlib import Path
import pytest
import owlready2

ONTO_DIR = Path("ontology").resolve()
TBOX_PATH = ONTO_DIR / "floodaid-tbox.owl"
HAND_PATH = ONTO_DIR / "floodaid-handannotated.owl"
INCON_PATH = ONTO_DIR / "floodaid-inconsistent-test.owl"


def _load_with_local_tbox(owl_path: Path):
    world = owlready2.World()
    # Preload local T-Box under its canonical IRI so owl:imports resolves offline
    tbox = world.get_ontology("http://example.org/floodaid/ontology")
    with open(TBOX_PATH, "rb") as f:
        tbox.load(fileobj=f)
    onto = world.get_ontology(str(owl_path)).load()
    return world, tbox, onto


def test_handannotated_hermit_inferences():
    world, tbox, onto = _load_with_local_tbox(HAND_PATH)
    with onto:
        owlready2.sync_reasoner(world, infer_property_values=True)

    assert list(world.inconsistent_classes()) == []

    def types_of(iri: str) -> set[str]:
        ind = world[iri]
        assert ind is not None, f"Individual not found: {iri}"
        return {c.name for c in ind.INDIRECT_is_a if hasattr(c, "name")}

    pabbi_types = types_of("http://example.org/floodaid/resource/Town/pabbi")
    assert {"Town", "Settlement", "CutOffArea", "SingleAccessArea", "HighPriorityArea", "PriorityCutOffArea"}.issubset(pabbi_types), pabbi_types

    pir_sabaq_types = types_of("http://example.org/floodaid/resource/Village/pir_sabaq")
    assert {"Village", "Settlement", "CutOffArea", "WellConnectedArea", "HighPriorityArea", "PriorityCutOffArea"}.issubset(pir_sabaq_types), pir_sabaq_types

    jehangira_types = types_of("http://example.org/floodaid/resource/Town/jehangira")
    assert {"Town", "Settlement", "AccessibleArea", "WellConnectedArea"}.issubset(jehangira_types), jehangira_types
    assert "CutOffArea" not in jehangira_types

    bridge_types = types_of("http://example.org/floodaid/resource/Bridge/bridge_kabul_pabbi")
    assert "BlockedLink" in bridge_types, bridge_types

    hosp_types = types_of("http://example.org/floodaid/resource/Hospital/pabbi_satellite_hospital")
    assert {"Hospital", "ReliefFacility", "IsolatedHospital"}.issubset(hosp_types), hosp_types

    # Transitive partOf chain: pabbi -> pabbi_uc -> nowshera
    pabbi = world["http://example.org/floodaid/resource/Town/pabbi"]
    nowshera = world["http://example.org/floodaid/resource/District/nowshera"]
    assert nowshera in pabbi.partOf, f"Expected transitive partOf Nowshera, got {pabbi.partOf}"

    # Inverse property: bridge_kabul_pabbi connects pabbi => pabbi hasRoadAccess bridge_kabul_pabbi
    kabul_bridge = world["http://example.org/floodaid/resource/Bridge/bridge_kabul_pabbi"]
    assert kabul_bridge in pabbi.hasRoadAccess

    # Inverse property: team_alpha assignedTo jehangira => jehangira servedBy team_alpha
    jehangira = world["http://example.org/floodaid/resource/Town/jehangira"]
    team_alpha = world["http://example.org/floodaid/resource/RescueTeam/team_alpha"]
    assert team_alpha in jehangira.servedBy


def test_inconsistent_ontology_detected():
    world, _, onto = _load_with_local_tbox(INCON_PATH)
    with pytest.raises(owlready2.OwlReadyInconsistentOntologyError):
        with onto:
            owlready2.sync_reasoner(world, infer_property_values=True)
