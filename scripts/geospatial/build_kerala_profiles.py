#!/usr/bin/env python3
"""
Build verified statewide regional profiles for all 14 Kerala districts and 78 taluks.

Inputs (local verified datasets):
  - assets/maps/kerala.geojson      (14 districts + 78 taluks polygons)
  - assets/maps/settlements.json    (16,263 Survey of India settlements)
  - docs/taluk-samples.csv          (z14 tile metrics per taluk)

Output:
  - assets/maps/kerala-profiles.json
"""

from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GEOJSON_PATH = ROOT / "assets/maps/kerala.geojson"
SETTLEMENTS_PATH = ROOT / "assets/maps/settlements.json"
SAMPLES_CSV_PATH = ROOT / "docs/taluk-samples.csv"
VEHICLE_MANIFEST_PATH = ROOT / "vehicle_library/vehicle_manifest.json"
OUT_PATH = ROOT / "assets/maps/kerala-profiles.json"

# 10 authentic Kerala regional archetypes (inferred architectural & landscape priors)
ARCHETYPES = {
    "malabar_laterite_coast": {
        "label": "Malabar Laterite Coast",
        "lookSummary": "Red laterite walls, Mangalore clay-tiled roofs, coastal trade bazaars, forts, mosques & fishing harbors.",
        "biome": "coastal_laterite",
        "glbSets": {
            "boats": ["boat", "sailboat", "lifeboat"],
            "rocks": ["rock_1", "moss_rock_1"],
            "crops": ["bush_1", "bush_3"],
            "fauna": [],
            "roadside": ["lamp_single", "traffic_light", "sign_stop", "sign_noparking", "sign_warning", "sign_dir"],
        },
        "vehiclePool": [
            "auto_bajaj_re", "auto_kerala_classic", "bus_kerala_private", "bus_ksrtc_red_ordinary",
            "moto_yamaha_rx100", "moto_re_bullet", "moto_honda_activa", "mod_maruti_swift",
            "retro_ambassador_mk4", "truck_tata_ace", "emerg_kerala_police_suv",
        ],
        "npcPattern": "fisherman|merchant|trader|shop|vendor|baker|student|teacher|driver|elder",
        "vegetationHint": "Coconut groves, rain trees, coastal shrubs & areca gardens",
    },
    "malabar_midland_town": {
        "label": "Malabar Midland & Market Town",
        "lookSummary": "Dense bazaar junctions, Gulf-influenced modern villas, mosques, laterite compounds & rubber/areca hills.",
        "biome": "midland_commercial",
        "glbSets": {
            "boats": ["boat"],
            "rocks": ["rock_1", "moss_rock_1"],
            "crops": ["crop_spice", "bush_1", "bush_3"],
            "fauna": ["cow"],
            "roadside": ["lamp_single", "traffic_light", "sign_stop", "sign_noparking", "sign_warning", "sign_dir"],
        },
        "vehiclePool": [
            "auto_bajaj_re", "auto_bajaj_compact", "bus_kerala_private", "bus_ksrtc_fast",
            "mod_tata_nexon", "mod_mahindra_scorpio", "mod_maruti_swift", "moto_hero_splendor",
            "moto_honda_activa", "moto_bajaj_pulsar", "truck_tata_407", "retro_maruti_omni",
        ],
        "npcPattern": "merchant|shop|vendor|driver|student|engineer|homemaker|office|baker|trader",
        "vegetationHint": "Areca nut palms, rubber estates, banana clusters & mango trees",
    },
    "western_ghats_highland": {
        "label": "Western Ghats Highlands",
        "lookSummary": "Steep misty hills, tea & coffee estates, stone bungalows, sloped roofs, moss boulders & forest wildlife.",
        "biome": "highland_plantation",
        "glbSets": {
            "boats": [],
            "rocks": ["moss_rock_1", "moss_rock_2", "moss_rock_3", "rock_1", "rock_2"],
            "crops": ["crop_spice", "bush_1", "bush_3"],
            "fauna": ["deer", "cow"],
            "roadside": ["lamp_single", "sign_warning", "sign_stop", "sign_dir"],
        },
        "vehiclePool": [
            "mod_mahindra_bolero", "mod_mahindra_thar", "truck_mahindra_pickup", "bus_ksrtc_red_ordinary",
            "bus_kerala_mini", "auto_bajaj_re", "moto_re_classic", "moto_re_bullet",
            "mod_mahindra_scorpio", "retro_tata_sierra", "emerg_ambulance_108",
        ],
        "npcPattern": "farmer|worker|guide|tourist|driver|ranger|teacher|shop|elder|vendor",
        "vegetationHint": "Tea & coffee bushes, shola canopy, moss rocks & bamboo-like shrubs",
    },
    "foothill_plantation": {
        "label": "Foothill Spice & Rubber Belt",
        "lookSummary": "Rolling hills, rubber & spice plantations, terracotta residences, winding town roads & mossy outcrops.",
        "biome": "foothill_plantation",
        "glbSets": {
            "boats": ["boat"],
            "rocks": ["moss_rock_1", "moss_rock_2", "rock_1", "rock_2"],
            "crops": ["crop_spice", "crop_paddy", "bush_1", "bush_3"],
            "fauna": ["cow", "bull"],
            "roadside": ["lamp_single", "sign_warning", "sign_stop", "sign_dir"],
        },
        "vehiclePool": [
            "mod_mahindra_bolero", "truck_mahindra_pickup", "bus_kerala_mini", "bus_ksrtc_red_ordinary",
            "auto_bajaj_re", "auto_piaggio_ape", "moto_hero_splendor", "moto_tvs_xl",
            "mod_maruti_alto", "mod_tata_tiago", "truck_tata_407",
        ],
        "npcPattern": "farmer|plantation|worker|driver|shop|teacher|resident|elder|vendor",
        "vegetationHint": "Rubber plantations, pepper vines, banana plots, jackfruit & mango shade",
    },
    "palakkad_plains": {
        "label": "Palakkad Gap Plains",
        "lookSummary": "Wide paddy plains, agraharam tiled-roof rows, warm ochre plaster, palmyra/coconut groves & farm roads.",
        "biome": "paddy_plains",
        "glbSets": {
            "boats": [],
            "rocks": ["rock_1", "rock_2"],
            "crops": ["crop_paddy", "bush_1"],
            "fauna": ["cow", "bull"],
            "roadside": ["lamp_single", "traffic_light", "sign_stop", "sign_warning", "sign_dir"],
        },
        "vehiclePool": [
            "gov_kerala_tractor", "auto_bajaj_re", "bus_ksrtc_red_ordinary", "bus_kerala_private",
            "moto_hero_splendor", "moto_tvs_xl", "retro_ambassador_mk4", "mod_maruti_alto",
            "truck_ashok_leyland", "truck_tata_407", "retro_maruti_800",
        ],
        "npcPattern": "farmer|elder|teacher|priest|shop|vendor|worker|resident|student",
        "vegetationHint": "Paddy fields, scattered coconut/palmyra palms, mango & tamarind shade",
    },
    "thrissur_cultural": {
        "label": "Thrissur Cultural Plains",
        "lookSummary": "Temple-town tiled roofs, nalukettu courtyards, bustling roundabouts, broad avenues & lush homesteads.",
        "biome": "cultural_plains",
        "glbSets": {
            "boats": ["boat"],
            "rocks": ["rock_1"],
            "crops": ["crop_paddy", "bush_1", "bush_3"],
            "fauna": ["cow"],
            "roadside": ["lamp_single", "lamp_double", "traffic_light", "sign_stop", "sign_noparking", "sign_dir"],
        },
        "vehiclePool": [
            "bus_kerala_private", "bus_ksrtc_fast", "auto_bajaj_re", "auto_electric_eauto",
            "mod_tata_nexon", "mod_maruti_swift", "moto_honda_activa", "moto_re_bullet",
            "retro_ambassador_mk4", "mod_hyundai_santro", "emerg_kerala_police_car",
        ],
        "npcPattern": "teacher|artisan|artist|shop|merchant|student|resident|priest|doctor|vendor",
        "vegetationHint": "Lush homestead coconut, jackfruit, rain trees & lowland paddy edges",
    },
    "backwater_lowland": {
        "label": "Kuttanad & Backwater Lowlands",
        "lookSummary": "Flat emerald canals, Vembanad jetties, wooden/tiled canal houses, country boats & dense coconut bunds.",
        "biome": "backwater_lowland",
        "glbSets": {
            "boats": ["boat", "sailboat", "lifeboat"],
            "rocks": [],
            "crops": ["crop_paddy", "bush_1"],
            "fauna": [],
            "roadside": ["lamp_single", "traffic_light", "sign_stop", "sign_warning", "sign_dir"],
        },
        "vehiclePool": [
            "auto_bajaj_re", "auto_electric_eauto", "bus_ksrtc_red_ordinary", "bus_kerala_private",
            "moto_honda_activa", "moto_hero_splendor", "mod_maruti_alto", "mod_tata_tiago",
            "truck_delivery_van", "auto_cargo_ape", "emerg_ambulance_108",
        ],
        "npcPattern": "fisherman|boat|farmer|tourist|shop|vendor|teacher|homemaker|student|elder",
        "vegetationHint": "Dense coconut palm bunds, paddy fields & marshland water-edge shrubs",
    },
    "central_travancore_villa": {
        "label": "Central Travancore Villa Belt",
        "lookSummary": "Spacious walled plots, contemporary two-storey villas, sloped tile accents, churches & leafy lanes.",
        "biome": "residential_midland",
        "glbSets": {
            "boats": ["boat"],
            "rocks": ["rock_1", "moss_rock_1"],
            "crops": ["crop_spice", "bush_1", "bush_3"],
            "fauna": ["cow"],
            "roadside": ["lamp_single", "traffic_light", "sign_stop", "sign_noparking", "sign_dir"],
        },
        "vehiclePool": [
            "mod_tata_nexon", "mod_mahindra_scorpio", "mod_maruti_swift", "bus_ksrtc_fast",
            "bus_kerala_school", "auto_bajaj_re", "moto_honda_activa", "moto_re_classic",
            "mod_tata_tiago", "gov_official_sedan", "emerg_kerala_police_suv",
        ],
        "npcPattern": "doctor|nurse|engineer|teacher|homemaker|resident|student|lawyer|office|bank",
        "vegetationHint": "Home-garden coconut, areca, banana, jackfruit & ornamental shrubs",
    },
    "kochi_metro_urban": {
        "label": "Kochi Metro Urban Corridor",
        "lookSummary": "Modern apartments, glass offices, busy commercial strips, metro feeders, bridges & urban street furniture.",
        "biome": "urban_coastal",
        "glbSets": {
            "boats": ["boat", "sailboat"],
            "rocks": [],
            "crops": ["bush_1"],
            "fauna": [],
            "roadside": ["lamp_double", "lamp_single", "traffic_light", "sign_stop", "sign_noparking", "sign_dir"],
        },
        "vehiclePool": [
            "mod_tata_nexon", "mod_mahindra_scorpio", "mod_maruti_swift", "bus_tata_lowfloor",
            "bus_ksrtc_fast", "auto_bajaj_re", "auto_electric_eauto", "moto_honda_activa",
            "truck_delivery_van", "gov_official_sedan", "emerg_kerala_police_suv",
        ],
        "npcPattern": "engineer|office|student|doctor|commuter|shop|vendor|driver|lawyer|bank",
        "vegetationHint": "Avenue rain trees, pocket coconut palms & landscaped urban shrubs",
    },
    "travancore_heritage_capital": {
        "label": "Travancore Heritage & Coast",
        "lookSummary": "Cream & terracotta colonial/royal facades, shaded civic avenues, coastal cliffs, dense markets & modern blocks.",
        "biome": "travancore_urban",
        "glbSets": {
            "boats": ["boat", "sailboat", "lifeboat"],
            "rocks": ["rock_1"],
            "crops": ["bush_1", "bush_3"],
            "fauna": [],
            "roadside": ["lamp_double", "lamp_single", "traffic_light", "sign_stop", "sign_noparking", "sign_warning", "sign_dir"],
        },
        "vehiclePool": [
            "gov_official_sedan", "bus_tata_lowfloor", "bus_ksrtc_fast", "auto_bajaj_re",
            "auto_electric_eauto", "mod_tata_nexon", "mod_maruti_swift", "moto_honda_activa",
            "moto_re_bullet", "retro_ambassador_mk4", "emerg_kerala_police_car",
        ],
        "npcPattern": "officer|student|teacher|lawyer|doctor|merchant|tourist|shop|commuter|resident",
        "vegetationHint": "Avenue rain trees, coconut palms, coastal cliffs & tropical shade canopy",
    },
}

