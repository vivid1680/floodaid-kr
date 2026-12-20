"""CP9 (Bonus): FloodAid-KR Knowledge-Graph & Reasoning Explorer (Streamlit + GraphDB SPARQL).

All live data is queried from the local GraphDB SPARQL endpoint
(http://localhost:7200/repositories/floodaid).
Run outside the sandbox:
    .\.venv\Scripts\streamlit.exe run app\app.py
"""
import json
import math
from pathlib import Path
import folium
import networkx as nx
import pandas as pd
import requests
import streamlit as st
from streamlit_folium import st_folium

ENDPOINT = "http://localhost:7200/repositories/floodaid"
CACHE_DIR = Path("results/graphdb_cqs")
REASONING_JSON = Path("results/python_reasoning_summary.json")

PREFIXES = """
PREFIX fa:    <http://example.org/floodaid/ontology#>
PREFIX res:   <http://example.org/floodaid/resource/>
PREFIX gscen: <http://example.org/floodaid/graph/scenario/>
PREFIX rdfs:  <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dct:   <http://purl.org/dc/terms/>
PREFIX owl:   <http://www.w3.org/2002/07/owl#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
PREFIX wgs84: <http://www.w3.org/2003/01/geo/wgs84_pos#>
"""

st.set_page_config(page_title="FloodAid-KR | Knowledge Graph Explorer", layout="wide")


