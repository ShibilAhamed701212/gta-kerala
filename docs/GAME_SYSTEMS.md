# GTA Kerala — Open-World Gameplay Systems

The game integrates five interconnected systems across `index.html` and `src/kerala-openworld.js`:

1. **Living Kerala World (`buildKeralaHuman`, `updateResidents`, `moveTraffic`, `animals`)**
   - Authentic Kerala characters built with SSS Malayali skin, cloth PBR textures, sculpted hair, and traditional/official attire:
     - **SI Rajesh (`Kerala Police`)** — khaki uniform shirt, twin buttoned pockets, red/navy shoulder epaulettes with brass rank pips, Sam Browne leather cross-belt & waist belt, peaked khaki cap with navy band/gold braid/emblem, mustache, and aviator sunglasses.
     - **Maya Chechi (`maya`)** — cream-white Kerala Kasavu Saree with metallic gold border & pleated pallu, maroon blouse, bindi, gold jhumkas, and low kondai bun adorned with white jasmine (`mullappoo`).
     - **Suresh (`auto_driver`)**, **Leela**, **Anu**, **Jose**, and Market Road locals with daily schedules (work, lunch, evening home, rain shelter with umbrellas).
   - Non-Kerala / cartoon GLBs (`Soldier.glb`, `Michelle.glb`, `Casual2.glb`, `Worker.glb`, `Farmer.glb`, `Casual.glb`, `ShibaInu.glb`) are **no longer spawned** on Market Road or in the character selector (kept archived in `assets/`).
   - Traffic AI with lane following, headway braking, horn reactions (`H`), glowing traffic lights (`TrafficLight.glb`), bilingual **KSRTC Express Bus** (`KSRTC · കെ.എസ്.ആർ.ടി.സി`), **Kerala Auto-Rickshaws**, and the drivable **Ferrari GT (`ferrari.glb`)**.
   - Indian cattle (`Cow.glb`) and wildlife (`Deer.glb`) streamed per district.

2. **Player Simulation (`walk`, `drive`, Character Switcher, Weapons & Combat)**
   - Clean GTA street protagonist default (**Arjun · Kochi Street** — dark linen shirt + gold-bordered Kasavu Mundu, backpack hidden by default), plus instant switching to **Arjun · Kochi Casual (Shirt & Jeans)**, **SI Rajesh · Kerala Police**, or **Maya · Kerala Kasavu Saree**.
   - Weapons: **`1` Fists**, **`2` Kerala Police Lathi** (rendered in right hand).
   - Real melee combat (`G` or quick Left-Click): hits nearby NPCs (`< 2.1–2.65m`), triggers `impact-deep-firm.wav`, hit stagger, panic flee AI (`4.6 m/s`), Malayalam panic line, street cash drop (`+₹15` / `+₹30`), and Wanted Level escalation.
   - **100% drivable Draco `ferrari.glb`** bound to `privateCar` with real `wheel_fl`/`fr`/`rl`/`rr` spin & steering pivots (~158 km/h top speed), handbrake drift (`Space`) with skidmarks, horn (`H`), and car radio (`Q`).

3. **World Simulation (`lighting`, `sky`, `water`, `updatePolice`, `CC0AudioPlayer`)**
   - Default launch directly into **Kochi Market Road** at golden hour (`16:35`) on **`HIGH`** preset (smooth FPS default; `Ultra`/`High`/`Medium` selectable).
   - Fixed canopy foliage shader (eliminating blown-out white leaf clusters for deep Malabar greens).
   - Live scanned ambientCG 1K PBR texture maps (`Asphalt012_1K-JPG_NormalGL/Roughness`, `PavingStones092_1K-JPG_NormalGL`) injected directly into `streetMat`'s live shader uniforms.
   - **5-Star Wanted System (`★`–`★★★★★`)** with marked **`KERALA POLICE · കേരള പോലീസ്`** SUV pursuit (flashing red/blue HDR lightbar & wet-asphalt siren reflections) and `BUSTED` splash / fine / respawn handling.