# Exact mapping of all 78 taluks in assets/maps/kerala.geojson -> archetype key
TALUK_ARCHETYPES = {
    # Kasaragod (4)
    ("Kasaragod", "Kasaragod"): "malabar_laterite_coast",
    ("Kasaragod", "Hosdurg"): "malabar_laterite_coast",
    ("Kasaragod", "Manjeswaram"): "malabar_laterite_coast",
    ("Kasaragod", "Vellarikkundu"): "malabar_midland_town",
    # Kannur (5)
    ("Kannur", "Kannur"): "malabar_laterite_coast",
    ("Kannur", "Thalassery"): "malabar_laterite_coast",
    ("Kannur", "Payyannur"): "malabar_laterite_coast",
    ("Kannur", "Taliparamba"): "malabar_midland_town",
    ("Kannur", "Iritty"): "malabar_midland_town",
    # Wayanad (3)
    ("Wayanad", "Vythiri"): "western_ghats_highland",
    ("Wayanad", "Mananthavady"): "western_ghats_highland",
    ("Wayanad", "Sulthanbathery"): "western_ghats_highland",
    # Kozhikode (4)
    ("Kozhikode", "Kozhikode"): "malabar_laterite_coast",
    ("Kozhikode", "Koyilandi"): "malabar_laterite_coast",
    ("Kozhikode", "Vatakara"): "malabar_laterite_coast",
    ("Kozhikode", "Thamarassery"): "malabar_midland_town",
    # Malappuram (7)
    ("Malappuram", "Ernad"): "malabar_midland_town",
    ("Malappuram", "Kondotty"): "malabar_midland_town",
    ("Malappuram", "Perinthalmanna"): "malabar_midland_town",
    ("Malappuram", "Tirur"): "malabar_midland_town",
    ("Malappuram", "Tirurangadi"): "malabar_midland_town",
    ("Malappuram", "Ponnani"): "malabar_midland_town",
    ("Malappuram", "Nilambur"): "malabar_midland_town",
    # Palakkad (7)
    ("Palakkad", "Palakkad"): "palakkad_plains",
    ("Palakkad", "Chittur"): "palakkad_plains",
    ("Palakkad", "Alathur"): "palakkad_plains",
    ("Palakkad", "Ottappalam"): "palakkad_plains",
    ("Palakkad", "Pattambi"): "palakkad_plains",
    ("Palakkad", "Mannarkad"): "foothill_plantation",
    ("Palakkad", "Attappadi"): "western_ghats_highland",
    # Thrissur (7)
    ("Thrissur", "Thrissur"): "thrissur_cultural",
    ("Thrissur", "Kunnamkulam"): "thrissur_cultural",
    ("Thrissur", "Talappilly"): "thrissur_cultural",
    ("Thrissur", "Mukundapuram"): "thrissur_cultural",
    ("Thrissur", "Chalakudy"): "thrissur_cultural",
    ("Thrissur", "Kodungallur"): "thrissur_cultural",
    ("Thrissur", "Chavakkad"): "thrissur_cultural",
    # Ernakulam (7)
    ("Ernakulam", "Kochi"): "kochi_metro_urban",
    ("Ernakulam", "Kanayannur"): "kochi_metro_urban",
    ("Ernakulam", "Aluva"): "kochi_metro_urban",
    ("Ernakulam", "Paravur"): "backwater_lowland",
    ("Ernakulam", "Kunnathunad"): "central_travancore_villa",
    ("Ernakulam", "Muvattupuzha"): "central_travancore_villa",
    ("Ernakulam", "Kothamangalam"): "foothill_plantation",
    # Idukki (5)
    ("Idukki", "Devikulam"): "western_ghats_highland",
    ("Idukki", "Peerumade"): "western_ghats_highland",
    ("Idukki", "Udumbanchola"): "western_ghats_highland",
    ("Idukki", "Idukki"): "western_ghats_highland",
    ("Idukki", "Thodupuzha"): "foothill_plantation",
    # Kottayam (5)
    ("Kottayam", "Vaikom"): "backwater_lowland",
    ("Kottayam", "Kottayam"): "central_travancore_villa",
    ("Kottayam", "Changanassery"): "central_travancore_villa",
    ("Kottayam", "Meenachil"): "foothill_plantation",
    ("Kottayam", "Kanjirappally"): "foothill_plantation",
    # Alappuzha (6)
    ("Alappuzha", "Ambalappuzha"): "backwater_lowland",
    ("Alappuzha", "Kuttanad"): "backwater_lowland",
    ("Alappuzha", "Cherthala"): "backwater_lowland",
    ("Alappuzha", "Karthikappally"): "backwater_lowland",
    ("Alappuzha", "Chengannur"): "central_travancore_villa",
    ("Alappuzha", "Mavelikkara"): "central_travancore_villa",
    # Pathanamthitta (6)
    ("Pathanamthitta", "Thiruvalla"): "central_travancore_villa",
    ("Pathanamthitta", "Adoor"): "central_travancore_villa",
    ("Pathanamthitta", "Kozhenchery"): "central_travancore_villa",
    ("Pathanamthitta", "Mallappally"): "central_travancore_villa",
    ("Pathanamthitta", "Ranni"): "foothill_plantation",
    ("Pathanamthitta", "Konni"): "foothill_plantation",
    # Kollam (6)
    ("Kollam", "Kollam"): "travancore_heritage_capital",
    ("Kollam", "Karunagappally"): "travancore_heritage_capital",
    ("Kollam", "Kottarakkara"): "travancore_heritage_capital",
    ("Kollam", "Kunnathur"): "travancore_heritage_capital",
    ("Kollam", "Punalur"): "foothill_plantation",
    ("Kollam", "Pathanapuram"): "foothill_plantation",
    # Thiruvananthapuram (6)
    ("Thiruvananthapuram", "Thiruvananthapuram"): "travancore_heritage_capital",
    ("Thiruvananthapuram", "Chirayinkeezhu"): "travancore_heritage_capital",
    ("Thiruvananthapuram", "Varkala"): "travancore_heritage_capital",
    ("Thiruvananthapuram", "Neyyattinkara"): "travancore_heritage_capital",
    ("Thiruvananthapuram", "Kattakkada"): "foothill_plantation",
    ("Thiruvananthapuram", "Nedumangad"): "foothill_plantation",
}

