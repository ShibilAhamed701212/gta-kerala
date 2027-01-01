"""Let the imported models use their own colours. import_models.py runs it at the end, and it can be run again by itself.

The world draws many copies of a model at once and lets Nanite draw the walls. Unreal only allows a material to be used
like that when it is marked for it, and otherwise shows a grey checkerboard. The importer does not mark them. Most of
its materials are children of a few parents that belong to Unreal, so those parents are copied here and marked.
"""
import unreal

LIBRARY = unreal.EditorAssetLibrary
EDITING = unreal.MaterialEditingLibrary
USES = [unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES, unreal.MaterialUsage.MATUSAGE_NANITE]


def mark(material):
    """See-through materials cannot be used by Nanite, and nothing see-through uses it here."""
    solid = material.get_editor_property("blend_mode") in (unreal.BlendMode.BLEND_OPAQUE, unreal.BlendMode.BLEND_MASKED)
    for use in USES if solid else USES[:1]:
        EDITING.set_material_usage(material, use)
    LIBRARY.save_loaded_asset(material, only_if_is_dirty=False)


def main():
    parents, counts = {}, {"materials": 0, "children": 0, "parents": 0}
    for path in LIBRARY.list_assets("/Game/Kerala", recursive=True):
        if "/Materials/" not in path:
            continue
        asset = LIBRARY.load_asset(path)
        if isinstance(asset, unreal.Material):
            mark(asset)
            counts["materials"] += 1
        elif isinstance(asset, unreal.MaterialInstanceConstant):
            parent = asset.get_editor_property("parent")
            # A child of a child: what has to be marked is the material at the top.
            if not isinstance(parent, unreal.Material):
                unreal.log_warning(f"Kerala colours: {path} has the parent {parent and parent.get_path_name()}")
                parent = asset.get_base_material()
            old = parent.get_path_name()
            if old.startswith("/Game/Kerala/"):
                continue
            if old not in parents:
                wanted = f"/Game/Kerala/Parents/{parent.get_name()}"
                if not LIBRARY.does_asset_exist(wanted) and not LIBRARY.duplicate_asset(old.split(".")[0], wanted):
                    raise RuntimeError(f"could not copy {old}")
                parents[old] = LIBRARY.load_asset(wanted)
                mark(parents[old])
                counts["parents"] += 1
                unreal.log(f"Kerala colours: copied {old}")
            EDITING.set_material_instance_parent(asset, parents[old])
            LIBRARY.save_loaded_asset(asset, only_if_is_dirty=False)
            counts["children"] += 1
    unreal.log(f"Kerala colours: finished, {counts}")


if __name__ == "__main__":
    main()
