"""CP5: Validate base graph + each scenario S1..S6 against shapes/floodaid-shapes.ttl
using pySHACL. S1-S5 must conform (True); S6 must fail on purpose (False).
"""
from pathlib import Path
from rdflib import Dataset, Graph
from pyshacl import validate

BASE_PATH = Path("rdf/floodaid-data.ttl")
SHAPES_PATH = Path("shapes/floodaid-shapes.ttl")
SCEN_DIR = Path("rdf/scenarios")
RESULTS_DIR = Path("results")


def validate_scenario(sid: str) -> tuple[bool, str]:
    data_g = Graph()
    data_g.parse(str(BASE_PATH), format="turtle")

    ds = Dataset()
    ds.parse(str(SCEN_DIR / f"{sid}.trig"), format="trig")
    for s, p, o, _ in ds.quads((None, None, None, None)):
        data_g.add((s, p, o))

    shapes_g = Graph()
    shapes_g.parse(str(SHAPES_PATH), format="turtle")

    conforms, _, report_text = validate(
        data_graph=data_g,
        shacl_graph=shapes_g,
        inference="none",
        abort_on_first=False,
    )
    return bool(conforms), str(report_text)


def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    lines = ["# FloodAid-KR pySHACL Validation Summary\n"]
    for sid in ["S1", "S2", "S3", "S4", "S5", "S6"]:
        conforms, report = validate_scenario(sid)
        status = "PASS (Conforms)" if conforms else "FAIL (Violations Detected)"
        print(f"[{sid}] {status}")
        lines.append(f"## Scenario {sid}: {status}\n```\n{report.strip()}\n```\n")
    out = RESULTS_DIR / "shacl_validation_report.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"[OK] Saved {out}")


if __name__ == "__main__":
    main()
