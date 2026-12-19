"""CP4 data validation tests for data/clean/*.csv and data/synthetic/*.csv."""
from pathlib import Path
import networkx as nx
import pandas as pd

CLEAN = Path("data/clean")
SYN = Path("data/synthetic")


def test_clean_csvs_valid_and_real():
    areas = pd.read_csv(CLEAN / "areas.csv")
    links = pd.read_csv(CLEAN / "transport_links.csv")
    facs = pd.read_csv(CLEAN / "facilities.csv")
    rivers = pd.read_csv(CLEAN / "rivers.csv")
    floods = pd.read_csv(CLEAN / "historical_floods.csv")

    assert len(areas) >= 25
    assert len(links) >= 50
    assert len(facs) >= 12
    assert (areas["population"] > 0).all(), "Every area must have positive population"
    assert (areas["is_synthetic"] == False).all()
    assert (links["is_synthetic"] == False).all()
    assert (facs["is_synthetic"] == False).all()
    assert (rivers["is_synthetic"] == False).all()
    assert (floods["is_synthetic"] == False).all()

    # All coordinates strictly inside Nowshera District KP bounding box (except Province center)
    local_areas = areas[areas["class"] != "Province"]
    assert ((local_areas["lat"] >= 33.75) & (local_areas["lat"] <= 34.15)).all()
    assert ((local_areas["lon"] >= 71.68) & (local_areas["lon"] <= 72.32)).all()


def test_road_graph_connected_in_s1():
    areas = pd.read_csv(CLEAN / "areas.csv")
    links = pd.read_csv(CLEAN / "transport_links.csv")
    blockages = pd.read_csv(SYN / "scenario_blockages.csv")

    settlements = set(areas[areas["class"].isin(["Town", "Village"])]["id"])
    blocked_s1 = set(blockages[blockages["scenario_id"] == "S1"]["link_id"])

    G = nx.Graph()
    G.add_nodes_from(settlements)
    for _, row in links.iterrows():
        if row["id"] not in blocked_s1:
            G.add_edge(row["area_a"], row["area_b"])

    assert nx.is_connected(G), f"Road graph not connected in S1! Components: {list(nx.connected_components(G))}"


def test_s3_creates_real_cutoff_areas():
    links = pd.read_csv(CLEAN / "transport_links.csv")
    blockages = pd.read_csv(SYN / "scenario_blockages.csv")
    blocked_s3 = set(blockages[blockages["scenario_id"] == "S3"]["link_id"])

    # Pir Sabaq, Kheshgi, and Nowshera Kalan must have ALL their links blocked in S3
    for area in ["pir_sabaq", "kheshgi", "nowshera_kalan"]:
        incident = links[(links["area_a"] == area) | (links["area_b"] == area)]["id"].tolist()
        assert len(incident) > 0
        assert all(lid in blocked_s3 for lid in incident), f"{area} still has open links in S3"


def test_synthetic_rows_flagged_and_ratio_real_dominant():
    syn_files = [
        "vehicles.csv", "teams.csv", "supplies.csv", "shelter_status.csv",
        "vulnerable_groups.csv", "scenarios.csv", "scenario_blockages.csv",
    ]
    for fn in syn_files:
        df = pd.read_csv(SYN / fn)
        assert (df["is_synthetic"] == True).all(), f"{fn} has unflagged synthetic rows"

    # Real entities (areas + links + facilities + rivers + historical_floods) vs synthetic entities (vehicles + teams + supplies + vuln)
    real_entities = (
        len(pd.read_csv(CLEAN / "areas.csv"))
        + len(pd.read_csv(CLEAN / "transport_links.csv"))
        + len(pd.read_csv(CLEAN / "facilities.csv"))
        + len(pd.read_csv(CLEAN / "rivers.csv"))
        + len(pd.read_csv(CLEAN / "historical_floods.csv"))
    )
    syn_entities = (
        len(pd.read_csv(SYN / "vehicles.csv"))
        + len(pd.read_csv(SYN / "teams.csv"))
        + len(pd.read_csv(SYN / "supplies.csv"))
        + len(pd.read_csv(SYN / "vulnerable_groups.csv"))
    )
    real_pct = real_entities / (real_entities + syn_entities)
    assert real_pct >= 0.70, f"Expected >=70% real entities, got {real_pct:.1%}"