DISTRICT_ARCHETYPES = {
    "Kasaragod": "malabar_laterite_coast",
    "Kannur": "malabar_laterite_coast",
    "Wayanad": "western_ghats_highland",
    "Kozhikode": "malabar_laterite_coast",
    "Malappuram": "malabar_midland_town",
    "Palakkad": "palakkad_plains",
    "Thrissur": "thrissur_cultural",
    "Ernakulam": "kochi_metro_urban",
    "Idukki": "western_ghats_highland",
    "Kottayam": "central_travancore_villa",
    "Alappuzha": "backwater_lowland",
    "Pathanamthitta": "central_travancore_villa",
    "Kollam": "travancore_heritage_capital",
    "Thiruvananthapuram": "travancore_heritage_capital",
}

DISTRICT_IDENTITIES = {
    "Kasaragod": {
        "tagline": "Bekal Laterite Forts & Northern Saree Bazaars",
        "landmark": "Bekal & Kasaragod Coast",
        "signSlots": [5, 2, 0, 12, 8],
        "accentHex": "#9c3f28",
    },
    "Kannur": {
        "tagline": "Thalassery Bakeries, Handloom & Laterite Heritage",
        "landmark": "Thalassery & St. Angelo Coast",
        "signSlots": [4, 5, 8, 0, 17],
        "accentHex": "#a83226",
    },
    "Wayanad": {
        "tagline": "Western Ghats Coffee, Pepper & Forest Estates",
        "landmark": "Kalpetta & Chembra Hills",
        "signSlots": [18, 19, 0, 22, 1],
        "accentHex": "#2e5c3e",
    },
    "Kozhikode": {
        "tagline": "Mittayi Theruvu Halwa, Malabar Spices & Beypore Boats",
        "landmark": "SM Street & Kozhikode Beach",
        "signSlots": [8, 3, 4, 7, 12],
        "accentHex": "#b04628",
    },
    "Malappuram": {
        "tagline": "Nilambur Teak, Ayurveda & Busy Midland Bazaars",
        "landmark": "Manjeri, Kottakkal & Nilambur",
        "signSlots": [13, 10, 5, 4, 20],
        "accentHex": "#226149",
    },
    "Palakkad": {
        "tagline": "Palakkad Gap Paddy Plains & Kalpathy Agraharams",
        "landmark": "Palakkad Fort & Kalpathy",
        "signSlots": [23, 2, 0, 9, 14],
        "accentHex": "#c4862b",
    },
    "Thrissur": {
        "tagline": "Swaraj Round Temple Town & Cultural Gold Capital",
        "landmark": "Vadakkunnathan & Swaraj Round",
        "signSlots": [10, 5, 11, 4, 7],
        "accentHex": "#8f2c2e",
    },
    "Ernakulam": {
        "tagline": "Fort Kochi Heritage, Broadway Markets & Metro Hub",
        "landmark": "Fort Kochi, Mattancherry & Ernakulam",
        "signSlots": [16, 17, 18, 3, 22],
        "accentHex": "#235963",
    },
    "Idukki": {
        "tagline": "Munnar High-Range Tea Estates & Misty Bungalows",
        "landmark": "Munnar & Idukki High Ranges",
        "signSlots": [18, 19, 22, 0, 7],
        "accentHex": "#285241",
    },
    "Kottayam": {
        "tagline": "Rubber Estates, Letters & Syrian Heritage Villas",
        "landmark": "Kottayam Town & Rubber Belt",
        "signSlots": [11, 15, 1, 4, 14],
        "accentHex": "#36536b",
    },
    "Alappuzha": {
        "tagline": "Venice of the East — Vembanad Canals & Country Boats",
        "landmark": "Alappuzha Canals & Kuttanad",
        "signSlots": [12, 22, 0, 2, 7],
        "accentHex": "#1a6570",
    },
    "Pathanamthitta": {
        "tagline": "River Valleys, Aranmula Heritage & Modern Villas",
        "landmark": "Thiruvalla, Aranmula & Ranni",
        "signSlots": [10, 14, 1, 21, 5],
        "accentHex": "#3c5e4e",
    },
    "Kollam": {
        "tagline": "Ashtamudi Backwaters, Cashew Port & Coastal Trade",
        "landmark": "Ashtamudi & Kollam Port",
        "signSlots": [12, 3, 2, 9, 14],
        "accentHex": "#8c4a2b",
    },
    "Thiruvananthapuram": {
        "tagline": "Travancore Royal Avenues, Civic Heritage & Cliffs",
        "landmark": "East Fort, Kowdiar & Varkala",
        "signSlots": [11, 17, 5, 7, 13],
        "accentHex": "#7d3927",
    },
}

