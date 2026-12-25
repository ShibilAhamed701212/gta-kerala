# Kerala Geospatial Data Sources Audit

**Audit Date:** 2026-12-25
**Scope:** Real-world geographical reconstruction of Kerala starting with 4 Kochi reference zones.

## Verified Source Matrix

| Source | Status | Coverage | Resolution / Detail | Date / Snapshot | License | Integration |
| --- | --- | --- | --- | --- | --- | --- |
| **OpenStreetMap (Overpass API)** | VERIFIED LIVE | Global / Dense in Kochi | Vector building footprints, multipolygons, waterways, landuse, barriers, POIs & verbatim tags | Live snapshot recorded per zone (`osm3s.timestamp_osm_base`) | ODbL 1.0 | Primary verified source for Kochi 4-zone database (`assets/maps/kochi/*.bin`) |
| **OpenStreetMap Kerala Extract (`.osm.pbf`)** | LOCAL DB PRESENT | Statewide Kerala | 498,245 road ways (widths, lanes, oneway, bridge, unpaved) + 26,870 street nodes | 2026-12-23 | ODbL 1.0 | `assets/maps/roads/*.bin` & `assets/maps/street-nodes.json` |
| **OpenFreeMap / OpenMapTiles** | VERIFIED LIVE | Statewide Kerala | Zoom-14 vector tiles (buildings, water, landuse, landcover, POIs, roads fallback) | Rolling live | ODbL 1.0 / BSD | Background statewide streaming & fallback outside Kochi DB zones |
| **AWS Terrain Tiles (Terrarium)** | VERIFIED LIVE | Statewide Kerala | Zoom 11 (~76 m/px) to Zoom 14 (~9.5 m/px) global elevation composite | Public archive | Public / Joerd attributions | Primary runtime multi-zoom DEM (z14 near, z12 mid, z11 far) |
| **Copernicus DEM GLO-30** | VERIFIED REACHABLE | Statewide Kerala | 30 m Cloud-Optimized GeoTIFF (`Copernicus_DSM_COG_10_N09_00_E076_00_DEM.tif`) | GLO-30 | Copernicus Open License | Documented higher-precision reference (Terrarium z14 already incorporates SRTM/Copernicus-class data) |
| **EOxCloudless Sentinel-2 2025** | VERIFIED LIVE | Statewide Kerala | 10 m cloud-free RGB composite WMTS tiles | 2025 composite | CC BY-NC-SA 4.0 | Used in `world.html` & visual comparison references (non-commercial preview license) |
| **Survey of India / LGD Admin Boundaries** | LOCAL DB PRESENT | Statewide Kerala | 14 districts, 78 taluks (5 approx splits flagged), 16,263 village survey points | 2025 snapshot | Public / ramSeraph mirror | `assets/maps/kerala.geojson`, `assets/maps/settlements.json` |
| **OpenDataKerala / MapKerala** | RESEARCHED | Community Kerala | Community OSM-based local boundaries & civic data | Ongoing | ODbL 1.0 / DBCL | Reflected upstream via OpenStreetMap extract |
| **Kochi Municipal Corp GIS / Master Plan 2040** | RESEARCHED (PDF/STATUTORY) | Kochi Municipal area | Statutory Existing/Proposed Land Use PDFs under LSGD/AMRUT | 2040 plan | Kerala Govt statutory copyright (not open-data shapefiles) | NOT redistributed or scraped; no bulk ODbL/CC shapefile API available |
| **Overture Maps / Microsoft Buildings** | RESEARCHED | Global / India | ML-derived building roofprints (CDLA-Permissive-2.0 / ODbL conflated) | Periodic releases | CDLA / ODbL | Not downloaded in this pass (multi-GB GeoParquet requires DuckDB/pyarrow); OSM Kochi coverage inspected first |

## Honest Limitations
1. **No Official Cadastral Parcels:** Authoritative parcel/survey plot boundaries are not published under an open downloadable API for Kochi. Inferred plot walls/setbacks are explicitly tagged `inferred: true` and are never presented as official property lines.
2. **Missing Building Height/Roof Tags:** Many OSM buildings carry `building=yes` without explicit `height`, `building:levels`, or `roof:shape`. Attributes inferred from neighbors, landuse, POIs, or zone priors are stored separately from verbatim `originalAttributes` with confidence ratings.
3. **DEM Vertical Datum & Urban Canopy:** Terrarium z14 (~9.5 m/px) is a Digital Surface Model (DSM) influenced by tree canopy and buildings; coastal Kochi ground elevation can read 2–13 m ASL locally. Mesh resolution (2.5 m near) exceeds source DEM resolution.
4. **EOX Licensing:** Sentinel-2 EOxCloudless imagery is CC BY-NC-SA 4.0 and must be reviewed before commercial redistribution.
