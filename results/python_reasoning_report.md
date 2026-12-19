# FloodAid-KR Python Reasoning Summary (HermiT + SWRL + owlrl)

## Scenario S1: CONSISTENT (OWA == CWA: `True`)
- **BlockedLink (2):** bridge_shaidu_mughalki, road_cherat_nizampur
- **CutOffArea (0):** None
- **HighPriorityArea (1):** nowshera_kalan
- **PriorityCutOffArea (0):** None
- **IsolatedHospital (0):** None
- **OverloadedShelter (SWRL):** None
- **NeedsAlternativeShelter (SWRL):** None

## Scenario S2: CONSISTENT (OWA == CWA: `True`)
- **BlockedLink (5):** bridge_kabul_kheshgi_amangarh, bridge_kabul_nowshera_pir_sabaq, bridge_kalan_kheshgi, bridge_shaidu_mughalki, road_kheshgi_pir_sabaq
- **CutOffArea (0):** None
- **HighPriorityArea (1):** nowshera_kalan
- **PriorityCutOffArea (0):** None
- **IsolatedHospital (0):** None
- **OverloadedShelter (SWRL):** None
- **NeedsAlternativeShelter (SWRL):** None

## Scenario S3: CONSISTENT (OWA == CWA: `True`)
- **BlockedLink (14):** bridge_kabul_akora_misri, bridge_kabul_kheshgi_amangarh, bridge_kabul_nowshera_pir_sabaq, bridge_kalan_kheshgi, bridge_pir_sabaq_misri, bridge_shaidu_mughalki, road_kalan_manki, road_kheshgi_pir_sabaq, road_m1_banda_kheshgi, road_m1_kheshgi_risalpur, road_m1_risalpur_pir_sabaq, road_n5_amangarh_nowshera_kalan, road_n5_kalan_nowshera, road_pir_sabaq_akora
- **CutOffArea (3):** kheshgi, nowshera_kalan, pir_sabaq
- **HighPriorityArea (3):** kheshgi, nowshera_kalan, pir_sabaq
- **PriorityCutOffArea (3):** kheshgi, nowshera_kalan, pir_sabaq
- **IsolatedHospital (1):** hosp_dhq_nowshera
- **OverloadedShelter (SWRL):** shelter_gghs_nowshera_kalan, shelter_ghs_pabbi, shelter_ghs_pir_sabaq
- **NeedsAlternativeShelter (SWRL):** kheshgi, nowshera_kalan, pir_sabaq

## Scenario S4: CONSISTENT (OWA == CWA: `True`)
- **BlockedLink (7):** bridge_kabul_akora_misri, bridge_kabul_kheshgi_amangarh, bridge_kabul_nowshera_pir_sabaq, bridge_kabul_nowshera_risalpur, bridge_kabul_pabbi_banda, bridge_kalan_kheshgi, bridge_pir_sabaq_misri
- **CutOffArea (0):** None
- **HighPriorityArea (1):** nowshera_kalan
- **PriorityCutOffArea (0):** None
- **IsolatedHospital (0):** None
- **OverloadedShelter (SWRL):** None
- **NeedsAlternativeShelter (SWRL):** None

## Scenario S5: CONSISTENT (OWA == CWA: `True`)
- **BlockedLink (9):** bridge_kabul_kheshgi_amangarh, bridge_kabul_nowshera_pir_sabaq, bridge_kalan_kheshgi, bridge_pir_sabaq_misri, road_kheshgi_pir_sabaq, road_m1_banda_kheshgi, road_m1_kheshgi_risalpur, road_m1_risalpur_pir_sabaq, road_pir_sabaq_akora
- **CutOffArea (2):** kheshgi, pir_sabaq
- **HighPriorityArea (3):** kheshgi, nowshera_kalan, pir_sabaq
- **PriorityCutOffArea (2):** kheshgi, pir_sabaq
- **IsolatedHospital (0):** None
- **OverloadedShelter (SWRL):** shelter_gghs_nowshera_kalan, shelter_ghs_pabbi, shelter_ghs_pir_sabaq
- **NeedsAlternativeShelter (SWRL):** kheshgi, pir_sabaq

## Scenario S6: INCONSISTENT (Expected for S6)
- OwlReadyInconsistentOntologyError (detected by HermiT)
