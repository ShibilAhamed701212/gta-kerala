# GTA Kerala, the PC game (Unreal Engine 5.9)

The first base of the new game. It is separate from the browser game in the rest of this repository.

**None of this has been built or run in Unreal yet**, because nobody on the project has a PC with Unreal. Expect errors in the first build. The steps for that first test are in [FIRST-TEST.md](FIRST-TEST.md).

## What is written

| Part | What it does | Files in `Source/KeralaGame` |
|---|---|---|
| Player | Walk, run, jump, camera behind the shoulder | `KGCharacter`, `KGCharacterMovement` |
| Car | Springs, tyres, steering, handbrake, get in and out | `KGCar`, `KGCarModel.h` |
| Keys | All keyboard and mouse keys | `KGPlayerController` |
| Online | The host decides where cars are and who sits in them | `KGCar`, `KGGameMode`, `KGPlayerController` |
| World | Hills, water, roads, bridges, the tunnel, plants and buildings, loaded near the players | `KGLand`, `KGWorldModel.h` |
| Layout and light | Reads the layout file, makes the sun, sky and haze, or one flat test street | `KGLayout`, `KGJson.h`, `KGWorldSubsystem` |
| Screen text | Speed, key list, "get in" | `KGHUD` |

Not started: missions, money, police, passengers, traffic, people on the street, sound, saving, menus and swimming. Someone who walks or drives into deep water is put back on dry land.

## What was checked without Unreal

- `Tools/tests/car_test.cpp` drives the car's real formulas on a flat road at 20 to 120 frames a second.
- `Tools/tests/world_test.cpp` builds the real world with the game's own shapes. It checks that the ground has no gaps, that roads are on top of it, that bridges clear the water, that the tunnel is open and that no tree stands on a road. The shapes were also drawn in another 3D viewer.
- The loading code in `KGLand` was compiled against a small stand-in for Unreal and driven along Coconut Highway at 144 km/h with a second player waiting in the town. Both always had ground under them. This says nothing about how it looks or how fast it runs in Unreal.
- `Tools/check_layout.py` checks the layout files for overlaps and mistakes.
- `Tools/prepare_models.py` was run on all 83 buildings in `Models/Buildings`. The map takes their sizes from those files.

## The world

`Content/KeralaData/kerala.json` and the files in `Content/KeralaData/world` are the whole map, 13 by 10 km. They are made by `Tools/build_world.py` from the world design files, so change the design and run that again instead of editing them. Smaller changes, like the pieces of Bekal Fort and shops moved a little to make room, are in `Tools/world-changes.json`. Around Main Road it also reworks the plots: uneven rows, houses behind houses, trees in the yards and open grounds. `town` in that file says how far this reaches.

- Every machine builds its own copy, so none of it is sent over the internet. Host and players need the same files.
- The ground is finest near each player and coarser far away. Buildings appear within about 1.1 km, walls and poles within 300 m, plants within 1.5 km.
- Where a hill street would be too steep to drive, half of the climb is cut into the hill and half is banked up.
- The tunnel is only where the hill is high enough to cover it, about 300 m.
- `Models` holds 66 models for the whole map, with their sources in `Models/index.json`. `Models/Buildings` holds the project's own 78 Main Road shops and the Vypin lighthouse. Their windows become a second mesh called `<name>_glass`. A model that is not imported yet is a plain box or simple tree of the right size.

### How it looks

1. `Tools/get_surfaces.py` downloads 11 photographed surfaces from Poly Haven (CC0): asphalt, soil, grass, sand, paving and plaster.
2. `Tools/make_materials.py` makes the materials from them, each one a short program: the road with its worn paint, the ground, footpaths, water, leaves and bark.
3. `Tools/make_plants.py` makes the palms, trees, grass, poles and lamps as GLB files. Every leaf is real geometry, because that is what Unreal's Nanite draws fastest.
4. `Tools/make_houses.py` builds the houses, shops and flats from walls, windows, balconies and single roof tiles. Each copy gets its own paint and age from its place in the world.
5. `Tools/weather.py` adds rain marks, mould and red dust to the buildings, and paints the houses that repeat in different colours. Run it after every import.
6. The sun, clouds, haze and camera settings are in `AddLight` in `KGWorldSubsystem.cpp`.

`Tools/tests/robot-look.txt` takes pictures from the same places each time, to compare.

## The layout files

`Content/KeralaData/test-street.json` is one small, flat, made-up street that starts faster.

- Distances are in metres. `at` is east, south, up. `faces` is a compass direction: 0 north, 90 east.
- `origin` is the map point that becomes the middle of the Unreal world. With `[6604, 5080]`, points from the world design files can be used as they are.
- Anything with an empty `asset`, or one that is not imported yet, is drawn from simple shapes of the right size. All vehicles are like that for now.
- To use another file, change `LayoutFile` in `Config/DefaultGame.ini`. Host and players need the same file.
- `world` names the folder with the hills, water and roads. Without it the ground is flat and the roads come from the file itself.

To add a building to the test street, put its GLB in `Models/Buildings`, run `python3 Tools/prepare_models.py --sizes`, and copy the sizes into the file.

## Done by hand in the editor

1. Run `Tools/get_surfaces.py` outside the editor, then `Tools/make_materials.py`, `Tools/import_models.py` and `Tools/weather.py` inside it, once each.
2. Optional: add Unreal's own mannequin, then switch it on in `Config/DefaultGame.ini`.

Nothing else. The map, keys, light and settings all come from text files.

## Choices worth knowing

- **Cars run on the host only.** That stops cheating and keeps everyone's view the same. A player far from the host will feel the steering a moment late. If that is annoying in the online test, the next step is to predict the car on the driver's own PC.
- **The cars do not use Unreal's own vehicle system.** That one needs a rigged model and several files made by hand in the editor for every vehicle. Here a vehicle is one line in the street file.
- **No code or files from Unreal are in this folder**, and no other outside code. The files in `Models/Buildings` are the project's own Kerala buildings. The other models are free ones (CC0) or made for this game, as listed in `Models/index.json`, except for two houses that need their makers credited. Their signs show real shop names, which should be settled before the game is released.

## Credits that must be shown with the game

These houses come from Sketchfab under CC BY 4.0. They were made smaller and put on a common scale.

- [Indian house old](https://sketchfab.com/3d-models/indian-house-old-3beb064c1ae841c5beb556b5aa267036) by bhagathartworks
- [Indian house](https://sketchfab.com/3d-models/indian-house-555f84a459d84c6783603d3d78b847c9) by saksham12x