@st.cache_data(ttl=30)
def sparql_select(query: str) -> pd.DataFrame:
    r = requests.post(
        ENDPOINT,
        data={"query": PREFIXES + query},
        headers={"Accept": "application/sparql-results+json", "Content-Type": "application/x-www-form-urlencoded"},
        timeout=25,
    )
    r.raise_for_status()
    data = r.json()
    cols = data.get("head", {}).get("vars", [])
    rows = [
        {c: b.get(c, {}).get("value", "") for c in cols}
        for b in data.get("results", {}).get("bindings", [])
    ]
    return pd.DataFrame(rows, columns=cols)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def load_scenario_areas(sid: str) -> pd.DataFrame:
    q = f"""
    SELECT DISTINCT ?area ?label ?cls ?pop ?lat ?lon ?depth ?urgency ?vuln ?isCutOff ?source ?isSyn
    WHERE {{
      ?area a ?cls ; rdfs:label ?label ; fa:population ?pop ;
            wgs84:lat ?lat ; wgs84:long ?lon ; dct:source ?source ; fa:isSynthetic ?isSyn .
      FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))
      FILTER(?cls IN (fa:Town, fa:Village) && LANG(?label) = "en")
      GRAPH gscen:{sid} {{
        ?area fa:urgencyScore ?urgency .
        ?obs a fa:FloodObservation ; fa:observationOf ?area ; fa:floodLevel ?depth .
      }}
      OPTIONAL {{
        ?area fa:hasVulnerableGroup ?vg .
        ?vg fa:vulnerableCount ?vuln .
      }}
      BIND(IF(NOT EXISTS {{
        ?l fa:connects ?area .
        FILTER NOT EXISTS {{ GRAPH gscen:{sid} {{ ?l fa:blockedBy ?e . }} }}
      }}, "Yes", "No") AS ?isCutOff)
    }}
    ORDER BY DESC(?urgency)
    """
    df = sparql_select(q)
    for col in ["pop", "lat", "lon", "depth", "urgency"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["vuln"] = pd.to_numeric(df["vuln"], errors="coerce").fillna(0).astype(int)
    df["slug"] = df["area"].str.split("/").str[-1]
    return df


def load_scenario_links(sid: str) -> pd.DataFrame:
    q = f"""
    SELECT DISTINCT ?link ?label ?lcls ?a ?b ?tt ?len ?blocked
    WHERE {{
      ?link a ?lcls ; rdfs:label ?label ; fa:connects ?a ; fa:connects ?b ;
            fa:travelTime ?tt ; fa:lengthKm ?len .
      FILTER(?lcls IN (fa:Road, fa:Bridge))
      FILTER(STRSTARTS(STR(?a), "http://example.org/floodaid/resource/"))
      FILTER(STRSTARTS(STR(?b), "http://example.org/floodaid/resource/"))
      FILTER(STR(?a) < STR(?b))
      BIND(IF(EXISTS {{ GRAPH gscen:{sid} {{ ?link fa:blockedBy ?ev . }} }}, "Yes", "No") AS ?blocked)
    }}
    """
    df = sparql_select(q)
    df["tt"] = pd.to_numeric(df["tt"], errors="coerce")
    df["len"] = pd.to_numeric(df["len"], errors="coerce")
    df["a_slug"] = df["a"].str.split("/").str[-1]
    df["b_slug"] = df["b"].str.split("/").str[-1]
    return df


def load_facilities(sid: str) -> pd.DataFrame:
    q = f"""
    SELECT DISTINCT ?fac ?label ?fcls ?areaLabel ?lat ?lon ?cap ?occ
    WHERE {{
      ?fac a ?fcls ; rdfs:label ?label ; fa:locatedIn ?area ;
           wgs84:lat ?lat ; wgs84:long ?lon .
      ?area rdfs:label ?areaLabel .
      FILTER(?fcls IN (fa:Hospital, fa:Shelter, fa:Depot))
      FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/") && LANG(?areaLabel) = "en")
      OPTIONAL {{ ?fac fa:capacity ?cap . }}
      OPTIONAL {{ GRAPH gscen:{sid} {{ ?fac fa:occupancy ?occ . }} }}
    }}
    """
    df = sparql_select(q)
    df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
    df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
    df["fclass"] = df["fcls"].str.split("#").str[-1]
    return df


# =============================================================================
# SIDEBAR & HEADER
# =============================================================================
st.title("FloodAid-KR: Ontology-Driven Flood Relief Knowledge Graph")
st.caption("AI311 KRR Semester Project (GIKI) — Live GraphDB SPARQL Backend (`http://localhost:7200/repositories/floodaid`)")

with st.sidebar:
    st.header("Scenario Control")
    scenario = st.selectbox(
        "Select Named-Graph Flood Scenario",
        ["S3", "S1", "S2", "S4", "S5"],
        format_func=lambda s: {
            "S1": "S1 — Mild Monsoon Rise",
            "S2": "S2 — Moderate Kabul Flood",
            "S3": "S3 — Severe 2022-Scale Flood (Cut-Offs)",
            "S4": "S4 — Critical Bridge Failure",
            "S5": "S5 — Severe + Scarce Resources",
        }[s],
    )
    page = st.radio(
        "Navigation",
        [
            "1. Scenario Map (SPARQL + Geo)",
            "2. Reasoning & Priority Explorer",
            "3. Open-Road Route Planner (A*)",
            "4. SPARQL Resource & Depot Matcher",
            "5. 5-Star Linked Data (Federated)",
        ],
    )
    st.divider()
    try:
        sz = requests.get(f"{ENDPOINT}/size", timeout=4).text.strip()
        st.success(f"GraphDB Connected ({sz} statements)")
    except Exception as exc:
        st.error(f"GraphDB unreachable at {ENDPOINT}: {exc}")
        st.stop()

areas_df = load_scenario_areas(scenario)
links_df = load_scenario_links(scenario)
facs_df = load_facilities(scenario)

# =============================================================================
# PAGE 1: SCENARIO MAP
# =============================================================================
if page.startswith("1."):
    st.subheader(f"Scenario {scenario}: Interactive Knowledge-Graph Map (Nowshera District)")
    c1, c2, c3, c4 = st.columns(4)
    cutoffs = areas_df[areas_df["isCutOff"] == "Yes"]
    c1.metric("Settlements Monitored", len(areas_df))
    c2.metric("Cut-Off Areas (Inferred)", len(cutoffs))
    c3.metric("Blocked Links", int((links_df["blocked"] == "Yes").sum()))
    c4.metric("Cut-Off Population", f"{int(cutoffs['pop'].sum()):,}")

    m = folium.Map(location=[33.99, 71.97], zoom_start=11, tiles="OpenStreetMap")
    coord_map = {r["slug"]: (r["lat"], r["lon"]) for _, r in areas_df.iterrows()}

    # Draw road & bridge links
    for _, lnk in links_df.iterrows():
        if lnk["a_slug"] in coord_map and lnk["b_slug"] in coord_map:
            is_blk = lnk["blocked"] == "Yes"
            folium.PolyLine(
                [coord_map[lnk["a_slug"]], coord_map[lnk["b_slug"]]],
                color="#D62828" if is_blk else "#2B5B84",
                weight=3.5 if is_blk else 2,
                dash_array="6,6" if is_blk else None,
                tooltip=f"{lnk['label']} ({'BLOCKED' if is_blk else 'OPEN'}, {lnk['tt']} min)",
            ).add_to(m)

    # Draw settlements colored by urgency & cut-off status
    for _, row in areas_df.iterrows():
        color = "#D62828" if row["isCutOff"] == "Yes" else ("#F77F00" if row["urgency"] >= 0.60 else "#2A9D8F")
        popup = (
            f"<b>{row['label']}</b><br>"
            f"Population: {int(row['pop']):,}<br>"
            f"Flood Depth: {row['depth']:.2f} m<br>"
            f"Urgency Score: <b>{row['urgency']:.3f}</b><br>"
            f"Cut-Off: <b>{row['isCutOff']}</b>"
        )
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=9 if row["isCutOff"] == "Yes" else 6,
            color=color,
            fill=True,
            fill_opacity=0.85,
            popup=folium.Popup(popup, max_width=240),
            tooltip=f"{row['label']} (urgency {row['urgency']:.2f})",
        ).add_to(m)

    # Draw Hospitals, Shelters, Depots
    icon_map = {"Hospital": ("red", "plus"), "Shelter": ("blue", "home"), "Depot": ("green", "truck")}
    for _, fac in facs_df.iterrows():
        col, ico = icon_map.get(fac["fclass"], ("gray", "info-sign"))
        extra = f"<br>Occupancy: {fac['occ']} / {fac['cap']}" if fac["fclass"] == "Shelter" and fac["cap"] else ""
        folium.Marker(
            location=[fac["lat"], fac["lon"]],
            icon=folium.Icon(color=col, icon=ico, prefix="fa"),
            tooltip=f"[{fac['fclass']}] {fac['label']}",
            popup=folium.Popup(f"<b>{fac['label']}</b> ({fac['fclass']})<br>Area: {fac['areaLabel']}{extra}", max_width=240),
        ).add_to(m)

    st_folium(m, width=1150, height=540, returned_objects=[])
    st.caption("Red circles = Cut-Off Areas | Orange = High Priority (≥0.60) | Green = Accessible | Dashed red lines = Blocked Roads/Bridges")

