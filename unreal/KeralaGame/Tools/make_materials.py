"""Make the two paints for the ground, roads and water. Run it inside the Unreal editor, like import_models.py.

/Game/Kerala/Paint   a dull surface with small and large patches, so that roads and fields are not one flat colour
/Game/Kerala/Water   a smooth, shiny one
Both take their colour from the code. Without them the game uses Unreal's own shiny grey paint.
"""
import unreal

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


def make(name, roughness, patches):
    path = f"/Game/Kerala/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, "/Game/Kerala", unreal.Material, unreal.MaterialFactoryNew())
    color = node(material, unreal.MaterialExpressionVectorParameter, -900, 0, parameter_name="Color")
    last = color
    for step, (size, low, high) in enumerate(patches):
        # Noise over the place in the world. The size is in centimetres.
        place = node(material, unreal.MaterialExpressionWorldPosition, -1500, 250 + 250 * step)
        scaled = node(material, unreal.MaterialExpressionMultiply, -1250, 250 + 250 * step, const_b=1.0 / size)
        link(place, scaled, "A")
        noise = node(material, unreal.MaterialExpressionNoise, -1000, 250 + 250 * step, scale=1.0, quality=1, levels=2,
                     output_min=low, output_max=high, turbulence=False)
        link(scaled, noise, "")  # the first pin, its name differs between versions
        both = node(material, unreal.MaterialExpressionMultiply, -600 + 200 * step, 0)
        link(last, both, "A")
        link(noise, both, "B")
        last = both
    rough = node(material, unreal.MaterialExpressionConstant, -200, 300, r=roughness)
    shine = node(material, unreal.MaterialExpressionConstant, -200, 400, r=0.3 if patches else 0.5)
    for source, target in ((last, PROPERTY.MP_BASE_COLOR), (rough, PROPERTY.MP_ROUGHNESS), (shine, PROPERTY.MP_SPECULAR)):
        if not LIBRARY.connect_material_property(source, "", target):
            raise RuntimeError(f"could not connect {target}")
    LIBRARY.set_material_usage(material, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    # Not compiled here: that prepares every possible use and takes over 20 minutes. The game compiles what it needs.
    unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
    unreal.log(f"Kerala paint: {name} is in")


make("Paint", 0.92, [(35.0, 0.85, 1.15), (900.0, 0.8, 1.2)])
make("Water", 0.08, [])
