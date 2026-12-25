# Kerala GTA — Asset Licenses & Attributions

All external assets in `assets/` are legally reusable open-license works (no proprietary Rockstar files or unauthorized archives).

| License / Source | Count | Attribution Required |
| --- | ---: | --- |
| CC-BY 4.0 / CC0 (Khronos glTF Sample Assets) | 2 | Credit Khronos / Cesium / author (CC-BY 4.0) |
| CC0 1.0 (Quaternius Universal Animation Library) | 2 | None required (attribution appreciated) |
| CC0 1.0 (Quaternius via trebeljahr/quaternius-showcase) | 118 | None required (attribution appreciated) |
| CC0 1.0 (Quaternius) | 1 | None required (attribution appreciated) |
| CC0 1.0 (Robj1925/free-sfx-library) | 26 | None required (attribution appreciated) |
| CC0 1.0 (ambientCG) | 29 | None required (attribution appreciated) |
| MIT (Project Config) | 11 | None required (attribution appreciated) |
| MIT (Three.js r160 / Mixamo) | 3 | None required (attribution appreciated) |
| MIT (Three.js r160) | 1 | None required (attribution appreciated) |

## Local Engine Libraries (`vendor/three/`)
- **Three.js r160** (`three.module.min.js`, `GLTFLoader.js`, `DRACOLoader.js`, `SkeletonUtils.js`, `BufferGeometryUtils.js`, Draco WASM decoder): MIT / Apache 2.0.

## Geospatial Data Sources & References
- **OpenStreetMap via Overpass API & Kerala `.osm.pbf` Extract** (`assets/maps/kochi/*.bin`, `assets/maps/kochi/kochi-spatial-db.geojson`, `assets/maps/roads/*.bin`, `assets/maps/street-nodes.json`, `docs/comparisons/reference/*-osm.png`): [ODbL 1.0](https://www.openstreetmap.org/copyright) (© OpenStreetMap contributors).
- **AWS Terrain Tiles (Terrarium z11–z14)** (`assets/maps/kochi/dem_z14/` & runtime elevation): Public dataset — [Mapzen Joerd attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
- **Copernicus DEM GLO-30** (verified reachable backup reference): Free/open Copernicus license (`https://copernicus-dem-30m.s3.amazonaws.com/`).
- **EOxCloudless Sentinel-2 2025 Composite** (`world.html` & `docs/comparisons/reference/*-sentinel.jpg`): [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (© EOX IT Services GmbH · Modified Copernicus Sentinel data 2025). Check licensing terms before commercial redistribution.
- **Survey of India / LGD Admin Boundaries & Village Points** (`assets/maps/kerala.geojson`, `assets/maps/settlements.json`): Public mirror via `ramSeraph/indian_admin_boundaries`.