# =============================================================================
# PAGE 2: REASONING & PRIORITY EXPLORER
# =============================================================================
elif page.startswith("2."):
    st.subheader(f"Scenario {scenario}: OWL 2 + SWRL Inferences & Urgency Explanations")

    if REASONING_JSON.exists():
        rdata = {x["scenario"]: x for x in json.loads(REASONING_JSON.read_text(encoding="utf-8"))}
        sinfo = rdata.get(scenario, {})
        if sinfo.get("consistent"):
            inf = sinfo["inferred"]
            c1, c2, c3, c4 = st.columns(4)
            c1.info(f"**CutOffArea (HermiT)**\n\n{', '.join(inf['CutOffArea']) or 'None'}")
            c2.error(f"**IsolatedHospital (OWL)**\n\n{', '.join(inf['IsolatedHospital']) or 'None'}")
            c3.warning(f"**OverloadedShelter (SWRL)**\n\n{', '.join(inf['OverloadedShelter_SWRL']) or 'None'}")
            c4.warning(f"**NeedsAlternativeShelter (SWRL)**\n\n{', '.join(inf['NeedsAlternativeShelter_SWRL']) or 'None'}")

    st.markdown("### Top-10 Priority Areas with Transparent \"Why\" Explanations (CQ3)")
    top10 = areas_df.head(10).copy()
    top10["Why Ranked Here"] = top10.apply(
        lambda r: (
            f"Pop {int(r['pop']):,} + Depth {r['depth']:.2f}m"
            + (f" + {r['vuln']:,} vulnerable" if r["vuln"] > 0 else "")
            + (" + ALL LINKS BLOCKED (CutOffArea)" if r["isCutOff"] == "Yes" else "")
        ),
        axis=1,
    )
    st.dataframe(
        top10[["label", "urgency", "isCutOff", "depth", "pop", "vuln", "Why Ranked Here", "source"]],
        use_container_width=True,
        hide_index=True,
    )

