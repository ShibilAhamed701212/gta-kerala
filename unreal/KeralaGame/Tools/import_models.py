"""Bring the building models into Unreal. Run it inside the Unreal editor:

    Tools menu > Execute Python Script... > choose this file

It makes /Game/Kerala/Buildings and /Game/Kerala/World from the files in the
Models folder. Running it again replaces them. It takes some minutes.
To bring in only some of them, put their names in KERALA_MODELS before starting Unreal: KERALA_MODELS="juice kannan"
Run with Unreal 5.9 on Linux, without a window, on 1 January 2027.
"""
import json
import os
import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fix_materials  # noqa: E402
import prepare_models  # noqa: E402


MODELS = Path(__file__).resolve().parent.parent / "Models"


def bring_in(folder, name, path):
    """Import one file and make sure its mesh ends up at /Game/Kerala/<folder>/<name>."""
    wanted = f"/Game/Kerala/{folder}/{name}"
    parts = f"/Game/Kerala/{folder}/Parts/{name}"
    library = unreal.EditorAssetLibrary
    for old in (wanted, *(library.list_assets(parts, recursive=True) if library.does_directory_exist(parts) else [])):
        if library.does_asset_exist(old):
            library.delete_asset(old)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(path))
    task.set_editor_property("destination_path", parts)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    # Look in the folder instead of asking the task, because the importer may add folders of its own.
    meshes = [asset for asset in map(library.load_asset, library.list_assets(parts, recursive=True))
              if isinstance(asset, unreal.StaticMesh)]
    if len(meshes) != 1:
        raise RuntimeError(f"expected one mesh from {path.name}, got {len(meshes)}")
    mesh = meshes[0]

    # Walk into the real shape of the building, not a rough box round it.
    body = mesh.get_editor_property("body_setup")
    body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)

    if name.endswith("_glass"):
        # Unreal's Nanite cannot draw see-through surfaces.
        nanite = mesh.get_editor_property("nanite_settings")
        nanite.set_editor_property("enabled", False)
        mesh.set_editor_property("nanite_settings", nanite)

    if not library.rename_loaded_asset(mesh, wanted):
        raise RuntimeError(f"could not move the mesh to {wanted}")


def check_size(folder, name, size):
    """The importer should turn metres into centimetres and x, y, z into x, z, y. The world relies on that."""
    box = unreal.EditorAssetLibrary.load_asset(f"/Game/Kerala/{folder}/{name}").get_bounding_box()
    got = [box.max.x - box.min.x, box.max.y - box.min.y, box.max.z - box.min.z]
    want = [100 * size[0], 100 * size[2], 100 * size[1]]
    if any(abs(a - b) > 3 for a, b in zip(got, want)):
        raise RuntimeError(f"wrong size or direction: got {[round(v) for v in got]}, expected {[round(v) for v in want]}")


def find_models():
    models = [("Buildings", name, path, [b - a for a, b in zip(low, high)]) for name, path, low, high in prepare_models.prepare()]
    index = json.loads((MODELS / "index.json").read_text(encoding="utf-8"))["models"]
    models += [("World", name, MODELS / f"{name}.glb", model["size"]) for name, model in index.items()]
    only = os.environ.get("KERALA_MODELS", "").split()
    return [model for model in models if not only or model[1].removesuffix("_glass") in only]


def main():
    failed = []
    models = find_models()
    with unreal.ScopedSlowTask(len(models), "Importing the Kerala models") as progress:
        progress.make_dialog(True)
        for folder, name, path, size in models:
            if progress.should_cancel():
                break
            progress.enter_progress_frame(1, name)
            try:
                bring_in(folder, name, path)
                check_size(folder, name, size)
                unreal.log(f"Kerala import: {name} is in")
            except Exception as error:  # one bad model should not stop the others
                failed.append(name)
                unreal.log_error(f"Kerala import: {name}: {error}")
    unreal.EditorAssetLibrary.save_directory("/Game/Kerala", only_if_is_dirty=False, recursive=True)
    fix_materials.main()
    if failed:
        unreal.log_error(f"Kerala import: {len(failed)} of {len(models)} did not work: {', '.join(failed)}")
    else:
        unreal.log("Kerala import: finished, all models are in")


main()
