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
| Street builder | Builds ground, roads, buildings and sunlight from a data file | `KGLayout`, `KGWorldSubsystem` |
| Screen text | Speed, key list, "get in" | `KGHUD` |

Not started: missions, money, police, passengers, traffic, people on the street, sound, saving, menus, hills and water.

## What was checked without Unreal

- `Tools/tests/car_test.cpp` drives the car's real formulas on a flat road at 20 to 120 frames a second.
- `Tools/check_layout.py` checks the street file for overlaps and mistakes.
- `Tools/prepare_models.py` was run on all seven buildings, and the results were opened in another 3D viewer.

## The street file

`Content/KeralaData/test-street.json` is a made-up street for testing. It is not the map.

- Distances are in metres. `at` is east, south, up. `faces` is a compass direction: 0 north, 90 east.
- `origin` is the map point that becomes the middle of the Unreal world. With `[6604, 5080]`, points from the world design files can be used as they are.
- Anything with an empty `asset`, or one that is not imported yet, is drawn from simple shapes of the right size. All vehicles are like that for now.
- To use another file, change `LayoutFile` in `Config/DefaultGame.ini`. Host and players need the same file.
- The ground is flat. Hills need the landscape to be imported in the editor, and the builder does not handle that yet.

To add a building, add its GLB to `Tools/models.json`, run `python3 Tools/prepare_models.py --sizes`, and copy the sizes into the street file.

## Done by hand in the editor

1. Run `Tools/import_models.py` once, to bring in the buildings.
2. Optional: add Unreal's own mannequin, then switch it on in `Config/DefaultGame.ini`.

Nothing else. The map, keys, light and settings all come from text files.

## Choices worth knowing

- **Cars run on the host only.** That stops cheating and keeps everyone's view the same. A player far from the host will feel the steering a moment late. If that is annoying in the online test, the next step is to predict the car on the driver's own PC.
- **The cars do not use Unreal's own vehicle system.** That one needs a rigged model and several files made by hand in the editor for every vehicle. Here a vehicle is one line in the street file.
- **No code or files from Unreal are in this folder**, and no other outside code. The seven buildings come from this repository. Their signs show real shop names, which should be settled before the game is released.
