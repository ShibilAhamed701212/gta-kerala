# Kerala world flight

Open [world.html](http://localhost:8001/world.html) from the project server. The camera hash records zoom, latitude, longitude, bearing and pitch. Use the original Game link for the separate fictional street simulation. Its player, missions and physics do not run on the geographic map.

## Coverage

The [Kerala Government Diary](https://gad.kerala.gov.in/sites/default/files/2025-Govt-Diary.pdf#page=192) lists 38,863 km², 14 districts and 78 taluks. District polygons before simplification total 38,869.96 km² on WGS84, about 0.018% higher. The aggregate agreement does not validate local lines. This is a game map, unsuitable for cadastral use.

Rebuild assets/maps/kerala.geojson with Python, Shapely 2.1 and pyproj. From [subdistricts](https://github.com/ramSeraph/indian_admin_boundaries/releases/tag/subdistricts) and [blocks](https://github.com/ramSeraph/indian_admin_boundaries/releases/tag/blocks), extract the GeoJSONL archives and run

    python3 scripts/kerala-boundaries.py LGD_Subdistricts.geojsonl SOI_Subdistricts.geojsonl LGD_Blocks.geojsonl

The LGD snapshot contains 76 Kerala polygons. In [Palakkad](https://palakkad.nic.in/en/villages/) the Attappadi block supplies a proxy split from Mannarkad. [Thrissur](https://thrissur.nic.in/en/taluk7/) has seven taluks. The SOI Chalakudy geometry includes unrelated coastal areas. The eastern LGD polygon labelled Mukundapuram matches the eastern SOI Chalakudy area. The western polygon labelled Kodungallur corresponds to SOI Mukundapuram. Mathilakam block approximates the Kodungallur portion within it. Five affected taluks carry the approximation flag. Other lines also reflect their source dates and rendering simplification. Districts are dissolved from the same set. Camera destinations use interior points, not taluk office coordinates.

## Runtime geography

MapLibre GL JS 5.15.0 (license in vendor/maplibre) uses Web Mercator, metric ground scale and terrain at 1×. [Mapzen terrain attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) covers the [AWS Terrarium elevation tiles](https://registry.opendata.aws/terrain-tiles/). DEM resolution and canopy height affect apparent elevations. [OpenFreeMap](https://openfreemap.org/) serves OpenMapTiles from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Buildings follow mapped footprints and available render heights, with estimated heights and schematic colors. Missing structures, facade detail and interiors are not reconstructed.

EOxCloudless by EOX IT Services GmbH, modified Copernicus Sentinel data 2025, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), from [EOX WMTS metadata](https://tiles.maps.eox.at/wmts/1.0.0/WMTSCapabilities.xml). The personal preview combines color-adjusted imagery with terrain shading. Check [EOX licensing](https://cloudless.eox.at/documentation/license) before commercial distribution. This is a satellite composite, not a live feed. Every district uses the same layer settings. Source detail varies. Streaming requires connectivity and tiles can sharpen during flight.

## Third-person mode

Walk here opens roam.html using the flight center. World map or M returns to the character's coordinates. The local Three.js renderer uses the Kerala character pack, Terrarium elevation, and OpenFreeMap zoom 14 vector tiles decoded with the vendored Pbf and VectorTile modules. The walkable frame uses metres at the starting latitude. For long trips, use the map to recenter the projection. Spawn selection prefers a nearby street and searches for dry ground if needed.

WASD walks, Shift sprints, C crouches, Space jumps, drag or Q/E rotates the camera, the wheel changes follow distance and R respawns. The minimap faces north. Building footprints, water polygons, steep slopes and trunks block movement. Roads, façades, roofs and planting are stylized interpretations. Elevation is interpolated from a coarse grid, so small slopes and bridge decks are approximate. The on-foot scene is independent of the older street missions.

## Statewide locality and building detail

Use Explore Kerala to search for a village or locality with two or more letters. The index contains 16,263 named survey points assigned to the 78 game taluk polygons. Source names, alternate spellings and duplicates come from the [Survey of India village point layer](https://github.com/ramSeraph/indian_admin_boundaries/releases/tag/villages). They include landmarks and hamlets. These points do not define official village boundaries. Rebuild with `python3 scripts/settlements.py SOI_VILLAGE_POINT.geojsonl`.

In walking mode, Nearby searches named OpenStreetMap points within 1,400 metres on loaded tiles. The list shows up to 60 nearest matches. Select a place to see direction and straight-line distance, or use Travel here. The [OpenMapTiles schema](https://openmaptiles.org/docs/schema/) supplies building polygons, POIs, land cover and land use. Point-in-polygon matches get a mapped footprint label. Clear plots can receive an estimated building at the POI, while other records remain points. A point inside a polygon does not verify occupancy. Sign orientation, storeys, glazing, poles, roof type and architectural details are generated. No assumption is made about current operating status or interior access. The separate SSA / IT@School CSV was not merged because of limited coverage and uncertain reuse terms.

Run `node scripts/audit-places.mjs` to regenerate [the sample report](taluk-samples.csv). This checks one zoom-14 tile at each taluk target. The sample counts include tile clipping and buffers. These are neither statewide totals nor counts of unique places. Sample points in forests may have no mapped buildings. The same runtime processes unsampled tiles, with varying source coverage.

## Road geometry, weather and street life

The on-foot renderer loads a local road layer from [OpenStreetMap France’s Kerala extract](https://download.openstreetmap.fr/extracts/asia/india/kerala-latest.osm.pbf), dated 23 December 2026. The derived road database under assets/maps/roads is © OpenStreetMap contributors, available under [ODbL 1.0](https://www.openstreetmap.org/copyright). Rebuild with Python and osmium via `python3 scripts/roads.py kerala-latest.osm.pbf`. The .bin files are gzip JSON, with 16 subtiles per file. Coordinates are stored at 1/32768 of a zoom-14 tile. The local data retains names, classes, one-way direction, bridge, unpaved and ramp flags, widths and lanes. If the local data is unavailable, OpenFreeMap geometry provides the fallback.

The 498,245 accepted ways include paths. Of these, 3,967 had usable width or carriageway width tags, 19,346 more supplied lane counts and 474,932 used class estimates. Mapped widths may themselves be estimates. The game uses approximate lane and shoulder widths where needed and indicates the source near the player. The aerial map remains an independent vector overview.

Footprints near roads are cut back to keep the carriageway clear. Tiny remnants may be omitted. This can change the displayed outline. Generated awnings, bridges, intersections and tile seams may still have local inaccuracies. To test, run `node scripts/road-check.mjs` with Node 22+ and curl. The [sample report](road-clearance.csv) checks one tile per taluk. It samples exterior and interior wall edges at intervals up to one metre against road centreline segments and half widths. It excludes generated decoration, inferred new buildings and adjoining tiles. Processed near roads counts candidate footprints passed through clipping, including unchanged results.

Weather is simulated. Automatic mode cycles over 220 seconds. Manual modes are clear, monsoon, mist and cloudy. Wetness persists as roads dry and affects movement and braking. Traffic drives on the left and includes five Kerala vehicle types (auto-rickshaws, KSRTC buses, cars, scooters, and commercial delivery tempos) routed by road width and zone context, alongside zone-aware Kerala 100 sculpted GLB pedestrians. URL query flags `clear=1`, `day=1`, and `shot=4` select clear daylight and aerial overview modes.

## Kochi 4-Zone Verified Reconstruction & Audit

Four real-world Kochi reference zones are backed by a live Overpass OpenStreetMap spatial database (`assets/maps/kochi/*.bin`, `zones-meta.json`, `kochi-spatial-db.geojson`, 8,555 verified features) and AWS Terrarium zoom-14 elevation tiles:
- **Fort Kochi** (`9.96580° N, 76.24280° E`) — colonial heritage quarter, warehouses, rain-tree avenues.
- **Mattancherry & Jew Town** (`9.95770° N, 76.25980° E`) — dense historic shophouses, spice warehouses, courtyards.
- **Ernakulam Market & Broadway** (`9.97592° N, 76.28046° E`) — dense commercial streetwalls, bilingual signboards, markets.
- **Panampilly Nagar** (`9.96000° N, 76.29500° E`) — planned modern residential grid, villas, apartments, compound walls, solar PV.

Unified coordinates (`src/geo-coords.js`), dynamic district/taluk/zone locality resolution (`src/locality-resolver.js`), multi-zoom DEM & hydrology (`src/terrain-hydro.js`), parcel boundaries (`src/parcels.js`), and biome-aware Kerala vegetation (`src/vegetation.js`) power `roam.html`. Run `node world/validation/world-audit.js` for the 9-module audit (`docs/world-audit-report.json`), `node scripts/facade-check.mjs` for 156 architectural cases, and open [docs/comparisons/index.html](comparisons/index.html) / [VISUAL_COMPARISON_REPORT.md](VISUAL_COMPARISON_REPORT.md) for side-by-side reference vs in-game comparisons.