# Well-known headquarters/town name hints for iconic taluk spawns
SPAWN_HINTS = {
    ("Alappuzha", "Ambalappuzha"): ["Alappuzha", "Alleppey", "Ambalappuzha"],
    ("Alappuzha", "Kuttanad"): ["Alappuzha", "Champakulam", "Edathua", "Ramankari", "Pulinkunnu"],
    ("Alappuzha", "Karthikappally"): ["Haripad", "Kayamkulam", "Karthikappally"],
    ("Ernakulam", "Kochi"): ["Fort Kochi", "Mattancherry", "Kochi"],
    ("Ernakulam", "Kanayannur"): ["Ernakulam", "Tripunithura", "Thrippunithura", "Kakkanad"],
    ("Ernakulam", "Paravur"): ["North Paravur", "Paravur"],
    ("Ernakulam", "Kunnathunad"): ["Perumbavoor", "Kolenchery"],
    ("Idukki", "Devikulam"): ["Munnar", "Devikulam"],
    ("Idukki", "Peerumade"): ["Kumily", "Peermade", "Peerumade", "Vandiperiyar"],
    ("Idukki", "Udumbanchola"): ["Kattappana", "Nedumkandam", "Udumbanchola"],
    ("Idukki", "Idukki"): ["Painavu", "Cheruthoni", "Idukki"],
    ("Kasaragod", "Hosdurg"): ["Kanhangad", "Hosdurg", "Nileshwar"],
    ("Kasaragod", "Manjeswaram"): ["Manjeshwar", "Manjeswaram", "Uppala"],
    ("Kottayam", "Meenachil"): ["Pala", "Palai", "Erattupetta"],
    ("Kollam", "Kunnathur"): ["Sasthamkotta", "Sasthamcotta", "Kunnathur"],
    ("Malappuram", "Ernad"): ["Manjeri", "Malappuram"],
    ("Palakkad", "Attappadi"): ["Agali", "Mannarkkad", "Attappadi"],
    ("Palakkad", "Mannarkad"): ["Mannarkkad", "Mannarkad"],
    ("Pathanamthitta", "Kozhenchery"): ["Pathanamthitta", "Kozhenchery", "Kozhencherry"],
    ("Thiruvananthapuram", "Chirayinkeezhu"): ["Attingal", "Chirayinkeezhu"],
    ("Thrissur", "Talappilly"): ["Wadakkanchery", "Wadakanchery", "Chelakkara"],
    ("Thrissur", "Mukundapuram"): ["Irinjalakuda", "Mukundapuram"],
    ("Wayanad", "Vythiri"): ["Kalpetta", "Vythiri"],
    ("Wayanad", "Sulthanbathery"): ["Sulthan Bathery", "Sultan Bathery", "Sulthanbathery"],
}

