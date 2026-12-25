# Kerala GTA — Browser Performance Guide (50–60 FPS Target · 16 GB RAM / 4 GB VRAM)

- **Alternating Single-Pass Planar Reflections:** At most **one** planar reflection renders per frame — `reflectStreet()` runs near Market Road on even frames (`frames % 4 === 0` when dry), and water reflection (`rt`) runs on odd frames when near water. All reflections are skipped inside the Kochi Safe House interior.
- **Foliage & 14-District Chunk Culling:** Instanced foliage clusters are distance-culled (`320m` Medium / `480m` High / `760m` Ultra) with shadow casting limited to `75–110m`. All 14 Kerala district chunks (`KL-01`..`KL-14`) are lazily constructed on approach and hidden when `> 280m` away.
- **Shadow Map Cadence & Pooled Vectors:** Shadow map redraws throttle to camera movement (`> 0.35m`) or every 2nd frame; per-frame `Vector3` allocations in `frame()` are pre-allocated (`_fDir`, `_fLook`, `_lastCamPos`).
- **Responsive 45-Frame Dynamic Resolution Scaler (DRS):** Monitors rolling average FPS every 45 frames — scales `quality` down toward `0.65×` if FPS drops below `44` and recovers up to `1.0×` when sustained above `56 FPS`.
- **Asset Caching & Draco/1K Budget:** `AssetStreamer` caches GLTF promises, clones rigs via `SkeletonUtils.clone()`, decodes `ferrari.glb` via local Draco WASM (`vendor/three/draco/`), and limits scanned ambientCG PBR maps to `1K-JPG`.
- **Graphics Presets (`Graphics & Audio`):** Default is **`High`** (capped pixel ratio `1.35×`, `1536px` PCFSoft shadows); `Ultra` and `Medium` remain selectable.
