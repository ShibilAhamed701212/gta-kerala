# GTA Kerala — Vehicle Library Technical Audit Report (`veh2` → `veh3`)

**Date:** 2026-12-25  
**Scope:** All 56 vehicles in `vehicle_library/` vs. raw CC0 1.0 source GLBs (`/tmp/kerala_veh_raw/`)  
**Target:** High-end GTA V-inspired browser automotive quality on 16 GB RAM / 4 GB VRAM hardware.

---

## 1. Executive Summary

| Finding | Count | Status |
|---|---:|---|
| Total vehicles audited | 56 | Complete |
| Raw CC0 GLBs with true **2048×2048 (2K) PBR textures** (baseColor, metallicRoughness, normal) | 56 / 56 | **Wasted in `veh2`** (downscaled to 512px) |
| Vehicles with **18,280–19,984 triangles** | 56 / 56 | Retain base geometry for LOD0 |
| Vehicles needing **complete source replacement** (proportion defects) | 2 | `retro_premier_padmini`, `retro_maruti_omni` |
| Vehicles needing **structural material/rig/LOD upgrade** | 54 | Extract real 2K wheels, clearcoat, glass, interior, LOD1/LOD2 |
| Vehicles ready as-is (`veh2`) | 0 | All lack spinning wheels, clearcoat, glass, interiors, and LODs |

---

## 2. Root-Cause Defects Found in `veh2`

1. **16× Texture Detail Discarded:** `veh2` downscaled every raw `2048×2048` PBR map (`baseColor`, `metallicRoughness`, `normal`) to `512×512`, softening body seams, chrome grilles, headlight lenses, tyre treads, and KSRTC paint graphics.
2. **Non-Rotating Fused Wheel Meshes:** All 56 `veh2` GLBs were single fused meshes (`meshes=1`) with empty `Wheel_*` anchors — wheels did not visually spin or steer during Rapier driving.
3. **Missing Automotive Clearcoat & Reflections:** No `KHR_materials_clearcoat` extension and no HDRI IBL (`scene.environment` was null in both `showroom.html` and `index.html`), causing painted metal and rubber tyres to share the exact same flat roughness shader.
4. **Opaque Flat Windows:** Glass shared the opaque body material without specular transparency, making cabins invisible.
5. **No 3D Interior Cabins:** Driver FPV / Interior inspection saw empty/opaque geometry instead of an RHD dashboard, steering wheel, seats, instrument dial, or Bajaj RE handlebar + fare meter.
6. **No Flush Emissive Lights or Malayalam Bus Signage:** Lights were removed in `veh2` to eliminate floating boxes; KSRTC buses lacked authentic Malayalam destination boards.
7. **No LOD Hierarchy:** No `LOD1` (1K / ~50% tris) or `LOD2` (512px / ~22% tris) existed for AI traffic memory budgets.
8. **Proportion Outliers:**
   - `retro_premier_padmini` (`1960s-luxury-sedan`): `1.46 × 1.07 × 4.05 m` — too low/coupe-like for a Premier Padmini sedan → **REPLACE** with `beige-sedan-car`.
   - `retro_maruti_omni` (`1990s-minivan`): `1.46 × 1.29 × 3.37 m` — too flat for a boxy Maruti Omni van → **REPLACE** with `compact-boxy-minivan`.

---

## 3. Raw Source Quality Snapshot (Key Benchmarks)

| Vehicle ID | Category | Raw Size | Triangles | Raw Maps | Action (`veh3`) |
|---|---|---:|---:|---|---|
| `auto_bajaj_re` | autos | 1,539 KB | 19,616 | 3× 2048px | **Benchmark 1** — Upgrade to 2K, pitch-level, extract 3 wheels + discs, handlebar/fare-meter interior |
| `mod_tata_nexon` | modern_cars | 1,747 KB | 19,084 | 3× 2048px | **Benchmark 2** — Upgrade to 2K clearcoat, reflective glass, extract 4 wheels + calipers, RHD interior |
| `moto_re_bullet` | motorcycles | 2,655 KB | 19,070 | 3× 2048px | **Benchmark 3** — Upgrade to 2K clearcoat tank/chrome, extract 2 wheels + brake discs/calipers |
| `bus_ksrtc_fast` | buses | 2,541 KB | 19,140 | 3× 2048px | **Benchmark 4** — Upgrade to 2K clearcoat, reflective glass, extract 4 wheels, Malayalam destination board + bus seats |
| `retro_premier_padmini` | retro_cars | — | 19,578 | 3× 2048px | **REPLACE** → `beige-sedan-car` |
| `retro_maruti_omni` | retro_cars | — | 19,096 | 3× 2048px | **REPLACE** → `compact-boxy-minivan` |
| Remaining 50 vehicles | all | 1.5–2.9 MB | 18.2–20.0K | 3× 2048px | **UPGRADE** using verified benchmark `veh3` pipeline |

---

## 4. `veh3` Overhaul Architecture

- **Textures:** LOD0 `2048×2048` (`q=86`), LOD1 `1024×1024` (`q=80`), LOD2 `512×512` (`q=74`).
- **Materials:** `KHR_materials_clearcoat` on painted bodywork (`0.90` / `0.09`), matte rubber (`0.90` roughness, zero clearcoat) on extracted wheels, reflective tinted automotive glass (`alphaMode: BLEND`), metallic ventilated brake discs + red calipers, surface-snapped emissive lenses.
- **IBL Lighting:** Offline Poly Haven CC0 1K HDRIs (`studio_small_09_1k.hdr` for showroom, `kloofendal_48d_partly_cloudy_puresky_1k.hdr` for daylight Kerala world) via Three.js `RGBELoader` + `PMREMGenerator`.
- **LOD Streaming:** LRU budget (`maxLod0 = 4`, `maxTraffic = 14`), `lod1` default AI traffic, `lod2` beyond 65 m.
- **Compatibility:** All 56 vehicle IDs, `vehicle_manifest.json` keys, and Rapier3D `DynamicRayCastVehicleController` physics remain 100% compatible.