# Verified real coordinates for iconic headquarters when settlement match is ambiguous
CURATED_SPAWN_OVERRIDES = {
    ("Idukki", "Devikulam"): (10.0889, 77.0595, "Munnar"),
    ("Alappuzha", "Ambalappuzha"): (9.4981, 76.3388, "Alappuzha"),
    ("Alappuzha", "Kuttanad"): (9.4192, 76.4328, "Champakulam"),
    ("Wayanad", "Vythiri"): (11.6103, 76.0827, "Kalpetta"),
    ("Kannur", "Thalassery"): (11.7480, 75.4929, "Thalassery"),
    ("Kannur", "Kannur"): (11.8745, 75.3704, "Kannur"),
    ("Thiruvananthapuram", "Thiruvananthapuram"): (8.4875, 76.9525, "Thiruvananthapuram"),
    ("Ernakulam", "Kochi"): (9.9658, 76.2421, "Fort Kochi"),
    ("Ernakulam", "Kanayannur"): (9.9816, 76.2999, "Ernakulam"),
    ("Palakkad", "Palakkad"): (10.7867, 76.6548, "Palakkad"),
    ("Thrissur", "Thrissur"): (10.5276, 76.2144, "Thrissur"),
    ("Kozhikode", "Kozhikode"): (11.2588, 75.7804, "Kozhikode"),
    ("Kollam", "Kollam"): (8.8932, 76.6141, "Kollam"),
    ("Kottayam", "Kottayam"): (9.5916, 76.5222, "Kottayam"),
    ("Kasaragod", "Kasaragod"): (12.4996, 74.9869, "Kasaragod"),
    ("Malappuram", "Ernad"): (11.1200, 76.1200, "Manjeri"),
    ("Pathanamthitta", "Kozhenchery"): (9.2648, 76.7870, "Pathanamthitta"),
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def point_in_ring(lon: float, lat: float, ring: list) -> bool:
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > lat) != (yj > lat) and lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def point_in_polys(lon: float, lat: float, polys: list) -> bool:
    for poly in polys:
        if not point_in_ring(lon, lat, poly[0]):
            continue
        in_hole = False
        for hole in poly[1:]:
            if point_in_ring(lon, lat, hole):
                in_hole = True
                break
        if not in_hole:
            return True
    return False


