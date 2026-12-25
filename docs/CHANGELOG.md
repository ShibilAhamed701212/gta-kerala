# Changelog — GTA Kerala Real-World Reconstruction

All notable engineering changes completed under the Master Engineering Directive.

## [2026-12-25] — Statewide 14-District / 78-Taluk Regional Profiles & Instanced GLB Details
- Created `scripts/geospatial/build_kerala_profiles.py` and generated `assets/maps/kerala-profiles.json` covering **all 14 Kerala districts**, **all 78 subdistricts (taluks)**, and **10 regional archetypes** with verified polygon-checked town center spawns (`assets/maps/settlements.json` + curated HQ overrides) and clearly marked inferred architectural/vegetation/GLB/vehicle priors.
- Created `src/glb-details.js` (`GLB_ASSET_CATALOG` + `placeGlbDetails`) to batch and instance 22 verified GLB assets from disk: watercraft (`Boat.glb`, `BoatWSail.glb`, `Lifeboat.glb`), roadside infrastructure (`TrafficLight.glb`, `Streetlight_Single.glb`, `Streetlight_Double.glb`, `Sign_Stop.glb`, `Sign_NoParking.glb`, `Sign_Triangle.glb`, `Sign_1.glb`), terrain rocks (`Rock_Moss_1/3/5.glb`, `Rock_1/3.glb`), crops/shrubs (`Wheat_1.glb`, `BushBerries_Crop.glb`, `Bush1/3.glb`), and rural/forest fauna (`Cow.glb`, `Bull.glb`, `Deer.glb`).
- Updated `src/locality-resolver.js`, `src/world-geometry.js`, `src/vegetation.js`, `src/streetscape.js`, `src/street-life.js`, `src/roam.js`, and `roam.html` (`?v=kerala78`) so every district and taluk renders its regional architectural mix, vegetation profile, traffic/NPC pools (111 verified `vehicle_library/` references across all 10 archetypes), and instanced GLB props — while preserving the 4 Kochi high-detail reference zones, `world.html`, and `index.html`.
- Upgraded the header switcher (`#zones`, labeled **Kerala**) into a searchable **14 Districts · 78 Taluks** explorer drawer.
- Added `world/validation/statewide-profiles.js` (PASS: 14 districts, 78/78 spawns resolved in-district, 22/22 GLBs verified, 111/111 vehicle refs verified, 0 errors); re-verified `scripts/facade-check.mjs` (156 cases passed) and `world/validation/world-audit.js` (9/9 passed).
- Captured live browser verification screenshots (0 console errors, 0 failed requests) in `docs/comparisons/statewide/`: `alappuzha-aerial.png`, `munnar-aerial.png`, `thalassery-street.png`, `thiruvananthapuram-explorer.png`, and `fort-kochi-regression.png`.

## [2026-12-25] — Reconstruction Pass
### Phase 0 — Baseline & Audit
- Inspected repository at `main` @ `1275009` including all uncommitted working-tree assets and modules.
- Documented the 3 distinct environments (`world.html`, `roam.html`, `index.html`) and verified baseline tests (`90 facade cases passed`, `8,062` buildings in `docs/world-validation-report.json`).
- Created `docs/BASELINE_REPORT.md`.

### Phase 1 — Geospatial Pipeline & Unified Coordinates
- Created `src/geo-coords.js` (`GeoFrame`, WGS84/Mercator/Tile conversions, tile seam continuity verifier).
- Created `src/spatial-index.js` (fast 2D uniform-grid spatial index).
- Created `src/locality-resolver.js` (real Kerala district/taluk/SOI-settlement/Kochi-zone resolver).
- Created `scripts/geospatial/build_kochi_database.py` and executed live Overpass + AWS Terrarium z14 pipeline.
- Generated `assets/maps/kochi/{fort_kochi,mattancherry,ernakulam_market,panampilly_nagar}.bin`, `zones-meta.json`, and `kochi-spatial-db.geojson` (8,555 verified OSM features).
- Updated `assets/maps/pilots/sites.json` with all 4 Kochi reference zones (adding Mattancherry & Jew Town).
- Created `docs/GEOSPATIAL_DATA_AUDIT.md`.

