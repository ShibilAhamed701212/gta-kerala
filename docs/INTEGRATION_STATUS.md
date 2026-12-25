# Kerala GTA — Integration Status

- **Total Verified Files in `assets/`:** 193 (77.07 MB)
- **Populated Asset Folders:** 40

| Category Folder | Files | Total Size | Status |
| --- | ---: | ---: | --- |
| `assets/` | 1 | 0.01 MB | Actively Loaded (`manifest.json`) |
| `assets/animations/combat` | 1 | 0.00 MB | Config Ready (Clip Manifest) |
| `assets/animations/interaction` | 1 | 0.00 MB | Config Ready (Clip Manifest) |
| `assets/animations/locomotion` | 2 | 3.86 MB | Library Ready (Verified GLTF) |
| `assets/animations/vehicles` | 1 | 0.00 MB | Config Ready (Clip Manifest) |
| `assets/audio/ambience` | 5 | 0.20 MB | Actively Wired (`waterdrop-ui-click.wav`) |
| `assets/audio/crowd` | 2 | 2.76 MB | Actively Wired (`crowd-clapping.wav`) |
| `assets/audio/footsteps` | 4 | 0.24 MB | Actively Wired (`tone-step-1/2.wav`) |
| `assets/audio/sfx` | 8 | 1.18 MB | Actively Wired (`props-doorbell.wav`, `impact-deep-firm.wav`) |
| `assets/audio/vehicles` | 2 | 0.14 MB | Library Ready (Verified Audio) |
| `assets/audio/weather` | 5 | 2.57 MB | Actively Wired (`cinematic-thunder-big.wav`) |
| `assets/characters/civilians` | 4 | 5.01 MB | Archived on Disk (replaced in-scene by authentic Kerala humans) |
| `assets/characters/clothing` | 2 | 1.53 MB | Archived on Disk |
| `assets/characters/gangs` | 2 | 1.49 MB | Archived on Disk (replaced in-scene by authentic Kerala humans) |
| `assets/characters/pedestrians` | 2 | 1.40 MB | Archived on Disk (replaced in-scene by authentic Kerala humans) |
| `assets/characters/player` | 3 | 4.21 MB | Archived on Disk (replaced in-scene by authentic Kerala avatars) |
| `assets/characters/police` | 2 | 2.73 MB | Archived on Disk (replaced in-scene by authentic Kerala Police khaki SI) |
| `assets/effects` | 1 | 0.00 MB | Config Ready (`weather_presets.json`) |
| `assets/environment/buildings` | 14 | 6.04 MB | Actively Streamed (3 GLBs on Market Road; 11 cached) |
| `assets/environment/props` | 15 | 5.00 MB | Actively Streamed (`Sign_Stop`, `Sign_NoParking`, `Cow`, `ShibaInu`, `Deer`, `Horse`) |
| `assets/environment/roads` | 19 | 0.74 MB | Actively Streamed (`TrafficLight.glb` ×4; 18 cached) |
| `assets/environment/terrain` | 13 | 0.07 MB | Library Ready (Verified GLB) |
| `assets/environment/vegetation` | 15 | 0.81 MB | Library Ready (Verified GLB) |
| `assets/interiors` | 26 | 0.39 MB | Actively Streamed (12 unique GLBs in Kochi Safe House) |
| `assets/maps` | 1 | 0.00 MB | Config Ready (`districts.json`) |
| `assets/materials` | 1 | 0.00 MB | Config Ready (`pbr_materials.json`) |
| `assets/textures/asphalt` | 3 | 3.72 MB | Actively Applied (`NormalGL`, `Roughness` injected into `streetMat` shader uniforms) |
| `assets/textures/grass` | 4 | 5.80 MB | Library Ready (Verified PBR) |
| `assets/textures/pavers` | 4 | 4.54 MB | Actively Applied (`NormalGL` injected into `streetMat` shader uniforms) |
| `assets/textures/plaster` | 3 | 3.14 MB | Actively Applied (`Color`, `NormalGL`, `Roughness` in Kochi Safe House) |
| `assets/textures/rock` | 4 | 5.19 MB | Library Ready (Verified PBR) |
| `assets/textures/roof` | 4 | 1.90 MB | Preloaded (`Color.jpg`) |
| `assets/textures/sand` | 4 | 4.53 MB | Library Ready (Verified PBR) |
| `assets/textures/wood` | 3 | 0.83 MB | Actively Applied (`Color`, `NormalGL`, `Roughness` in Kochi Safe House) |
| `assets/ui` | 1 | 0.00 MB | Config Ready (`hud_icons.json`) |
| `assets/vehicles/autos` | 1 | 0.00 MB | Config Ready (`kerala_auto.json`; procedural mesh active in `index.html`) |
| `assets/vehicles/bikes` | 1 | 0.00 MB | Config Ready (`kochi_scooter.json`; procedural scooters active in `index.html`) |
| `assets/vehicles/boats` | 5 | 0.25 MB | Actively Streamed (`BoatWSail`, `Boat`, `CruiseShip`, `Lifeboat`) |
| `assets/vehicles/buses` | 1 | 0.00 MB | Config Ready (`ksrtc_express.json`; procedural KSRTC bus active in `index.html`) |
| `assets/vehicles/cars` | 3 | 6.78 MB | Actively Drivable (`ferrari.glb` bound to `privateCar` with real wheels) |

## Browser QA Verification Notes

- **Console errors:** `0` across Market Road, Avatar switching, Safe House interior, Missions panel, and Alappuzha overlook.
- **Failed HTTP requests:** `0` on clean load (`HTTP 200`/`304` for all streamed GLBs, Draco decoder WASM, scanned PBR textures, and CC0 audio; `favicon.ico` ignored).
- **Bugs caught & fixed during QA:**
  1. `Soldier.glb` / Z-up rigged GLB scaling (~7–10× oversized) — fixed in `src/kerala-openworld.js` `AssetStreamer.normalizeToHeight()` by updating hierarchy/skeleton matrices and measuring true skinned world-space vertices via `applyBoneTransform()`.
  2. Kochi Safe House chase camera clipping outside rear wall on entry — fixed by adding interior wall-bounds boom clamping in `index.html` `followPlayer()` and setting interior entry yaw/pitch/follow and player wall bounds in `src/kerala-openworld.js`.
  3. Procedural hero shoulder caps slightly puffy — smoothed/tucked in `index.html`.
  4. `Soldier.glb` avatar facing backward (`rotY: 0`) and static Quaternius rigs (`Worker`, `Farmer`, `Casual`) in T-pose — fixed with `rotY: 0` on Soldier and relaxed arm bone rotation + subtle stride swing for animation-less Quaternius rigs.
- **Observed FPS (`ULTRA` preset in sandboxed software/GPU webview):** `15–30 FPS` on Market Road, `20–30 FPS` at Alappuzha overlook, `57–60 FPS` inside Kochi Safe House.