def tile_center_latlon(z: int, x: int, y: int) -> tuple[float, float]:
    n = 2.0 ** z
    lon = (x + 0.5) / n * 360.0 - 180.0
    lat_rad = math.atan(math.sinh(math.pi * (1.0 - 2.0 * (y + 0.5) / n)))
    return (math.degrees(lat_rad), lon)


def poly_bbox_centroid(polys: list) -> tuple[float, float]:
    xs = []
    ys = []
    for poly in polys:
        for lon, lat in poly[0]:
            xs.append(lon)
            ys.append(lat)
    return (sum(ys) / len(ys), sum(xs) / len(xs))


def clean_settlement_name(name: str) -> bool:
    n = (name or "").strip()
    if not n or n.startswith("(") or n.endswith(")"):
        return False
    if len(n) < 3 or any(bad in n.lower() for bad in ["reserved forest", "forest", "plantation", "estate", "agriculture", "river", "lake", "backwater"]):
        return False
    return True


def main() -> None:
    geojson = json.loads(GEOJSON_PATH.read_text(encoding="utf-8"))
    settlements = json.loads(SETTLEMENTS_PATH.read_text(encoding="utf-8"))
    vm = json.loads(VEHICLE_MANIFEST_PATH.read_text(encoding="utf-8"))
    valid_vehicles = {v["id"] for v in vm["vehicles"]}

    # Validate vehicle pools reference real vehicle_manifest.json IDs
    for ak, arch in ARCHETYPES.items():
        missing = [vid for vid in arch["vehiclePool"] if vid not in valid_vehicles]
        if missing:
            raise SystemExit(f"ERROR: archetype {ak} has unknown vehicle IDs: {missing}")

    samples = {}
    with SAMPLES_CSV_PATH.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["district"].strip(), row["taluk"].strip())
            samples[key] = {
                "z14_x": int(row["z14_x"]),
                "z14_y": int(row["z14_y"]),
                "footprints": int(row["footprints"]),
                "namedPois": int(row["named_pois"]),
                "education": int(row["education"]),
                "retail": int(row["retail"]),
            }

    # Index settlements by (district, taluk)
    by_taluk: dict[tuple[str, str], list[tuple[str, float, float]]] = {}
    for row in settlements:
        if len(row) < 5:
            continue
        name, d, t, lon, lat = row[0], row[1], row[2], row[3], row[4]
        if not (isinstance(lat, (int, float)) and isinstance(lon, (int, float))):
            continue
        by_taluk.setdefault((d, t), []).append((str(name), float(lat), float(lon)))

    districts_out = {}
    taluks_out = {}
    unmapped = []

    for feat in geojson["features"]:
        props = feat["properties"]
        d = props.get("d")
        t = props.get("t")
        geom = feat["geometry"]
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]

        if not t:
            ident = DISTRICT_IDENTITIES[d]
            districts_out[d] = {
                "district": d,
                "archetype": DISTRICT_ARCHETYPES[d],
                "approxBoundary": bool(props.get("approx", False)),
                "tagline": ident["tagline"],
                "landmark": ident["landmark"],
                "signSlots": ident["signSlots"],
                "accentHex": ident["accentHex"],
                "taluks": [],
            }
            continue

        key = (d, t)
        if key not in TALUK_ARCHETYPES:
            unmapped.append(key)
            continue

        arch_key = TALUK_ARCHETYPES[key]
        sample = samples.get(key)
        c_lat, c_lon = poly_bbox_centroid(polys)

        spawn_lat = spawn_lon = None
        spawn_name = t
        spawn_source = "taluk-centroid"

        # 1. Curated verified headquarters override if it falls inside polygon
        if key in CURATED_SPAWN_OVERRIDES:
            olat, olon, oname = CURATED_SPAWN_OVERRIDES[key]
            if point_in_polys(olon, olat, polys):
                spawn_lat, spawn_lon, spawn_name = olat, olon, oname
                spawn_source = "curated-hq"

        # 2. Match SOI settlement inside taluk polygon
        if spawn_lat is None:
            candidates = [
                (name, lat, lon)
                for (name, lat, lon) in by_taluk.get(key, [])
                if clean_settlement_name(name) and point_in_polys(lon, lat, polys)
            ]
            # Prefer exact/prefix match with hints or taluk name
            hints = [norm(h) for h in SPAWN_HINTS.get(key, [])] + [norm(t)]
            hinted = []
            for name, lat, lon in candidates:
                nn = norm(name)
                for rank, h in enumerate(hints):
                    if nn == h:
                        hinted.append((0, rank, len(name), name, lat, lon))
                        break
                    if h and h in nn:
                        hinted.append((1, rank, len(name), name, lat, lon))
                        break
            if hinted:
                hinted.sort()
                _, _, _, spawn_name, spawn_lat, spawn_lon = hinted[0]
                spawn_source = "soi-settlement-hq"
            elif sample:
                # 3. Use z14 populated sample tile center if inside polygon
                slat, slon = tile_center_latlon(14, sample["z14_x"], sample["z14_y"])
                if point_in_polys(slon, slat, polys):
                    spawn_lat, spawn_lon = slat, slon
                    spawn_source = "taluk-sample-tile"
                    if candidates:
                        best = min(candidates, key=lambda c: (c[1] - slat) ** 2 + (c[2] - slon) ** 2)
                        spawn_name, spawn_lat, spawn_lon = best
                        spawn_source = "soi-settlement-near-sample"
            if spawn_lat is None and candidates:
                best = min(candidates, key=lambda c: (c[1] - c_lat) ** 2 + (c[2] - c_lon) ** 2)
                spawn_name, spawn_lat, spawn_lon = best
                spawn_source = "soi-settlement-centroid"

        # 4. Last fallback: centroid if inside, else sample tile, else first ring vertex
        if spawn_lat is None:
            if point_in_polys(c_lon, c_lat, polys):
                spawn_lat, spawn_lon = c_lat, c_lon
                spawn_source = "polygon-centroid"
            elif sample:
                spawn_lat, spawn_lon = tile_center_latlon(14, sample["z14_x"], sample["z14_y"])
                spawn_source = "taluk-sample-tile"
            else:
                spawn_lon, spawn_lat = polys[0][0][0]
                spawn_source = "polygon-vertex"

        taluk_id = f"{d}::{t}"
        taluks_out[taluk_id] = {
            "id": taluk_id,
            "district": d,
            "taluk": t,
            "archetype": arch_key,
            "approxBoundary": bool(props.get("approx", False)),
            "spawnLat": round(spawn_lat, 5),
            "spawnLon": round(spawn_lon, 5),
            "spawnName": spawn_name,
            "spawnSource": spawn_source,
            "metrics": {
                "footprints": sample["footprints"] if sample else None,
                "namedPois": sample["namedPois"] if sample else None,
                "education": sample["education"] if sample else None,
                "retail": sample["retail"] if sample else None,
            },
            "provenance": {
                "boundary": "assets/maps/kerala.geojson (Survey of India / OSM)",
                "spawn": f"assets/maps/settlements.json ({spawn_source})",
                "regionalProfile": "inferred Kerala architectural/biome archetype",
            },
        }

    if unmapped:
        raise SystemExit(f"ERROR: Unmapped taluks in kerala.geojson: {unmapped}")

    for tid, entry in sorted(taluks_out.items()):
        districts_out[entry["district"]]["taluks"].append(tid)

    # Sort district taluk lists cleanly
    for dinfo in districts_out.values():
        dinfo["taluks"].sort(key=lambda tid: taluks_out[tid]["taluk"])

    output = {
        "version": 1,
        "generatedFrom": [
            "assets/maps/kerala.geojson",
            "assets/maps/settlements.json",
            "docs/taluk-samples.csv",
            "vehicle_library/vehicle_manifest.json",
        ],
        "notes": "Boundaries, settlements, and sample counts are verified from local repo datasets. Regional archetype labels, architectural priors, GLB prop mixes, and vehicle pools are inferred regional classifications.",
        "counts": {
            "districts": len(districts_out),
            "taluks": len(taluks_out),
            "archetypes": len(ARCHETYPES),
        },
        "archetypes": ARCHETYPES,
        "districts": {k: districts_out[k] for k in sorted(districts_out)},
        "taluks": {k: taluks_out[k] for k in sorted(taluks_out)},
    }

    OUT_PATH.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    print(f"  Districts:  {len(districts_out)}")
    print(f"  Taluks:     {len(taluks_out)}")
    print(f"  Archetypes: {len(ARCHETYPES)}")
    by_arch = {}
    for e in taluks_out.values():
        by_arch[e["archetype"]] = by_arch.get(e["archetype"], 0) + 1
    for ak, cnt in sorted(by_arch.items()):
        print(f"    {ak}: {cnt} taluks")


if __name__ == "__main__":
    main()
