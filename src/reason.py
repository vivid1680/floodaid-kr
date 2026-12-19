"""CP8 Step 1: Per-scenario OWL 2 Reasoning in Python (HermiT via owlready2 + SWRL
equivalents + owlrl fallback + SPARQL Closed-World comparison).

Saves results to results/python_reasoning_summary.json and results/python_reasoning_report.md.
"""
import json
import tempfile
from pathlib import Path
import owlready2
import owlrl
from rdflib import BNode, Dataset, Graph, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF

FA = Namespace("http://example.org/floodaid/ontology#")
TBOX_PATH = Path("ontology/floodaid-tbox.owl")
BASE_PATH = Path("rdf/floodaid-data.ttl")
SCEN_DIR = Path("rdf/scenarios")
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)


def _add_list(g: Graph, items: list) -> BNode:
    head = BNode()
    Collection(g, head, items)
    return head


def _build_scenario_owl_graph(sid: str) -> Graph:
    """Merge T-Box + base facts + scenario named graph + local OWA closure axioms."""
    g = Graph()
    g.parse(str(TBOX_PATH), format="xml")
    g.parse(str(BASE_PATH), format="turtle")

    ds = Dataset()
    ds.parse(str(SCEN_DIR / f"{sid}.trig"), format="trig")
    for s, p, o, _ in ds.quads((None, None, None, None)):
        g.add((s, p, o))

    # Add local closure axioms: for each Town/Village, hasRoadAccess only {incident links}
    # so HermiT can logically prove CutOffArea & SingleAccessArea under OWL's Open-World Assumption.
    all_links = sorted(
        {s for s in g.subjects(RDF.type, FA.Road)} | {s for s in g.subjects(RDF.type, FA.Bridge)},
        key=str,
    )
    if len(all_links) >= 2:
        ad = BNode()
        g.add((ad, RDF.type, OWL.AllDifferent))
        g.add((ad, OWL.distinctMembers, _add_list(g, all_links)))

    settlements = set(g.subjects(RDF.type, FA.Town)) | set(g.subjects(RDF.type, FA.Village))
    for area in settlements:
        incident = sorted(set(g.subjects(FA.connects, area)), key=str)
        if not incident:
            continue
        enum_cls = BNode()
        g.add((enum_cls, RDF.type, OWL.Class))
        g.add((enum_cls, OWL.oneOf, _add_list(g, incident)))
        restr = BNode()
        g.add((restr, RDF.type, OWL.Restriction))
        g.add((restr, OWL.onProperty, FA.hasRoadAccess))
        g.add((restr, OWL.allValuesFrom, enum_cls))
        g.add((area, RDF.type, restr))

    return g


def _sparql_cwa_cutoffs(g: Graph) -> list[str]:
    """Closed-world SPARQL NOT EXISTS check for cut-off areas."""
    q = """
    PREFIX fa: <http://example.org/floodaid/ontology#>
    SELECT DISTINCT ?area WHERE {
      ?area a ?cls .
      FILTER(?cls IN (fa:Town, fa:Village))
      ?link fa:connects ?area .
      ?link fa:blockedBy ?ev .
      FILTER NOT EXISTS {
        ?open fa:connects ?area .
        FILTER NOT EXISTS { ?open fa:blockedBy ?e2 . }
      }
    }
    """
    return sorted(str(r.area).split("/")[-1] for r in g.query(q))


def _swrl_python_rules(g: Graph, cutoff_slugs: set[str]) -> tuple[list[str], list[str]]:
    """Execute the two SWRL rules in Python (mirrors Protégé SWRLTab/Drools)."""
    # Rule 1: OverloadedShelter (occupancy > capacity)
    overloaded = set()
    for s in g.subjects(RDF.type, FA.Shelter):
        caps = [int(v) for v in g.objects(s, FA.capacity)]
        occs = [int(v) for v in g.objects(s, FA.occupancy)]
        if caps and occs and max(occs) > min(caps):
            overloaded.add(s)

    # Rule 2: NeedsAlternativeShelter (CutOffArea with nearestShelter in OverloadedShelter)
    needs_alt = set()
    for area in set(g.subjects(RDF.type, FA.Town)) | set(g.subjects(RDF.type, FA.Village)):
        slug = str(area).split("/")[-1]
        if slug in cutoff_slugs:
            for sh in g.objects(area, FA.nearestShelter):
                if sh in overloaded:
                    needs_alt.add(slug)

    return sorted(str(s).split("/")[-1] for s in overloaded), sorted(needs_alt)