### Phase 2 & 3 — Terrain, DEM, Hydrology, Footprints & Parcels
- Created `src/terrain-hydro.js` (`MultiZoomDEM` z14→z12→z11 with bilinear interpolation, normals, slope, LRU eviction; flat coastal water levels; waterway strip buffering; building-water clipping; bridge profile; biome shading).
- Created `src/kochi-data.js` (Kochi 4-zone runtime bundle loader, OpenFreeMap deduplication, separated inferred attributes).
- Created `src/parcels.js` (verified OSM barriers + explicitly inferred residential/institutional compound walls, gates, driveways).
- Added `classifyZoneAndTypology()` in `src/world-geometry.js` prioritizing verified OSM tags + zone context.
- Created `src/vegetation.js` (coconut, areca, banana, rain tree, mango/jackfruit, tea/shrubs, grass with zone density profiles).
- Fixed POI signboard base elevation alignment in `src/places.js`.

### Phase 4 & 5 — Kerala Architectural Engine
- Upgraded `src/architecture.js` to 26 distinct Kerala architectural families including `nalukettu`, `modern_villa`, `heritage_colonial`, `heritage_warehouse`, `heritage_shophouse`, `bakery`, `market_hall`, `gov_office`, `temple`, `church`, and `mosque`, plus rooftop solar PV panels, Sintex tanks, 24-slot bilingual Malayalam signboard atlas, parcel compound walls (`src/parcels.js`), and solid colonnade foundation skirts.
- Fixed pitched-roof fallback wing so `missingComponents: 0` across all 14,776 validated buildings.
- Updated `scripts/facade-check.mjs` (156/156 passed).

### Phase 6–10 — Streetscape, Vegetation, Rendering & Traffic
- Enhanced `src/streetscape.js` (`auto_stand`, `vendor_stall`), `src/places.js` (outward signboard offset), and `src/street-life.js` (5 Kerala vehicle types: `auto`, `ksrtc_bus`, `car`, `scooter`, `tempo` + zone-aware Kerala 100 NPCs).
- Wired all systems into `src/roam.js` and `roam.html` (Zones switcher, `GeoFrame`, `MultiZoomDEM` z14→z12→z11, `loadLocalityResolver`, Kochi DB bundles, flat water levels + retaining walls, bridge piers/parapets, 3-tier LOD biome terrain, Fresnel water shader, adaptive DPR, `window.__ROAM_DEBUG__`).
- Fixed runtime bugs: renamed duplicate `frame()` → `renderFrame()`, guarded `barrier` objects before `o.loops[0]`, added `.equals()` to water-clipped vertices in `src/terrain-hydro.js`, guarded `masonry.slots` in `src/parcels.js`, fixed `pow()` NaN/Inf hazards in `src/roam.js` and `src/cinema.js`, removed incompatible MSAA `samples: 2` on `DepthTexture` FBO, added URL flags `?clear=1&day=1&shot=4` in `src/climate.js`.

### Phase 11–14 — Validation, Visual Comparisons & Documentation
- Created 10 modular validation suites in `world/validation/` (`coordinates`, `terrain`, `building-footprints`, `building-foundations`, `building-collisions`, `road-clearance`, `waterways`, `architecture`, `locality`, `world-audit`) accelerated with `SpatialIndex` — **9/9 PASS** (`docs/world-audit-report.json`).
- Fetched verified OSM z16 & EOxCloudless Sentinel-2 2025 references (`scripts/fetch_kochi_references.py`).
- Captured and inspected all 10 live screenshots (`world.html`, `index.html?play=1` at 60 FPS, plus street & aerial views for all 4 Kochi zones) with `0` console errors and `0` failed requests.
- Created `docs/comparisons/index.html`, `docs/comparisons/capture-report.json`, and `docs/VISUAL_COMPARISON_REPORT.md` with honest measured scores.
- Eliminated aerial ground specular glare in `src/roam.js` (disabled `roughnessMap` on dry matte `grass`/`sand`/`rock`/`pavers` with `roughness: 0.98, metalness: 0`) and re-captured crisp, glare-free aerial overviews for Fort Kochi, Mattancherry & Jew Town, and Panampilly Nagar.
- Updated `docs/ASSET_LICENSES.md`, `docs/kerala-world.md`, `docs/architecture.md`, and `docs/CHANGELOG.md`.

