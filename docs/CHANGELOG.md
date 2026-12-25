# Changelog — GTA Kerala Real-World Reconstruction

All notable engineering changes completed under the Master Engineering Directive.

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
- *(In progress)*