4. **Real Playable Missions & Enterable Safe House (`KeralaOpenWorld`)**
   - **NO instant-cash fake mission buttons.** Three real playable missions with pulsing 3D checkpoint beacons, live minimap GPS blips/route lines, countdown timers, distance readouts, and `MISSION PASSED` / `MISSION FAILED` splashes:
     - **Kochi Street Rush** — timed 5-checkpoint vehicle loop (`75s`, `+₹350`, `+80 Respect`).
     - **Grand Theft Ferrari** — steal the parked red `ferrari.glb`, trigger 2-star Kerala Police pursuit, outrun them or reach the Safe House (`+₹600`, `+150 Respect`, unlocks Ferrari GT).
     - **Chai & Spice Express** — pickup at Leela's Chai Stall -> timed delivery to Jose's Dropoff (`+₹220`, `+55 Respect`).
   - **Overhauled Kochi Safe House Interior** (`Wood099` teakwood floor, `Plaster001` walls, baseboards, north-wall golden daylight window & curtains, rotating 3-blade Kerala ceiling fan, 12 real `house_interior_pack` GLBs). Entering restores Health to `100%` and clears Wanted Level if out of police line-of-sight.
   - Persistent `localStorage` saves (`kerala.spiceRun.v1`, `kerala.gfx.v1`, `kerala.avatar.v2`, `kerala.openworld.v2`).

5. **World Streaming (`AssetStreamer`)**
   - District-based lazy GLB & 1K PBR texture streaming across 8 Kerala districts (`assets/maps/districts.json`) with Draco decoding (`vendor/three/draco/`) and distance culling.

6. **All 14 Districts of Kerala (`src/kerala-districts.js`)**
   - Full `KL-01` (Thiruvananthapuram) through `KL-14` (Kasaragod) world network using compressed open-world coordinates (~1:100 scale for Float32 WebGL stability) with authentic real-world highway odometer distances (km), bilingual Malayalam/English welcome arches, distinct 3D landmarks (Padmanabhaswamy Gopuram, Tangasseri Lighthouse, Sabarimala Steps, Idukki Arch Dam, Thrissur Pooram Arch, Palakkad Fort, Malappuram Sevens Football Pitch, Kozhikode SM Street/Pier, Wayanad Viewpoint, Kannur Fort, Bekal Sea Fort), and interactive **14-District Tactical Map (`M`)**.
   - **Kochi (`KL-07`) Service Buildings:** Bharat Petrol Bunk, Kochi Auto Works (*Pay 'n' Spray*), Kochi General Hospital, and Kochi Central Police HQ.

7. **San Andreas Systemic Logic (`src/kerala-sanandreas.js`, `kerala.sa.v1`)**
   - **RPG Stats & Survival:** Health, Armor, Stamina, Hunger/Energy, Driving/Combat/Stamina Skills (`1.0–10.0`), and Criminal Rating (*Kochi Street Rookie* → *King of Kerala*).
   - **Traffic & Vehicle Logic:** Real traffic **Carjacking** (`E` near any passing sedan, auto, or KSRTC bus), Fuel consumption, Engine HP, hood smoke below `35% HP`, crash damage to player Armor/HP, **Bharat Petrol Bunk** refuel (`-₹50`), **Pay 'n' Spray** repair/respray/clear heat (`-₹100`), red-light & speeding enforcement near SI Rajesh, and **2-unit Kerala Police SUV flanking** at `3★–5★`.
   - **4-Slot Weapons (`1`–`4`):** Fists, Kerala Police Lathi, **Stun Taser** (cyan electric beam up to `9m`), and **Night Flare** (dynamic light).
   - **Gang Turf Wars & Side Jobs:** 3-wave rival crew turf wars (`Harbour Syndicate`, `Malabar Riders`, `Ghat Runners`) flipping districts on the 14-District Map (`+₹400`, `+200 Respect`, `₹150/district` passive income), **Auto/Taxi Fare Mode** (`CapsLock`), **Vigilante Police Mode** (`+₹200`), **Malabar Biriyani** energy restore, and **14-District Commodity Trade Exchange** (Pepper, Cardamom, Cashew, Coir, Tea, Banana Chips).
