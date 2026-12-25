# GTA Kerala — Baseline Engineering Report (Phase 0)

**Recorded:** 2026-12-25
**Repository:** `https://github.com/ShibilAhamed701212/gta-kerala`
**Branch / HEAD:** `main` @ `1275009` ("Update roam and add survey + pilot sites and screenshots")

## 1. Pre-Existing Working Tree State
Uncommitted changes present prior to this directive were preserved in full:
- Modified: `index.html`, `roam.html`, `src/architecture.js`, `src/cinema.js`, `src/kerala-openworld.js`, `src/places.js`, `src/roads.js`, `src/roam.js`, `src/street-life.js`, `src/streetscape.js`, `kerala_npc_library/scripts/create_sit_anims.py`.
- Untracked: `docs/world-validation-report.json`, `scripts/world-validate.mjs`, `src/world-geometry.js`, `kerala_npc_library/` (assets, runtime, manifests, textures, thumbnails), `vendor/rapier/`.

## 2. Three Distinct Environments (Preserved)
1. **Statewide Geographical Map (`world.html` + `src/flight.js`)**
   - Uses MapLibre GL JS 5.15.0 (vendored in `vendor/maplibre/`), Web Mercator, AWS Terrarium DEM, EOxCloudless Sentinel-2 2025 imagery, OpenFreeMap vector tiles, `assets/maps/kerala.geojson` (14 districts / 78 taluks), `assets/maps/settlements.json` (16,263 SOI village points).
2. **Geographical Third-Person Exploration (`roam.html` + `src/roam.js`)**
   - Primary target for real-world Kochi/Kerala reconstruction.
   - Uses vendored Three.js r160, Pbf/VectorTile, polygon-clipping, `kerala-characters/`, `kerala_npc_library/`, `assets/maps/roads/*.bin` (498,245 OSM ways), `assets/maps/street-nodes.json` (26,870 OSM street nodes), and `assets/textures/`.
   - Dependencies: `src/architecture.js`, `src/world-geometry.js`, `src/roads.js`, `src/places.js`, `src/streetscape.js`, `src/street-life.js`, `src/furniture.js`, `src/cinema.js`, `src/climate.js`, `src/survey.js`.
3. **Independent GTA Gameplay Sandbox (`index.html` + `src/kerala-openworld.js`, `src/kerala-districts.js`, `src/kerala-sanandreas.js`)**
   - Standalone open-world mission, vehicle, combat, and police pursuit sandbox with `window.KERALA_API`. Must remain intact and functional.

## 3. Baseline Validation Results
### `node scripts/facade-check.mjs`
- **Result:** `90 facade cases passed` (synthetic geometry finite-vertex & attribute length checks only).

### Existing `docs/world-validation-report.json` (2026-12-25T05:34:32Z)
| Site | Road Segs | Buildings | Road Hits | Overlaps | Terrain Cuts | Floating | Pitched | Flat | Missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `market` (Market Road · Ernakulam) | 606 | 2,160 | 0 | 0 | 0 | 0 | 1,291 | 869 | 1 |
| `homes` (10th Cross Rd · Panampilly Nagar) | 1,381 | 3,856 | 0 | 0 | 0 | 0 | 2,413 | 1,443 | 0 |
| `campus` (The Delta Study · Fort Kochi) | 294 | 2,046 | 0 | 0 | 0 | 0 | 2,021 | 25 | 0 |
| **Totals** | **2,281** | **8,062** | **0** | **0** | **0** | **0** | **5,725** | **2,337** | **1** |

## 4. Baseline Defects & Architectural Gaps Identified
1. **Severe Architectural Misclassification:**
   - Panampilly Nagar (`homes`): 2,413 / 3,856 (62.6%) classified as `traditional` instead of modern Kerala detached houses/villas & apartments.
   - Fort Kochi (`campus`): 2,033 / 2,046 (99.4%) classified as `traditional` — 0 colonial bungalows, 0 spice warehouses, 0 heritage shophouses, 0 schools/churches recognized.
   - Ernakulam Market (`market`): 991 / 2,160 (45.9%) classified as `traditional` instead of predominantly commercial shops/markets/offices.
   - Missing 1 component in `market` (`missingComponents: 1`).
2. **Missing Reference Zone:** Mattancherry & Jew Town is not represented in `assets/maps/pilots/sites.json`.
3. **OSM Tag Loss at Runtime:** OpenFreeMap zoom-14 vector tiles strip rich OSM tags (`roof:shape`, `building:levels`, `building:material`, `heritage`, `historic`, `religion`, `addr:*`, `name:ml`, `building=church|warehouse|apartments|house`), forcing excessive procedural guesswork.
4. **URL Locality Mismatch:** `roam.js` sets `#place` purely from URL `?name=` (default `'Munnar'`) and never resolves the player's actual GPS `(lat, lon)` dynamically.
5. **Coarse Elevation & Hydrology:** `roam.js` samples only Terrarium zoom 11 (~76 m/px) with no LOD rings, no zoom-14 sampling, tilted water triangles following raw terrain height, no OSM `waterway` strip integration, no building-water clipping, and no bridge piers/abutments/retaining walls.
6. **Single Vehicle Type & Generic NPC Placement:** `street-life.js` spawns only yellow/black auto-rickshaws and random Kerala 100 NPCs without zone/POI context.
7. **Limited Validation & Comparison:** No modular `world/validation/` suite covering all 4 Kochi zones, no verified real-world Overpass spatial database with provenance metadata, and no automated 4-zone visual comparison gallery.
8. **Missing System Python GIS Libraries:** `geopandas`, `shapely`, `pyproj`, `rasterio`, `pyogrio`, `gdal`, `requests`, `numpy` are not installed; Python 3.13.5 + Pillow 12.3.0 + Node v26.0.0 + `curl` + Google Chrome are available and used cleanly without requiring root package installs.
9. **Empty `vehicle_library/runtime/`:** Procedural vehicles and `assets/vehicles/` remain the active vehicle assets.
