# 5-Star Linked Data Interlinking & VoID/DCAT Metadata (CP6)

**Artifacts:**
- Linker & VoID script: `src/link.py`
- Candidate evaluation log: `data/links_candidates.csv` (**61 candidates** evaluated → **60 accepted**, **1 rejected**)
- Linked Data graph: `rdf/floodaid-links.ttl` (**89 triples**, **60 verified external links**)
- Dataset & linkset metadata: `rdf/void.ttl` (**41 triples**, VoID + DCAT)
- Automated verification: `tests/test_linking.py` (`2 passed`)

---

## 1. Linking Methodology & Precision Audit

1. **Candidate Generation & Spatial Verification:** `src/link.py` combines two candidate streams recorded in `data/links_candidates.csv`:
   - **55 curated core links** (19 entities across Wikidata, DBpedia, and GeoNames: KP province, Nowshera District, 6 major towns, 3 rivers, 2 historical floods, and 6 neighbouring districts, verified live via Wikidata SPARQL/API and GeoNames `wdt:P1566`).
   - **6 automated village candidates** discovered via Wikidata's `wbsearchentities` API for the remaining Nowshera villages, followed by a live Wikidata SPARQL check retrieving `wdt:P625` (coordinates) and `wdt:P131` (administrative unit) for every discovered QID.
   - **Coordinate Distance Coverage (`27 of 61` rows):** Haversine `distance_km` is computed for **all 12 local Nowshera point-coordinate entities** (Nowshera District + 6 core towns across WD/DBP/GN + all 5 automated village matches). Specifically, all 5 accepted automated village matches were confirmed inside Nowshera District / Pabbi Tehsil **within 6 km**: `Pir Sabaq` (`wd:Q31301131`, **0.12 km**, Nowshera District), `Kheshgi Payan` (`wd:Q123371532`, **1.03 km**, Nowshera District), `Ziarat Kaka Sahib` (`wd:Q67519843`, **2.62 km**, Nowshera), `Azakhel Bala` (`wd:Q4832125`, **4.78 km**, Nowshera District—confirming it is Nowshera's Azakhel rather than another homonymous settlement), and `Jalozai` (`wd:Q1679782`, **5.77 km**, Pabbi Tehsil). Non-point or external entities without local OSM point coordinates (KP province, 3 rivers, 2 historical floods, 6 neighbouring districts) have blank `distance_km` and were verified by canonical URI and GeoNames `P1566`.
2. **Predicate Selection:**
   - `owl:sameAs` — used for exact identity matches (e.g., `res:Town/pabbi owl:sameAs wd:Q3045006, dbr:Pabbi, gn:1168680`).
   - `skos:closeMatch` — used for our district-scoped historical flood events (`res:FloodEvent/pakistan_floods_2022` and `2010`) linked to the broader national flood events (`wd:Q113288859`, `dbr:2022_Pakistan_floods`, `wd:Q333463`, `dbr:2010_Pakistan_floods`) to avoid over-claiming strict identity between a district-level impact record and a national event.
3. **Honest Automated Precision Evaluation:** Among the **6 automated Wikidata village candidates** returned in the latest run, **5 true positives** were accepted (`Pir Sabaq`, `Kheshgi`, `Ziarat Kaka Sahib`, `Azakhel`, `Jalozai`) and **1 false positive** was caught and rejected (`Taru Jabba` matched `wd:Q18536710`, *"railway station in Pakistan"*), giving **83.3% raw automated discovery precision (5 / 6)** before type-description filtering. *(Note: because `src/link.py` queries Wikidata live, an earlier run also returned a second false positive—`Amangarh` matching `wd:Q32225373`, *"river in Pakistan"*—which gave 5 / 7 = 71.4% raw precision before filtering; both non-settlement types are automatically rejected, leaving the same **60 verified external links** in `rdf/floodaid-links.ttl`.)*

---

## 2. Link Count Summary

| External Dataset | Accepted Links | `owl:sameAs` | `skos:closeMatch` | Rejected Candidates |
|---|---:|---:|---:|---:|
| **Wikidata** (`http://www.wikidata.org/entity/`) | **24** | 22 | 2 | 1 |
| **DBpedia** (`http://dbpedia.org/resource/`) | **19** | 17 | 2 | 0 |
| **GeoNames** (`https://sws.geonames.org/`) | **17** | 17 | 0 | 0 |
| **Total (5-Star Linked Data)** | **60** | **56** | **4** | **1** |

---

## 3. VoID & DCAT Metadata (`rdf/void.ttl`)

`rdf/void.ttl` publishes machine-readable dataset metadata using the W3C **VoID** and **DCAT** vocabularies:
- `void:Dataset` & `dcat:Dataset`: `http://example.org/floodaid/dataset/floodaid-kr`
- `void:sparqlEndpoint`: `http://localhost:7200/repositories/floodaid`
- `void:vocabulary`: `fa:`, `geo:`, `sosa:`, `time:`, `prov:`
- `void:triples`, `void:classes` (`41`), `void:properties` (`30`), `dct:license` (`CC-BY-4.0`)
- Three explicit `void:Linkset` subsets (`linkset-wikidata`: 24, `linkset-dbpedia`: 19, `linkset-geonames`: 17)
