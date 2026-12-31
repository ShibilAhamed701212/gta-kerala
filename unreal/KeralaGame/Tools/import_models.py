"""Bring the building models into Unreal. Run it inside the Unreal editor:

    Tools menu > Execute Python Script... > choose this file

It makes /Game/Kerala/Buildings. Running it again replaces them.
NOT TESTED YET: nobody has run this in Unreal.
"""
import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare_models  # noqa: E402


def bring_in(name, path):
    """Import one file and make sure its mesh ends up at /Game/Kerala/<folder>/<name>."""
    wanted = f"/Game/Kerala/Buildings/{name}"
    parts = f"/Game/Kerala/Buildings/Parts/{name}"
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(path))
    task.set_editor_property("destination_path", parts)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    # Look in the folder instead of asking the task, because the importer may add folders of its own.
    library = unreal.EditorAssetLibrary
    meshes = [asset for asset in map(library.load_asset, library.list_assets(parts, recursive=True))
              if isinstance(asset, unreal.StaticMesh)]
    if len(meshes) != 1:
        raise RuntimeError(f"expected one mesh from {path.name}, got {len(meshes)}")
    mesh = meshes[0]

    # Walk into the real shape of the building, not a rough box round it.
    body = mesh.get_editor_property("body_setup")
    body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)

    if library.does_asset_exist(wanted):
        library.delete_asset(wanted)
    if not library.rename_loaded_asset(mesh, wanted):
        raise RuntimeError(f"could not move the mesh to {wanted}")


def check_size(name, low, high):
    """The importer should turn metres into centimetres and x, y, z into x, z, y. The street relies on that."""
    box = unreal.EditorAssetLibrary.load_asset(f"/Game/Kerala/Buildings/{name}").get_bounding_box()
    got = [box.min.x, box.min.y, box.min.z, box.max.x, box.max.y, box.max.z]
    want = [100 * v for v in (low[0], low[2], low[1], high[0], high[2], high[1])]
    if any(abs(a - b) > 2 for a, b in zip(got, want)):
        raise RuntimeError(f"wrong size or direction: got {[round(v) for v in got]}, expected {[round(v) for v in want]}")


def main():
    failed = []
    models = prepare_models.prepare()
    with unreal.ScopedSlowTask(len(models), "Importing the Kerala models") as progress:
        progress.make_dialog(True)
        for name, path, low, high in models:
            if progress.should_cancel():
                break
            progress.enter_progress_frame(1, name)
            try:
                bring_in(name, path)
                check_size(name, low, high)
                unreal.log(f"Kerala import: {name} is in")
            except Exception as error:  # one bad model should not stop the others
                failed.append(name)
                unreal.log_error(f"Kerala import: {name}: {error}")
    unreal.EditorAssetLibrary.save_directory("/Game/Kerala", only_if_is_dirty=False, recursive=True)
    if failed:
        unreal.log_error(f"Kerala import: {len(failed)} of {len(models)} did not work: {', '.join(failed)}")
    else:
        unreal.log("Kerala import: finished, all models are in")


main()
