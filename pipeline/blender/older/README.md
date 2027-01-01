# Better versions of older MG Road buildings

`<name>/build.py` are the edited scripts for Aramana, Setharam, Vinayaka and Kannan. They use `arch.py` and the textures from the
branches `mg-road/sulson-through-aishwarya`, `mg-road/setharam-maharaja-kannan` and `mg-road/vinayaka`: check one out, copy the
folder over `pipeline/blender/reconstruct/sites/<name>`, and put `fill.py` in `~/hand/wt`. In `arch.py`, `finish()` returned
straight after the export (environment value `QUICK`), and `row.py` made the library files and the photo comparisons.

- `fill.py`: stocked shop rooms, baskets, hanging goods.
- `row.py`, `go.sh`: build, move into the library layout, draw through the photo's camera.
- `tiledshop/`: the gabled shop beside Cycle Company, complete on its own.
- `ikkas/`, `monarch/`, `kg2/`, `juice/`: edited scripts for these blocks. Their base (`arch.py`, textures, sign pictures) is the Blender
  pack from the Mac, `buildings/mac-packs/2-blender.tar.gz` in the project files. `kit.py` is that pack's copy with one fix: stain
  flecks no longer share one plane, which drew them black.