def reason_scenario(sid: str) -> dict:
    g = _build_scenario_owl_graph(sid)
    sparql_cutoffs = _sparql_cwa_cutoffs(g)

    # Run owlrl fallback on a lightweight copy (only for S1 & S3 to keep runtime fast)
    owlrl_derived = None
    if sid in ("S1", "S3"):
        g_rl = Graph()
        g_rl.parse(str(BASE_PATH), format="turtle")
        ds = Dataset()
        ds.parse(str(SCEN_DIR / f"{sid}.trig"), format="trig")
        for s, p, o, _ in ds.quads((None, None, None, None)):
            g_rl.add((s, p, o))
        before = len(g_rl)
        owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_rl)
        owlrl_derived = len(g_rl) - before

    # Write temp RDF/XML and run HermiT via owlready2
    tmp = tempfile.NamedTemporaryFile(suffix=".owl", delete=False)
    tmp_path = Path(tmp.name)
    tmp.close()
    try:
        g.serialize(destination=str(tmp_path), format="xml")
        world = owlready2.World()
        onto = world.get_ontology(str(tmp_path)).load()
        try:
            with onto:
                owlready2.sync_reasoner(world, infer_property_values=True, debug=0)
        except owlready2.OwlReadyInconsistentOntologyError:
            return {
                "scenario": sid,
                "consistent": False,
                "error": "OwlReadyInconsistentOntologyError (detected by HermiT)",
                "sparql_cwa_cutoffs": sparql_cutoffs,
            }

        target_classes = [
            "BlockedLink", "CutOffArea", "SingleAccessArea",
            "HighPriorityArea", "PriorityCutOffArea", "IsolatedHospital",
        ]
        inferred = {}
        for cname in target_classes:
            cls = world[f"http://example.org/floodaid/ontology#{cname}"]
            members = sorted(
                ind.iri.split("/")[-1]
                for ind in cls.instances(world=world)
                if ind.iri.startswith("http://example.org/floodaid/resource/")
            ) if cls else []
            inferred[cname] = members

        overloaded, needs_alt = _swrl_python_rules(g, set(inferred["CutOffArea"]))
        inferred["OverloadedShelter_SWRL"] = overloaded
        inferred["NeedsAlternativeShelter_SWRL"] = needs_alt

        return {
            "scenario": sid,
            "consistent": True,
            "inferred": inferred,
            "sparql_cwa_cutoffs": sparql_cutoffs,
            "owa_cwa_match": inferred["CutOffArea"] == sparql_cutoffs,
            "owlrl_derived_triples": owlrl_derived,
        }
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def main():
    all_results = []
    md_lines = ["# FloodAid-KR Python Reasoning Summary (HermiT + SWRL + owlrl)\n"]
    for sid in ["S1", "S2", "S3", "S4", "S5", "S6"]:
        res = reason_scenario(sid)
        all_results.append(res)
        if not res["consistent"]:
            print(f"[{sid}] INCONSISTENT -> {res['error']}")
            md_lines.append(f"## Scenario {sid}: INCONSISTENT (Expected for S6)\n- {res['error']}\n")
        else:
            inf = res["inferred"]
            print(
                f"[{sid}] CONSISTENT | CutOff={inf['CutOffArea']} (CWA match={res['owa_cwa_match']}) "
                f"| IsolatedHosp={inf['IsolatedHospital']} | Overloaded={inf['OverloadedShelter_SWRL']} "
                f"| NeedsAlt={inf['NeedsAlternativeShelter_SWRL']} | HighPrio={len(inf['HighPriorityArea'])}"
            )
            md_lines.append(
                f"## Scenario {sid}: CONSISTENT (OWA == CWA: `{res['owa_cwa_match']}`)\n"
                f"- **BlockedLink ({len(inf['BlockedLink'])}):** {', '.join(inf['BlockedLink']) or 'None'}\n"
                f"- **CutOffArea ({len(inf['CutOffArea'])}):** {', '.join(inf['CutOffArea']) or 'None'}\n"
                f"- **HighPriorityArea ({len(inf['HighPriorityArea'])}):** {', '.join(inf['HighPriorityArea']) or 'None'}\n"
                f"- **PriorityCutOffArea ({len(inf['PriorityCutOffArea'])}):** {', '.join(inf['PriorityCutOffArea']) or 'None'}\n"
                f"- **IsolatedHospital ({len(inf['IsolatedHospital'])}):** {', '.join(inf['IsolatedHospital']) or 'None'}\n"
                f"- **OverloadedShelter (SWRL):** {', '.join(inf['OverloadedShelter_SWRL']) or 'None'}\n"
                f"- **NeedsAlternativeShelter (SWRL):** {', '.join(inf['NeedsAlternativeShelter_SWRL']) or 'None'}\n"
            )

    (RESULTS_DIR / "python_reasoning_summary.json").write_text(json.dumps(all_results, indent=2), encoding="utf-8")
    (RESULTS_DIR / "python_reasoning_report.md").write_text("\n".join(md_lines), encoding="utf-8")
    print("[OK] Saved results/python_reasoning_summary.json & results/python_reasoning_report.md")


if __name__ == "__main__":
    main()
