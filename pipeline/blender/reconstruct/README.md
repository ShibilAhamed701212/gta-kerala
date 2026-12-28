# Rebuilding real Kasaragod buildings from street photographs

Each building is modelled individually in Blender from its own photographs. There are no whole-building templates.
The aim: someone who knows MG Road sees the photo and the model side by side and recognises the same building.

## Where things are

| What | Where |
|---|---|
| Worked examples, complete | `sites/sbi/`, `sites/cycle/` (three photos solved together), `sites/reflex/` |
| Buildings to do | `sites/sulson/`, `sites/salco/`, `sites/aramana/`, `sites/silks/`, `sites/beauty/`, `sites/aishwarya/`: read `site.json` first |
| Delivered in pull request 4 | `setharam`, `maharaja`, `kannan` |
| Being done elsewhere, do not touch | every other folder in `sites/`, and `malabar.py`, `outfit.py`, `krishna.py`, `bismi.py` |
| Reference photographs, 1211 x 908 | `runs/kasaragod/reconstruction/refs/`, with credits |
| Footprints (longitude, latitude), heights, shop names | `mg-road-footprints.json` |
| Modelling functions: boxes, tubes, lettering, glazing, export | `arch.py` |
| Finished GLBs and textures | `assets/maps/towns/kasaragod/buildings/` |

## Steps for one building

1. **Landmarks.** Enlarge the photograph and read pixel positions of corners that are clearly visible. Write `sites/NAME/landmarks.json` (see SBI's). The front runs along x to the viewer's right, y goes into the building, z is up, in metres. Fix the scale with the length of the street-facing edge of the footprint.
2. **Camera.** `python3 calibrate.py --site NAME`. Aim for an error under 8 pixels. If one point is far worse than the rest, it was misread or is not on the plane you assumed.
3. **Measure.** `python3 probe.py --site NAME PHOTO y u,v u,v ...` turns pixels into metres on the plane at depth y. `triangulate.py` places a point seen in two photographs. Measure everything before modelling it.
4. **Model.** `sites/NAME/build.py`, following `sites/sbi/build.py`. Real geometry for frames, doors, shutters, canopies, columns, railings, sign boxes and steps. Raised letters are geometry. Printed boards go in `sites/NAME/signs.mjs`. End with `b.finish(G)`, where G is the pavement level.
5. **Check elements.** `sites/NAME/elements.json` holds the pixel boxes of named elements, read from the photograph and never from the render, plus masks over people, vehicles, umbrellas and stalls.
6. **Build and check.** `./build_site.sh NAME`, then open `runs/kasaragod/reconstruction/reports/PHOTO-sheet.jpg` and look at it. Fix what differs and repeat.

## Rules

- The limits in `compare.py` are fixed. Do not change them, `arch.py`, or any shared file to make a building pass. A building that cannot pass is reported as partial, with the reason.
- A pass is not enough if the side-by-side looks generic. Compare by eye as well.
- Photographs are references only. Never use one, or a crop of one, as a texture.
- Read shop names from the photographs. Do not invent names. Leave out telephone and tax numbers.
- Put the detail into the front. Where a photograph also shows a side, a corner or a back, match that too. Guess only what no photograph shows: keep it plain, and list it as a guess.
- Do not trace or measure Google Maps, Street View or Earth.
- Plain opaque colours are merged into at most three materials when the GLB is written, so use as many as the building needs.
- Budget for each building: up to about 50,000 triangles near and 10,000 far.

## On a machine without a graphics card

`setup_linux.sh` installs Blender 5.3.1, fonts, Python packages and headless Chromium. Then use:

    export KSD_ENGINE=cycles CI_CHROMIUM=1

`KSD_ENGINE=cycles` renders on the processor. It was tested on macOS, where SBI took about a minute. The Linux setup works on a Codex cloud machine: Blender 5.3.1 ran and SBI passed there.
`KSD_SAMPLES=16` is quicker. On Linux, `arch.py` replaces macOS fonts with the nearest installed open font and prints what it chose, so pick a close match. Do not add font files to the repository unless they are under an open licence, with the licence beside them.

Credits: photographs are from Mapillary contributors, CC BY-SA 4.0. Footprints are from OpenStreetMap contributors (ODbL 1.0) and Google Open Buildings (CC BY 4.0). The wall and paving textures are drawn by `textures.py`. The sky used for test renders is from Poly Haven (CC0).
