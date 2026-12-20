"""CP7 Step 1: Write queries/cq01.rq .. cq13.rq (+ cq09_construct.rq) for FloodAid-KR."""
from pathlib import Path

QDIR = Path("queries")
QDIR.mkdir(exist_ok=True)

PREFIXES = """PREFIX fa:    <http://example.org/floodaid/ontology#>
PREFIX res:   <http://example.org/floodaid/resource/>
PREFIX gscen: <http://example.org/floodaid/graph/scenario/>
PREFIX rdfs:  <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dct:   <http://purl.org/dc/terms/>
PREFIX owl:   <http://www.w3.org/2002/07/owl#>
PREFIX skos:  <http://www.w3.org/2004/02/skos/core#>
PREFIX wgs84: <http://www.w3.org/2003/01/geo/wgs84_pos#>
PREFIX wd:    <http://www.wikidata.org/entity/>
PREFIX wdt:   <http://www.wikidata.org/prop/direct/>
PREFIX dbr:   <http://dbpedia.org/resource/>
PREFIX dbo:   <http://dbpedia.org/ontology/>
"""

QUERIES = {
    "cq01.rq": PREFIXES + """
# CQ1: Which areas have ALL road and bridge connections blocked in Scenario S3?
# Exercises: Closed-World negation (FILTER NOT EXISTS) over named graph gscen:S3
SELECT DISTINCT ?area ?areaLabel ?population (COUNT(DISTINCT ?link) AS ?blockedLinks)
WHERE {
  ?area a ?cls ;
        rdfs:label ?areaLabel ;
        fa:population ?population .
  FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))
  FILTER(?cls IN (fa:Town, fa:Village) && LANG(?areaLabel) = "en")
  ?link fa:connects ?area .
  GRAPH gscen:S3 {
    ?link fa:blockedBy ?ev .
  }
  FILTER NOT EXISTS {
    ?openLink fa:connects ?area .
    FILTER NOT EXISTS {
      GRAPH gscen:S3 { ?openLink fa:blockedBy ?anyEv . }
    }
  }
}
GROUP BY ?area ?areaLabel ?population
ORDER BY DESC(?population)
""",

    "cq02.rq": PREFIXES + """
# CQ2: Which cut-off areas in Scenario S3 have no shelter reachable over open roads?
# Exercises: Negation (FILTER NOT EXISTS) + shelter availability check
SELECT DISTINCT ?area ?areaLabel ?nearestShelterLabel ?shelterCapacity ?shelterOccupancy
WHERE {
  ?area a ?cls ;
        rdfs:label ?areaLabel ;
        fa:nearestShelter ?shelter .
  ?shelter rdfs:label ?nearestShelterLabel ;
           fa:capacity ?shelterCapacity .
  FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))
  FILTER(?cls IN (fa:Town, fa:Village) && LANG(?areaLabel) = "en")
  GRAPH gscen:S3 {
    ?shelter fa:occupancy ?shelterOccupancy .
  }
  # Area is cut off (no open road out of ?area)
  FILTER NOT EXISTS {
    ?link fa:connects ?area .
    FILTER NOT EXISTS { GRAPH gscen:S3 { ?link fa:blockedBy ?ev . } }
  }
  # No open link leads to any other area with a shelter
  FILTER NOT EXISTS {
    ?link2 fa:connects ?area ; fa:connects ?otherArea .
    FILTER(?otherArea != ?area)
    ?otherShelter a fa:Shelter ; fa:locatedIn ?otherArea .
    FILTER NOT EXISTS { GRAPH gscen:S3 { ?link2 fa:blockedBy ?ev2 . } }
  }
}
ORDER BY DESC(?shelterOccupancy)
""",

    "cq03.rq": PREFIXES + """
# CQ3: Which ten areas have the highest urgency score in Scenario S3, and what facts explain their rank?
# Exercises: Ordering, LIMIT, OPTIONAL vulnerable groups, provenance
SELECT DISTINCT ?areaLabel ?population ?floodLevel ?urgencyScore ?vulnerableCount ?isCutOff
WHERE {
  ?area a ?cls ;
        rdfs:label ?areaLabel ;
        fa:population ?population .
  FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))
  FILTER(?cls IN (fa:Town, fa:Village) && LANG(?areaLabel) = "en")
  GRAPH gscen:S3 {
    ?area fa:urgencyScore ?urgencyScore .
    ?obs a fa:FloodObservation ;
         fa:observationOf ?area ;
         fa:floodLevel ?floodLevel .
  }
  OPTIONAL {
    ?area fa:hasVulnerableGroup ?vg .
    ?vg fa:vulnerableCount ?vulnerableCount .
  }
  BIND(
    IF(
      NOT EXISTS {
        ?l fa:connects ?area .
        FILTER NOT EXISTS { GRAPH gscen:S3 { ?l fa:blockedBy ?e . } }
      },
      "Yes", "No"
    ) AS ?isCutOff
  )
}
ORDER BY DESC(?urgencyScore)
LIMIT 10
""",

    "cq04.rq": PREFIXES + """
# CQ4: Which shelters are overloaded (occupancy > capacity), and which hospitals are located in cut-off areas (S3)?
# Exercises: UNION combining SWRL-equivalent overload condition & IsolatedHospital condition
SELECT DISTINCT ?alertType ?facilityLabel ?areaLabel ?detail
WHERE {
  {
    ?fac a fa:Shelter ;
         rdfs:label ?facilityLabel ;
         fa:locatedIn ?area ;
         fa:capacity ?cap .
    ?area rdfs:label ?areaLabel .
    FILTER(STRSTARTS(STR(?fac), "http://example.org/floodaid/resource/"))
    FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))
    FILTER(LANG(?areaLabel) = "en")
    GRAPH gscen:S3 { ?fac fa:occupancy ?occ . }
    FILTER(?occ > ?cap)
    BIND("OverloadedShelter" AS ?alertType)
    BIND(CONCAT("Occupancy ", STR(?occ), " / Capacity ", STR(?cap)) AS ?detail)
  }
  UNION
  {
    ?fac a fa:Hospital ;
         rdfs:label ?facilityLabel ;
         fa:locatedIn ?area .
    ?area rdfs:label ?areaLabel .
    FILTER(STRSTARTS(STR(?fac), "http://example.org/floodaid/resource/"))
    FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))
    FILTER(LANG(?areaLabel) = "en")
    ?incLink fa:connects ?area .
    FILTER NOT EXISTS {
      ?l fa:connects ?area .
      FILTER NOT EXISTS { GRAPH gscen:S3 { ?l fa:blockedBy ?e . } }
    }
    BIND("IsolatedHospital" AS ?alertType)
    BIND("All road links to host area blocked in S3" AS ?detail)
  }
}
ORDER BY ?alertType ?facilityLabel
""",

    "cq05.rq": PREFIXES + """
# CQ5: Which depots hold >= 500 units of a supply item, and which vehicles at those depots have fuelRange >= 200 km?
# Exercises: Multi-hop joins & numeric FILTERs
SELECT ?depotLabel ?supplyLabel ?stockQuantity ?vehicleLabel ?vehicleClass ?fuelRange ?capacity
WHERE {
  ?supply a fa:SupplyItem ;
          rdfs:label ?supplyLabel ;
          fa:storedAt ?depot ;
          fa:stockQuantity ?stockQuantity .
  FILTER(?stockQuantity >= 500)
  ?depot a fa:Depot ;
         rdfs:label ?depotLabel .
  ?vehicle a ?vehicleClass ;
           rdfs:label ?vehicleLabel ;
           fa:basedAt ?depot ;
           fa:fuelRange ?fuelRange ;
           fa:capacity ?capacity .
  FILTER(?vehicleClass IN (fa:Truck, fa:Boat, fa:Ambulance))
  FILTER(?fuelRange >= 200.0)
}
ORDER BY DESC(?stockQuantity) ?depotLabel ?vehicleLabel
""",

    "cq06.rq": PREFIXES + """
# CQ6: Across Scenarios S1-S5, how many areas and total residents lose all road access?
# Exercises: Aggregation (COUNT, SUM) across named graphs (requires >=1 incident link so
# disconnected S6 validation-test nodes are excluded)
SELECT ?scenarioLabel (COUNT(DISTINCT ?area) AS ?cutOffAreas) (SUM(?pop) AS ?affectedPopulation)
WHERE {
  VALUES ?g { gscen:S1 gscen:S2 gscen:S3 gscen:S4 gscen:S5 }
  GRAPH ?g {
    ?sc a fa:FloodScenario ;
        rdfs:label ?scenarioLabel .
  }
  {
    SELECT DISTINCT ?g ?area ?pop WHERE {
      VALUES ?g { gscen:S1 gscen:S2 gscen:S3 gscen:S4 gscen:S5 }
      ?area a ?cls ;
            fa:population ?pop .
      FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))
      FILTER(?cls IN (fa:Town, fa:Village) && ?pop >= 0)
      ?anyLink fa:connects ?area .
      FILTER NOT EXISTS {
        ?l fa:connects ?area .
        FILTER NOT EXISTS { GRAPH ?g { ?l fa:blockedBy ?e . } }
      }
    }
  }
}
GROUP BY ?scenarioLabel
ORDER BY DESC(?affectedPopulation)
""",

    "cq07.rq": PREFIXES + """
# CQ7: Which areas containing vulnerable groups are currently NOT served by any relief team?
# Exercises: Negation (FILTER NOT EXISTS) + inverse property relation (assignedTo)
SELECT DISTINCT ?areaLabel ?population ?vulnerableCount ?urgencyS3
WHERE {
  ?area a ?cls ;
        rdfs:label ?areaLabel ;
        fa:population ?population ;
        fa:hasVulnerableGroup ?vg .
  ?vg fa:vulnerableCount ?vulnerableCount .
  FILTER(STRSTARTS(STR(?area), "http://example.org/floodaid/resource/"))
  FILTER(?cls IN (fa:Town, fa:Village) && LANG(?areaLabel) = "en")
  FILTER NOT EXISTS {
    ?team fa:assignedTo ?area .
  }
  OPTIONAL {
    GRAPH gscen:S3 { ?area fa:urgencyScore ?urgencyS3 . }
  }
}
ORDER BY DESC(?vulnerableCount)
""",

    "cq08.rq": PREFIXES + """
# CQ8: Which union council, district, and province does each village belong to?
# Exercises: SPARQL 1.1 Property Path (fa:partOf+) and OWL TransitiveProperty
SELECT DISTINCT ?villageLabel ?ucLabel ?districtLabel ?provinceLabel
WHERE {
  ?v a fa:Village ;
     rdfs:label ?villageLabel ;
     fa:partOf ?uc .
  ?uc a fa:UnionCouncil ;
      rdfs:label ?ucLabel .
  ?v fa:partOf+ ?d .
  ?d a fa:District ;
     rdfs:label ?districtLabel .
  ?v fa:partOf+ ?p .
  ?p a fa:Province ;
     rdfs:label ?provinceLabel .
  FILTER(STRSTARTS(STR(?v), "http://example.org/floodaid/resource/"))
  FILTER(STRSTARTS(STR(?uc), "http://example.org/floodaid/resource/"))
  FILTER(STRSTARTS(STR(?d), "http://example.org/floodaid/resource/"))
  FILTER(STRSTARTS(STR(?p), "http://example.org/floodaid/resource/"))
  FILTER(LANG(?villageLabel) = "en" && LANG(?ucLabel) = "en" && LANG(?districtLabel) = "en" && LANG(?provinceLabel) = "en")
}
ORDER BY ?ucLabel ?villageLabel
""",

    "cq09.rq": PREFIXES + """
# CQ9 (ASK): Is there an open road/bridge path in Scenario S3 from Nowshera HQ (nowshera_city) to Pabbi?
# Exercises: SPARQL ASK query with negated blockage check
ASK WHERE {
  ?link a ?lcls ;
        fa:connects <http://example.org/floodaid/resource/Town/nowshera_city> ;
        fa:connects ?mid .
  FILTER(?lcls IN (fa:Road, fa:Bridge))
  FILTER NOT EXISTS { GRAPH gscen:S3 { ?link fa:blockedBy ?e1 . } }
}
""",

    "cq09_construct.rq": PREFIXES + """
# CQ9 (CONSTRUCT): Extract the passable (non-blocked) road/bridge subgraph for Scenario S3
# Exercises: SPARQL CONSTRUCT query feeding the route planner
CONSTRUCT {
  ?link a ?lcls ;
        rdfs:label ?linkLabel ;
        fa:connects ?a ;
        fa:connects ?b ;
        fa:travelTime ?tt ;
        fa:lengthKm ?len .
}
WHERE {
  ?link a ?lcls ;
        rdfs:label ?linkLabel ;
        fa:connects ?a ;
        fa:connects ?b ;
        fa:travelTime ?tt ;
        fa:lengthKm ?len .
  FILTER(?lcls IN (fa:Road, fa:Bridge) && STR(?a) < STR(?b))
  FILTER NOT EXISTS { GRAPH gscen:S3 { ?link fa:blockedBy ?ev . } }
}
""",

    "cq10.rq": PREFIXES + """
# CQ10: Which source, licence, and real-vs-synthetic status does each dataset layer have?
# Exercises: Provenance & real-vs-synthetic audit (COUNT, GROUP BY)
SELECT ?source ?isSynthetic (COUNT(DISTINCT ?entity) AS ?entityCount)
WHERE {
  ?entity dct:source ?source ;
          fa:isSynthetic ?isSynthetic .
}
GROUP BY ?source ?isSynthetic
ORDER BY ?isSynthetic DESC(?entityCount)
""",

    "cq11.rq": PREFIXES + """
# CQ11 (Federated - Wikidata): Compare our local PBS 2023 Census populations & coordinates
# of Nowshera towns with Wikidata's recorded values via owl:sameAs.
# Exercises: SPARQL 1.1 Federated Query (SERVICE <https://query.wikidata.org/sparql>)
SELECT ?townLabel ?localPop ?localLat ?localLong ?wdEntity ?wdPop ?wdCoord
WHERE {
  ?town a fa:Town ;
        rdfs:label ?townLabel ;
        fa:population ?localPop ;
        wgs84:lat ?localLat ;
        wgs84:long ?localLong ;
        owl:sameAs ?wdEntity .
  FILTER(LANG(?townLabel) = "en" && STRSTARTS(STR(?wdEntity), "http://www.wikidata.org/entity/"))
  SERVICE <https://query.wikidata.org/sparql> {
    OPTIONAL { ?wdEntity wdt:P1082 ?wdPop . }
    OPTIONAL { ?wdEntity wdt:P625 ?wdCoord . }
  }
}
ORDER BY DESC(?localPop)
LIMIT 15
""",

    "cq12.rq": PREFIXES + """
# CQ12 (Federated - Wikidata): Retrieve population and coordinates of neighbouring districts
# surrounding Nowshera for mutual-aid relief depot planning.
# Exercises: SPARQL 1.1 Federated Query over linked neighbouring District entities
SELECT DISTINCT ?districtLabel ?wdEntity ?wdPop ?wdCoord
WHERE {
  ?d a fa:District ;
     rdfs:label ?districtLabel ;
     owl:sameAs ?wdEntity .
  FILTER(STRSTARTS(STR(?d), "http://example.org/floodaid/resource/"))
  FILTER(?d != <http://example.org/floodaid/resource/District/nowshera> && LANG(?districtLabel) = "en")
  FILTER(STRSTARTS(STR(?wdEntity), "http://www.wikidata.org/entity/"))
  SERVICE <https://query.wikidata.org/sparql> {
    OPTIONAL { ?wdEntity wdt:P1082 ?wdPop . }
    OPTIONAL { ?wdEntity wdt:P625 ?wdCoord . }
  }
}
ORDER BY DESC(?wdPop)
LIMIT 15
""",

    "cq13.rq": PREFIXES + """
# CQ13 (Linked Data / Federated - Wikidata & DBpedia): Retrieve historical metadata
# (description, start date, recorded deaths) for the real 2010 and 2022 Pakistan floods
# linked via skos:closeMatch. (Executed via client-side Python join in src/run_graphdb_cqs.py.)
SELECT DISTINCT ?localLabel ?wdEvent ?dbpEvent ?wdLabel ?wdDesc ?startDate ?deaths
WHERE {
  ?ev a fa:FloodEvent ;
      rdfs:label ?localLabel ;
      skos:closeMatch ?wdEvent ;
      skos:closeMatch ?dbpEvent .
  FILTER(STRSTARTS(STR(?wdEvent), "http://www.wikidata.org/entity/"))
  FILTER(STRSTARTS(STR(?dbpEvent), "http://dbpedia.org/resource/"))
  SERVICE <https://query.wikidata.org/sparql> {
    OPTIONAL { ?wdEvent rdfs:label ?wdLabel . FILTER(LANG(?wdLabel) = "en") }
    OPTIONAL { ?wdEvent <http://schema.org/description> ?wdDesc . FILTER(LANG(?wdDesc) = "en") }
    OPTIONAL { ?wdEvent wdt:P580 ?startDate . }
    OPTIONAL { ?wdEvent wdt:P1120 ?deaths . }
  }
}
ORDER BY ?localLabel
LIMIT 10
""",
}


def main():
    for fname, content in QUERIES.items():
        (QDIR / fname).write_text(content.strip() + "\n", encoding="utf-8")
    print(f"[OK] Wrote {len(QUERIES)} SPARQL queries to {QDIR}/")


if __name__ == "__main__":
    main()
