"""Let the imported models use their own colours. import_models.py runs it at the end, and it can be run again by itself.

The world draws many copies of a model at once and lets Nanite draw the walls. Unreal only allows a material to be used
like that when it is marked for it, and otherwise shows a grey checkerboard. The importer does not mark them. Most of
its materials are children of a few parents that belong to Unreal, so those parents are copied here and marked.
"""
import unreal

LIBRARY = unreal.EditorAssetLibrary
EDITING = unreal.MaterialEditingLibrary
USES = [unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES, unreal.MaterialUsage.MATUSAGE_NANITE,
        unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH]


def mark(material):
    for use in USES:
        EDITING.set_material_usage(material, use)
    LIBRARY.save_loaded_asset(material, only_if_is_dirty=False)


def ours(material, copies):
    """Our own copy of one of Unreal's materials, and of the parents above it, with the uses marked."""
    old = material.get_path_name()
    if old.startswith("/Game/Kerala/"):
        return material
    if old not in copies:
        wanted = f"/Game/Kerala/Parents/{material.get_name()}"
        # Keep a copy from an earlier run. Deleting it would leave the models that use it without colours.
        if not LIBRARY.does_asset_exist(wanted) and not LIBRARY.duplicate_asset(old.split(".")[0], wanted):
            raise RuntimeError(f"could not copy {old}")
        copy = copies[old] = LIBRARY.load_asset(wanted)
        if isinstance(copy, unreal.Material):
            mark(copy)
        else:
            EDITING.set_material_instance_parent(copy, ours(copy.get_editor_property("parent"), copies))
            LIBRARY.save_loaded_asset(copy, only_if_is_dirty=False)
        unreal.log(f"Kerala colours: copied {old}")
    return copies[old]


def dress_plants():
    """The plants, poles and houses from make_plants.py and make_houses.py get the surfaces from make_materials.py."""
    ours_now = {"KGLeaf": "Leaf", "KGBark": "Bark", "KGConcrete": "Concrete", "KGWall": "Wall", "KGTile": "Tile",
                "KGJoinery": "Joinery", "KGGlass": "Glass"}
    for path in LIBRARY.list_assets("/Game/Kerala/World", recursive=False):
        mesh = LIBRARY.load_asset(path)
        if not isinstance(mesh, unreal.StaticMesh):
            continue
        changed = False
        for index, slot in enumerate(mesh.static_materials):
            names = {str(slot.material_slot_name), slot.material_interface.get_name() if slot.material_interface else ""}
            wanted = next((ours_now[name] for name in names if name in ours_now), None)
            if wanted and LIBRARY.does_asset_exist(f"/Game/Kerala/{wanted}"):
                mesh.set_material(index, LIBRARY.load_asset(f"/Game/Kerala/{wanted}"))
                changed = True
                if wanted == "Leaf":
                    # Far away, leaves that become too small to draw are made wider instead of vanishing.
                    nanite = mesh.get_editor_property("nanite_settings")
                    nanite.set_editor_property("enabled", True)
                    nanite.set_editor_property("shape_preservation", unreal.NaniteShapePreservation.PRESERVE_AREA)
                    mesh.set_editor_property("nanite_settings", nanite)
        if changed:
            LIBRARY.save_loaded_asset(mesh, only_if_is_dirty=False)
            unreal.log(f"Kerala colours: dressed {mesh.get_name()}")


def main():
    dress_plants()
    copies, marked, moved = {}, 0, 0
    for path in LIBRARY.list_assets("/Game/Kerala", recursive=True):
        if "/Materials/" not in path and "/Parents/" not in path:
            continue
        asset = LIBRARY.load_asset(path)
        if isinstance(asset, unreal.Material):
            mark(asset)
            marked += 1
        elif isinstance(asset, unreal.MaterialInstanceConstant):
            parent = asset.get_editor_property("parent")
            if parent is None:
                raise RuntimeError(f"{path} has lost its parent")
            if ours(parent, copies) != parent:
                EDITING.set_material_instance_parent(asset, copies[parent.get_path_name()])
                LIBRARY.save_loaded_asset(asset, only_if_is_dirty=False)
                moved += 1
    unreal.log(f"Kerala colours: finished, {marked} marked, {moved} moved to {len(copies)} parents of our own")


if __name__ == "__main__":
    main()