# =============================================================================
# PAGE 3: OPEN-ROAD ROUTE PLANNER (SPARQL + A*)
# =============================================================================
elif page.startswith("3."):
    st.subheader(f"Scenario {scenario}: Open-Road Route Planner (GraphDB SPARQL + A*)")
    st.markdown("Routes are computed strictly over **non-blocked links** fetched live from GraphDB (`CQ9`).")

    open_links = links_df[links_df["blocked"] == "No"]
    G = nx.Graph()
    coord_map = {r["slug"]: (r["lat"], r["lon"]) for _, r in areas_df.iterrows()}
    label_map = {r["slug"]: r["label"] for _, r in areas_df.iterrows()}
    for _, r in open_links.iterrows():
        G.add_edge(r["a_slug"], r["b_slug"], weight=float(r["tt"]), length=float(r["len"]), label=r["label"])

    col1, col2 = st.columns(2)
    origin = col1.selectbox("Origin Depot Area", ["nowshera_city", "pabbi", "jehangira"], format_func=lambda s: f"Depot @ {label_map.get(s, s)}")
    target = col2.selectbox("Target Settlement", sorted(label_map.keys()), index=0, format_func=lambda s: label_map[s])

    def heuristic(u, v):
        d = haversine_km(coord_map[u][0], coord_map[u][1], coord_map[v][0], coord_map[v][1])
        return (d / 65.0) * 60.0  # admissible: straight-line distance / max speed

    if origin == target:
        st.info("Origin and target are the same area (0.0 min).")
    elif origin in G and target in G and nx.has_path(G, origin, target):
        path = nx.astar_path(G, origin, target, heuristic=heuristic, weight="weight")
        total_min = sum(G[path[i]][path[i + 1]]["weight"] for i in range(len(path) - 1))
        total_km = sum(G[path[i]][path[i + 1]]["length"] for i in range(len(path) - 1))
        st.success(f"**Open Route Found:** {' → '.join(label_map[n] for n in path)}  |  **{total_min:.1f} min** ({total_km:.1f} km)")
        hops = [
            {
                "Step": i + 1,
                "From": label_map[path[i]],
                "To": label_map[path[i + 1]],
                "Road / Bridge": G[path[i]][path[i + 1]]["label"],
                "Length (km)": G[path[i]][path[i + 1]]["length"],
                "Travel Time (min)": G[path[i]][path[i + 1]]["weight"],
            }
            for i in range(len(path) - 1)
        ]
        st.dataframe(pd.DataFrame(hops), use_container_width=True, hide_index=True)
    else:
        st.error(
            f"**No Open Road Route Available** from {label_map[origin]} to **{label_map[target]}** in Scenario {scenario}! "
            "Target is isolated (`CutOffArea`) — deploy **Rescue Boat** or helicopter."
        )

