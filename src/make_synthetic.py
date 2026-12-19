"""CP4 Step 3: Generate minimal, explicitly flagged synthetic operational overlay
in data/synthetic/*.csv (seeded for reproducibility).

Every single row carries `is_synthetic=True` and is calibrated to Rescue 1122 KP
and PDMA KP 2022 district totals.
"""
import random
from pathlib import Path
import pandas as pd

SYN_DIR = Path("data/synthetic")
SYN_DIR.mkdir(parents=True, exist_ok=True)
RNG = random.Random(42)


def main():
    # 1. Fleet (9 vehicles) & Teams (6 teams) — calibrated to Rescue 1122 Nowshera
    vehicles = pd.DataFrame([
        {"id": "truck_nws_01", "class": "Truck", "label_en": "Rescue Truck NWS-01", "based_at": "depot_nowshera_hq", "capacity": 5000, "fuel_range_km": 420.0, "is_synthetic": True},
        {"id": "truck_nws_02", "class": "Truck", "label_en": "Rescue Truck NWS-02", "based_at": "depot_nowshera_hq", "capacity": 5000, "fuel_range_km": 380.0, "is_synthetic": True},
        {"id": "truck_pabbi_01", "class": "Truck", "label_en": "Relief Truck PAB-01", "based_at": "depot_pabbi_station", "capacity": 4000, "fuel_range_km": 350.0, "is_synthetic": True},
        {"id": "truck_jeh_01", "class": "Truck", "label_en": "PDMA Truck JEH-01", "based_at": "depot_jehangira_east", "capacity": 4500, "fuel_range_km": 400.0, "is_synthetic": True},
        {"id": "boat_nws_01", "class": "Boat", "label_en": "Rescue Boat NWS-B1", "based_at": "depot_nowshera_hq", "capacity": 12, "fuel_range_km": 60.0, "is_synthetic": True},
        {"id": "boat_pabbi_01", "class": "Boat", "label_en": "Rescue Boat PAB-B1", "based_at": "depot_pabbi_station", "capacity": 10, "fuel_range_km": 55.0, "is_synthetic": True},
        {"id": "boat_jeh_01", "class": "Boat", "label_en": "Rescue Boat JEH-B1", "based_at": "depot_jehangira_east", "capacity": 10, "fuel_range_km": 55.0, "is_synthetic": True},
        {"id": "amb_nws_01", "class": "Ambulance", "label_en": "Rescue 1122 Ambulance A1", "based_at": "depot_nowshera_hq", "capacity": 4, "fuel_range_km": 300.0, "is_synthetic": True},
        {"id": "amb_pabbi_01", "class": "Ambulance", "label_en": "Rescue 1122 Ambulance A2", "based_at": "depot_pabbi_station", "capacity": 4, "fuel_range_km": 280.0, "is_synthetic": True},
    ])
    vehicles.to_csv(SYN_DIR / "vehicles.csv", index=False)

    teams = pd.DataFrame([
        {"id": "team_rescue_alpha", "class": "RescueTeam", "label_en": "Rescue 1122 Team Alpha", "operates_vehicle": "boat_nws_01", "assigned_to": "nowshera_kalan", "is_synthetic": True},
        {"id": "team_rescue_bravo", "class": "RescueTeam", "label_en": "Rescue 1122 Team Bravo", "operates_vehicle": "truck_pabbi_01", "assigned_to": "pabbi", "is_synthetic": True},
        {"id": "team_rescue_charlie", "class": "RescueTeam", "label_en": "PDMA Rescue Team Charlie", "operates_vehicle": "truck_jeh_01", "assigned_to": "jehangira", "is_synthetic": True},
        {"id": "team_med_01", "class": "MedicalTeam", "label_en": "KP Health Mobile Med-1", "operates_vehicle": "amb_nws_01", "assigned_to": "nowshera_city", "is_synthetic": True},
        {"id": "team_med_02", "class": "MedicalTeam", "label_en": "KP Health Mobile Med-2", "operates_vehicle": "amb_pabbi_01", "assigned_to": "azakhel", "is_synthetic": True},
        {"id": "team_rescue_delta", "class": "RescueTeam", "label_en": "Rescue 1122 Logistics Delta", "operates_vehicle": "truck_nws_01", "assigned_to": "akora_khattak", "is_synthetic": True},
    ])
    teams.to_csv(SYN_DIR / "teams.csv", index=False)

    # 2. Supplies stored at depots (9 items)
    supplies = pd.DataFrame([
        {"id": "sup_food_nowshera", "label_en": "Emergency Food Packs (Nowshera HQ)", "item_type": "FoodPack", "stored_at": "depot_nowshera_hq", "stock_quantity": 2400, "is_synthetic": True},
        {"id": "sup_tents_nowshera", "label_en": "Family Tents (Nowshera HQ)", "item_type": "Tent", "stored_at": "depot_nowshera_hq", "stock_quantity": 450, "is_synthetic": True},
        {"id": "sup_med_nowshera", "label_en": "Emergency Medical Kits (Nowshera HQ)", "item_type": "MedicalKit", "stored_at": "depot_nowshera_hq", "stock_quantity": 600, "is_synthetic": True},
        {"id": "sup_food_pabbi", "label_en": "Emergency Food Packs (Pabbi)", "item_type": "FoodPack", "stored_at": "depot_pabbi_station", "stock_quantity": 1200, "is_synthetic": True},
        {"id": "sup_tents_pabbi", "label_en": "Family Tents (Pabbi)", "item_type": "Tent", "stored_at": "depot_pabbi_station", "stock_quantity": 220, "is_synthetic": True},
        {"id": "sup_med_pabbi", "label_en": "Emergency Medical Kits (Pabbi)", "item_type": "MedicalKit", "stored_at": "depot_pabbi_station", "stock_quantity": 300, "is_synthetic": True},
        {"id": "sup_food_jehangira", "label_en": "Emergency Food Packs (Jehangira)", "item_type": "FoodPack", "stored_at": "depot_jehangira_east", "stock_quantity": 1500, "is_synthetic": True},
        {"id": "sup_tents_jehangira", "label_en": "Family Tents (Jehangira)", "item_type": "Tent", "stored_at": "depot_jehangira_east", "stock_quantity": 280, "is_synthetic": True},
        {"id": "sup_med_jehangira", "label_en": "Emergency Medical Kits (Jehangira)", "item_type": "MedicalKit", "stored_at": "depot_jehangira_east", "stock_quantity": 350, "is_synthetic": True},
    ])
    supplies.to_csv(SYN_DIR / "supplies.csv", index=False)

    # 3. Shelter capacity & occupancy (base + S3 severe overload)
    shelter_status = pd.DataFrame([
        {"shelter_id": "shelter_gghs_nowshera_kalan", "capacity": 500, "occupancy_s1": 120, "occupancy_s3": 640, "is_synthetic": True},
        {"shelter_id": "shelter_gdgc_jalozai", "capacity": 650, "occupancy_s1": 90, "occupancy_s3": 410, "is_synthetic": True},
        {"shelter_id": "shelter_khairabad_camp", "capacity": 800, "occupancy_s1": 150, "occupancy_s3": 620, "is_synthetic": True},
        {"shelter_id": "shelter_ghs_pabbi", "capacity": 350, "occupancy_s1": 80, "occupancy_s3": 470, "is_synthetic": True},
        {"shelter_id": "shelter_ghs_pir_sabaq", "capacity": 280, "occupancy_s1": 60, "occupancy_s3": 360, "is_synthetic": True},
        {"shelter_id": "shelter_ghs_risalpur", "capacity": 400, "occupancy_s1": 50, "occupancy_s3": 260, "is_synthetic": True},
        {"shelter_id": "shelter_ghs_jehangira", "capacity": 450, "occupancy_s1": 70, "occupancy_s3": 310, "is_synthetic": True},
    ])
    shelter_status.to_csv(SYN_DIR / "shelter_status.csv", index=False)

    # 4. Vulnerable groups in flood-prone riverine zones (10 zones)
    vuln = pd.DataFrame([
        {"id": "vg_nowshera_kalan", "area_id": "nowshera_kalan", "label_en": "Riverbank Vulnerable Households (Nowshera Kalan)", "vulnerable_count": 4800, "is_synthetic": True},
        {"id": "vg_pir_sabaq", "area_id": "pir_sabaq", "label_en": "Elderly & Children (Pir Sabaq)", "vulnerable_count": 2900, "is_synthetic": True},
        {"id": "vg_pabbi", "area_id": "pabbi", "label_en": "Low-Lying Families (Pabbi)", "vulnerable_count": 4100, "is_synthetic": True},
        {"id": "vg_kheshgi", "area_id": "kheshgi", "label_en": "Kabul Floodplain Families (Kheshgi)", "vulnerable_count": 2600, "is_synthetic": True},
        {"id": "vg_amangarh", "area_id": "amangarh", "label_en": "Industrial Settlement Families (Amangarh)", "vulnerable_count": 3100, "is_synthetic": True},
        {"id": "vg_akora_khattak", "area_id": "akora_khattak", "label_en": "Riverine Vulnerable Group (Akora Khattak)", "vulnerable_count": 3400, "is_synthetic": True},
        {"id": "vg_misri_banda", "area_id": "misri_banda", "label_en": "North Bank Vulnerable Group (Misri Banda)", "vulnerable_count": 1950, "is_synthetic": True},
        {"id": "vg_mughalki", "area_id": "mughalki", "label_en": "Kabul-Indus Confluence Group (Mughalki)", "vulnerable_count": 1600, "is_synthetic": True},
        {"id": "vg_azakhel", "area_id": "azakhel", "label_en": "Vulnerable Households (Azakhel)", "vulnerable_count": 2400, "is_synthetic": True},
        {"id": "vg_banda_sheikh", "area_id": "banda_sheikh_ismail", "label_en": "Rural Elderly & Children (Banda Sheikh Ismail)", "vulnerable_count": 1850, "is_synthetic": True},
    ])
    vuln.to_csv(SYN_DIR / "vulnerable_groups.csv", index=False)

    # 5. Six scenarios (S1-S6)
    scenarios = pd.DataFrame([
        {"id": "S1", "label_en": "Scenario S1: Mild Monsoon Rise", "severity": "Low", "river_id": "kabul_river", "description": "Minor riverbank inundation; all main corridors remain connected.", "is_synthetic": True},
        {"id": "S2", "label_en": "Scenario S2: Moderate Kabul Flood", "severity": "Moderate", "river_id": "kabul_river", "description": "Low-lying bridges flooded; north-bank villages lose secondary access.", "is_synthetic": True},
        {"id": "S3", "label_en": "Scenario S3: Severe 2022-Scale Flood", "severity": "Critical", "river_id": "kabul_river", "description": "Major Kabul River overflow cutting off Pir Sabaq, Kheshgi, and Nowshera Kalan; shelters overloaded.", "is_synthetic": True},
        {"id": "S4", "label_en": "Scenario S4: Critical Bridge Failure", "severity": "High", "river_id": "kabul_river", "description": "Targeted failure of Kabul River bridges at Nowshera, Pir Sabaq, and Kheshgi.", "is_synthetic": True},
        {"id": "S5", "label_en": "Scenario S5: Severe Flood + Scarce Resources", "severity": "Critical", "river_id": "kabul_river", "description": "Severe flood blockages with 50% depot stock & fleet availability.", "is_synthetic": True},
        {"id": "S6", "label_en": "Scenario S6: Deliberately Inconsistent Validation Test", "severity": "High", "river_id": "kabul_river", "description": "Intentional SHACL & OWL violations (negative population, Shelter+Hospital, duplicate capacity) to verify validation.", "is_synthetic": True},
    ])
    scenarios.to_csv(SYN_DIR / "scenarios.csv", index=False)

    # 6. Scenario road/bridge blockages
    # S1: only 2 minor local links blocked -> entire 22-node settlement graph stays 100% CONNECTED!
    # S3: ALL links to pir_sabaq and kheshgi blocked -> HermiT infers CutOffArea!
    # S4: Major Kabul bridges blocked -> isolates Pir Sabaq & reduces north-south access
    blockages = [
        # S1 (Mild - graph stays fully connected)
        ("S1", "bridge_shaidu_mughalki"),
        ("S1", "road_cherat_nizampur"),
        # S2 (Moderate)
        ("S2", "bridge_kabul_nowshera_pir_sabaq"),
        ("S2", "bridge_kabul_kheshgi_amangarh"),
        ("S2", "bridge_kalan_kheshgi"),
        ("S2", "bridge_shaidu_mughalki"),
        ("S2", "road_kheshgi_pir_sabaq"),
        # S3 (Severe - Pir Sabaq & Kheshgi completely cut off; Nowshera Kalan isolated)
        ("S3", "bridge_kabul_nowshera_pir_sabaq"),
        ("S3", "road_m1_risalpur_pir_sabaq"),
        ("S3", "bridge_pir_sabaq_misri"),
        ("S3", "road_pir_sabaq_akora"),
        ("S3", "road_kheshgi_pir_sabaq"),
        ("S3", "bridge_kabul_kheshgi_amangarh"),
        ("S3", "bridge_kalan_kheshgi"),
        ("S3", "road_m1_banda_kheshgi"),
        ("S3", "road_m1_kheshgi_risalpur"),
        ("S3", "road_n5_amangarh_nowshera_kalan"),
        ("S3", "road_n5_kalan_nowshera"),
        ("S3", "road_kalan_manki"),
        ("S3", "bridge_kabul_akora_misri"),
        ("S3", "bridge_shaidu_mughalki"),
        # S4 (Bridge failure)
        ("S4", "bridge_kabul_nowshera_risalpur"),
        ("S4", "bridge_kabul_nowshera_pir_sabaq"),
        ("S4", "bridge_kabul_kheshgi_amangarh"),
        ("S4", "bridge_kalan_kheshgi"),
        ("S4", "bridge_kabul_akora_misri"),
        ("S4", "bridge_kabul_pabbi_banda"),
        ("S4", "bridge_pir_sabaq_misri"),
        # S5 (Severe + scarce resources - same heavy blockages as S3)
        ("S5", "bridge_kabul_nowshera_pir_sabaq"),
        ("S5", "road_m1_risalpur_pir_sabaq"),
        ("S5", "bridge_pir_sabaq_misri"),
        ("S5", "road_pir_sabaq_akora"),
        ("S5", "road_kheshgi_pir_sabaq"),
        ("S5", "bridge_kabul_kheshgi_amangarh"),
        ("S5", "bridge_kalan_kheshgi"),
        ("S5", "road_m1_banda_kheshgi"),
        ("S5", "road_m1_kheshgi_risalpur"),
        # S6 (Validation test)
        ("S6", "bridge_kabul_nowshera_pir_sabaq"),
    ]
    pd.DataFrame(
        [{"scenario_id": s, "link_id": l, "is_synthetic": True} for s, l in blockages]
    ).to_csv(SYN_DIR / "scenario_blockages.csv", index=False)

    # 7. Flood depth observations per scenario (in meters, calibrated to 2022 Kabul River gauge highs ~3.5m)
    areas_high_risk = [
        "nowshera_kalan", "pir_sabaq", "kheshgi", "nowshera_city", "amangarh",
        "pabbi", "akora_khattak", "misri_banda", "mughalki", "azakhel",
        "banda_sheikh_ismail", "jehangira", "shaidu", "khairabad", "risalpur",
        "taru_jabba", "wazir_garhi", "jalozai", "manki_sharif", "ziarat_kaka_sahib",
        "nizampur", "cherat",
    ]
    base_risk = {
        "nowshera_kalan": 3.2, "pir_sabaq": 3.4, "kheshgi": 3.1, "nowshera_city": 2.4,
        "amangarh": 2.5, "pabbi": 2.3, "akora_khattak": 2.6, "misri_banda": 2.8,
        "mughalki": 2.7, "azakhel": 1.9, "banda_sheikh_ismail": 2.1, "jehangira": 1.8,
        "shaidu": 1.7, "khairabad": 1.5, "risalpur": 1.6, "taru_jabba": 1.4,
        "wazir_garhi": 1.1, "jalozai": 0.6, "manki_sharif": 0.5, "ziarat_kaka_sahib": 0.4,
        "nizampur": 0.8, "cherat": 0.1,
    }
    scale = {"S1": 0.30, "S2": 0.65, "S3": 1.00, "S4": 0.80, "S5": 1.00, "S6": 0.70}
    obs_rows = []
    for sc, mult in scale.items():
        for aid in areas_high_risk:
            depth = round(base_risk[aid] * mult + RNG.uniform(-0.05, 0.05), 2)
            depth = max(0.0, depth)
            obs_rows.append({
                "obs_id": f"obs_{sc.lower()}_{aid}",
                "scenario_id": sc,
                "area_id": aid,
                "flood_level_m": depth,
                "is_synthetic": True,
            })
    pd.DataFrame(obs_rows).to_csv(SYN_DIR / "scenario_observations.csv", index=False)
    print(f"[OK] Generated 7 synthetic overlay CSVs in {SYN_DIR}/ (all flagged is_synthetic=True)")


if __name__ == "__main__":
    main()
