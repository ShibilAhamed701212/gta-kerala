"""Make the paints for the ground, roads and water. Run it inside the Unreal editor, like import_models.py.

/Game/Kerala/Paint   a dull surface with small and large patches, so that roads and fields are not one flat colour
/Game/Kerala/Water   a smooth, shiny one
/Game/Kerala/Grass, Sand, Tar and Soil   photographed ground from the repository's assets/textures folder (ambientCG, CC0)
All take their colour from the code. Without them the game uses Unreal's own shiny grey paint.
"""
from pathlib import Path

import unreal

PICTURES = Path(__file__).resolve().parents[3] / "assets" / "textures"
LIBRARY = unreal.MaterialEditingLibrary
PROPERTY = unreal.MaterialProperty


def node(material, kind, x, y, **values):
    made = LIBRARY.create_material_expression(material, kind, x, y)
    for name, value in values.items():
        made.set_editor_property(name, value)
    return made


def link(source, target, pin):
    if not LIBRARY.connect_material_expressions(source, "", target, pin):
        raise RuntimeError(f"could not connect {source.get_name()} to {pin} of {target.get_name()}")


def start(name):
    path = f"/Game/Kerala/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    return path, unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, "/Game/Kerala", unreal.Material, unreal.MaterialFactoryNew())


def patch(material, last, step, size, low, high):
    """Make the colour a little darker and lighter from place to place. The size is in centimetres."""
    place = node(material, unreal.MaterialExpressionWorldPosition, -1500, 250 + 250 * step)
    scaled = node(material, unreal.MaterialExpressionMultiply, -1250, 250 + 250 * step, const_b=1.0 / size)
    link(place, scaled, "A")
    noise = node(material, unreal.MaterialExpressionNoise, -1000, 250 + 250 * step, scale=1.0, quality=1, levels=2,
                 output_min=low, output_max=high, turbulence=False)
    link(scaled, noise, "")  # the first pin, its name differs between versions
    both = node(material, unreal.MaterialExpressionMultiply, -600 + 200 * step, 0)
    link(last, both, "A")
    link(noise, both, "B")
    return both