# =============================================================================
# PAGE 4: SPARQL RESOURCE & DEPOT MATCHER (CQ5 + CQ7)
# =============================================================================
elif page.startswith("4."):
    st.subheader("SPARQL Resource, Depot & Unserved-Area Matcher (CQ5 & CQ7)")
    min_stock = st.slider("Minimum Depot Stock Quantity", 100, 2000, 500, step=100)
    min_range = st.slider("Minimum Vehicle Fuel Range (km)", 50, 400, 200, step=25)

    q_cq5 = f"""
    SELECT ?depotLabel ?supplyLabel ?stockQuantity ?vehicleLabel ?fuelRange ?capacity
    WHERE {{
      ?supply a fa:SupplyItem ; rdfs:label ?supplyLabel ; fa:storedAt ?depot ; fa:stockQuantity ?stockQuantity .
      FILTER(?stockQuantity >= {min_stock})
      ?depot a fa:Depot ; rdfs:label ?depotLabel .
      ?vehicle a ?vc ; rdfs:label ?vehicleLabel ; fa:basedAt ?depot ; fa:fuelRange ?fuelRange ; fa:capacity ?capacity .
      FILTER(?vc IN (fa:Truck, fa:Boat, fa:Ambulance) && ?fuelRange >= {min_range})
    }}
    ORDER BY DESC(?stockQuantity)
    """
    st.markdown("### Matching Depots & Vehicles (Live CQ5)")
    st.dataframe(sparql_select(q_cq5), use_container_width=True, hide_index=True)

    q_cq7 = f"""
    SELECT DISTINCT ?areaLabel ?population ?vulnerableCount ?urgency
    WHERE {{
      ?area a ?cls ; rdfs:label ?areaLabel ; fa:population ?population ; fa:hasVulnerableGroup ?vg .
      ?vg fa:vulnerableCount ?vulnerableCount .
      FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/") && ?cls IN (fa:Town, fa:Village) && LANG(?areaLabel)="en")
      FILTER NOT EXISTS {{ ?team fa:assignedTo ?area . }}
      OPTIONAL {{ GRAPH gscen:{scenario} {{ ?area fa:urgencyScore ?urgency . }} }}
    }}
    ORDER BY DESC(?vulnerableCount)
    """
    st.markdown("### Vulnerable Areas Currently Unserved by Any Relief Team (Live CQ7)")
    st.dataframe(sparql_select(q_cq7), use_container_width=True, hide_index=True)

# =============================================================================
# PAGE 5: 5-STAR LINKED DATA & FEDERATED EXPLORER (CQ11-CQ13)
# =============================================================================
elif page.startswith("5."):
    st.subheader("5-Star Linked Data & Federated Queries (Wikidata & DBpedia)")
    st.markdown("Shows live/cached federated joins linking FloodAid-KR to **Wikidata** (`CQ11`, `CQ12`) and **DBpedia** (`CQ13`).")

    t1, t2, t3 = st.tabs(["CQ11: Nowshera Towns (Wikidata)", "CQ12: Neighbouring Districts (Wikidata)", "CQ13: Historical Floods (Wikidata & DBpedia)"])
    for tab, fn, desc in [
        (t1, "cq11.csv", "Local town figures vs. Wikidata (`owl:sameAs`): coordinates returned for 6/6 towns, population for 3/6."),
        (t2, "cq12.csv", "Neighbouring districts enriched via Wikidata (`owl:sameAs`): coordinates returned for 6/6, population for 2/6."),
        (t3, "cq13.csv", "Historical 2010 & 2022 Pakistan flood metadata from Wikidata & DBpedia (`skos:closeMatch`)."),
    ]:
        with tab:
            st.caption(desc)
            p = CACHE_DIR / fn
            if p.exists():
                st.dataframe(pd.read_csv(p), use_container_width=True, hide_index=True)
            else:
                st.warning(f"Run `python src/run_graphdb_cqs.py` to populate {p}.")
