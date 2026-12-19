# 5-Star Linked Data Interlinking & VoID/DCAT Metadata (CP6)

**Artifacts:**
- Linker & VoID script: `src/link.py`
- Candidate evaluation log: `data/links_candidates.csv` (**62 candidates** evaluated → **60 accepted**, **2 rejected**)
- Linked Data graph: `rdf/floodaid-links.ttl` (**89 triples**, **60 verified external links**)
- Dataset & linkset metadata: `rdf/void.ttl` (**41 triples**, VoID + DCAT)
- Automated verification: `tests/test_linking.py` (`2 passed`)

---

## 1. Linking Methodology & Precision Audit

1. **Candidate Generation:** `src/link.py` matches FloodAid-KR geographic areas, rivers, historical flood events, and neighbouring districts against **Wikidata** (SPARQL + `wbsearchentities` API), **DBpedia** (canonical resource URIs), and **GeoNames** (via Wikidata property `wdt:P1566`), recording label similarity and Haversine coordinate distance (km) in `data/links_candidates.csv`.
2. **Predicate Selection:**
   - `owl:sameAs` — used for exact identity matches (e.g., `res:Town/pabbi owl:sameAs wd:Q3045006, dbr:Pabbi, gn:1168680`).
   - `skos:closeMatch` — used for our district-scoped historical flood events (`res:FloodEvent/pakistan_floods_2022` and `2010`) linked to the broader national flood events (`wd:Q113288859`, `dbr:2022_Pakistan_floods`, `wd:Q333463`, `dbr:2010_Pakistan_floods`) to avoid over-claiming strict identity between a district-level impact record and a national event.
3. **Verification & Honest Precision Evaluation:** Our 62 evaluated links consist of two distinct subsets:
   - **55 curated core links** (19 verified entities across Wikidata, DBpedia, and GeoNames—districts, major towns, rivers, and historical flood events—each live-verified against Wikidata SPARQL/API and GeoNames `P1566`).
   - **7 automatically discovered village candidates** queried via Wikidata's `wbsearchentities` API for the remaining Nowshera villages: **5 true positives** were accepted (`Pir Sabaq`, `Kheshgi`, `Ziarat Kaka Sahib`, `Azakhel`, `Jalozai`) and **2 false positives** were caught and rejected (`Amangarh` matched `wd:Q32225373` *"river in Pakistan"*; `Taru Jabba` matched `wd:Q18536710` *"railway station in Pakistan"*).
   - Thus, the **automated discovery step achieved 71.4% raw precision (5 / 7)** before adding a non-settlement description filter and manual verification, resulting in **60 verified external links** in `rdf/floodaid-links.ttl`.

---

## 2. Link Count Summary

| External Dataset | Accepted Links | `owl:sameAs` | `skos:closeMatch` | Rejected Candidates |
|---|---:|---:|---:|---:|
| **Wikidata** (`http://www.wikidata.org/entity/`) | **24** | 22 | 2 | 2 |
| **DBpedia** (`http://dbpedia.org/resource/`) | **19** | 17 | 2 | 0 |
| **GeoNames** (`https://sws.geonames.org/`) | **17** | 17 | 0 | 0 |
| **Total (5-Star Linked Data)** | **60** | **56** | **4** | **2** |

---

## 3. VoID & DCAT Metadata (`rdf/void.ttl`)

`rdf/void.ttl` publishes machine-readable dataset metadata using the W3C **VoID** and **DCAT** vocabularies:
- `void:Dataset` & `dcat:Dataset`: `http://example.org/floodaid/dataset/floodaid-kr`
- `void:sparqlEndpoint`: `http://localhost:7200/repositories/floodaid`
- `void:vocabulary`: `fa:`, `geo:`, `sosa:`, `time:`, `prov:`
- `void:triples`, `void:classes` (`41`), `void:properties` (`30`), `dct:license` (`CC-BY-4.0`)
- Three explicit `void:Linkset` subsets (`linkset-wikidata`: 24, `linkset-dbpedia`: 19, `linkset-geonames`: 17)