def finish(material, path, outputs):
    for source, target in outputs:
        if not LIBRARY.connect_material_property(source, "", target):
            raise RuntimeError(f"could not connect {target}")
    LIBRARY.set_material_usage(material, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    # Not compiled here: that prepares every possible use and takes over 20 minutes. The game compiles what it needs.
    unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
    unreal.log(f"Kerala paint: {path} is in")


def make(name, roughness, patches):
    path, material = start(name)
    last = node(material, unreal.MaterialExpressionVectorParameter, -900, 0, parameter_name="Color")
    for step, sizes in enumerate(patches):
        last = patch(material, last, step, *sizes)
    rough = node(material, unreal.MaterialExpressionConstant, -200, 300, r=roughness)
    shine = node(material, unreal.MaterialExpressionConstant, -200, 400, r=0.3 if patches else 0.5)
    finish(material, path, ((last, PROPERTY.MP_BASE_COLOR), (rough, PROPERTY.MP_ROUGHNESS), (shine, PROPERTY.MP_SPECULAR)))


def bring_picture(file, bumps):
    name = Path(file).stem.replace("-", "_")
    folder = "/Game/Kerala/Pictures"
    if unreal.EditorAssetLibrary.does_asset_exist(f"{folder}/{name}"):
        unreal.EditorAssetLibrary.delete_asset(f"{folder}/{name}")
    task = unreal.AssetImportTask()
    for key, value in {"filename": str(PICTURES / file), "destination_path": folder, "destination_name": name,
                       "automated": True, "replace_existing": True, "save": False}.items():
        task.set_editor_property(key, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    picture = unreal.EditorAssetLibrary.load_asset(f"{folder}/{name}")
    if picture is None:
        raise RuntimeError(f"{file} did not come in")
    if bumps:
        picture.set_editor_property("srgb", False)
        picture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
    unreal.EditorAssetLibrary.save_loaded_asset(picture, only_if_is_dirty=False)
    return picture


def make_ground(name, file, average, size, strength):
    """Ground from a photograph, laid flat over the world. average is its mean colour: dividing by it lets the code choose
    the colour, while the photograph adds the detail. size is how many centimetres the photograph covers."""
    path, material = start(name)
    place = node(material, unreal.MaterialExpressionWorldPosition, -2600, 0)
    flat = node(material, unreal.MaterialExpressionComponentMask, -2400, 0, r=True, g=True, b=False, a=False)
    link(place, flat, "")
    last = node(material, unreal.MaterialExpressionVectorParameter, -1900, -400, parameter_name="Color")
    even = node(material, unreal.MaterialExpressionConstant3Vector, -1900, -200,
                constant=unreal.LinearColor(*(1.0 / value for value in average), 1.0))
    color, bumps = bring_picture(f"{file}_Color.jpg", False), bring_picture(f"{file}_NormalGL.jpg", True)
    sampler = unreal.MaterialSamplerType

    def look_up(picture, kind, wide, y):
        where = node(material, unreal.MaterialExpressionMultiply, -2200, y, const_b=1.0 / wide)
        link(flat, where, "A")
        sample = node(material, unreal.MaterialExpressionTextureSample, -2000, y, texture=picture, sampler_type=kind)
        link(where, sample, "")
        return sample

    def times(a, b, x, y):
        both = node(material, unreal.MaterialExpressionMultiply, x, y)
        link(a, both, "A")
        link(b, both, "B")
        return both

    near = look_up(color, sampler.SAMPLERTYPE_COLOR, size, 0)
    # The same photograph, much larger, mixed in so that the repeating does not show from far away.
    far = look_up(color, sampler.SAMPLERTYPE_COLOR, size * 7.3, 300)
    mixed = node(material, unreal.MaterialExpressionLinearInterpolate, -1700, 100, const_alpha=0.4)
    link(near, mixed, "A")
    link(far, mixed, "B")
    last = patch(material, times(last, times(mixed, even, -1500, 0), -1300, -200), 1, 900.0, 0.8, 1.2)

    # The bumps lean the ground's own upward direction. Made for OpenGL, so their second number points the other way.
    bump = look_up(bumps, sampler.SAMPLERTYPE_NORMAL, size, 700)
    lean = node(material, unreal.MaterialExpressionConstant3Vector, -1900, 1000, constant=unreal.LinearColor(strength, -strength, 0.0, 1.0))
    up = node(material, unreal.MaterialExpressionVertexNormalWS, -1500, 1000)
    added = node(material, unreal.MaterialExpressionAdd, -1300, 800)
    link(times(bump, lean, -1500, 800), added, "A")
    link(up, added, "B")
    way = node(material, unreal.MaterialExpressionNormalize, -1100, 800)
    link(added, way, "")
    material.set_editor_property("tangent_space_normal", False)

    rough = node(material, unreal.MaterialExpressionConstant, -200, 300, r=0.9)
    shine = node(material, unreal.MaterialExpressionConstant, -200, 400, r=0.3)
    finish(material, path, ((last, PROPERTY.MP_BASE_COLOR), (way, PROPERTY.MP_NORMAL), (rough, PROPERTY.MP_ROUGHNESS), (shine, PROPERTY.MP_SPECULAR)))


make("Paint", 0.92, [(35.0, 0.85, 1.15), (900.0, 0.8, 1.2)])
make("Water", 0.08, [])
make_ground("Grass", "grass/Grass004", (0.127, 0.161, 0.034), 220.0, 0.9)
make_ground("Sand", "sand/Ground054", (0.333, 0.259, 0.156), 300.0, 0.7)
make_ground("Tar", "asphalt/Asphalt012_1K-JPG", (0.061, 0.059, 0.058), 250.0, 0.5)
make_ground("Soil", "rock/Ground111", (0.299, 0.198, 0.130), 260.0, 0.8)
