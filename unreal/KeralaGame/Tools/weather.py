"""Give the buildings rain marks, red dust near the ground, mould and walls in different colours. Run it inside the editor after importing.

A material that came with a model shows clean, even walls, and every copy of a house looks the same. This puts a short
program behind the colour and the roughness of those materials. It leaves the models, their pictures and their signs alone:
the walls' own colour changes only on plain, pale surfaces, and only for the houses that stand in many places.
"""
import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_programs import START  # noqa: E402

ASSETS = unreal.EditorAssetLibrary
EDITING = unreal.MaterialEditingLibrary
PROPERTY = unreal.MaterialProperty
FOLDER = "/Game/Kerala/Weathered"
# These stand in many places. The shops of Main Road, the temples and the churches keep their own colours.
REPEATED = ("house_", "indian_", "flats_", "shop_", "shops_", "wall_white")

CODE = START + """
float High = Inside.z / 100.0;                  // above the foot of the building
float Stands = saturate(1.0 - abs(Up.z) * 1.4);
float Along = abs(Up.x) > abs(Up.y) ? P.y : P.x;
float2 W = float2(Along, P.z);
float Big = T.Cloud(W * 0.22 + Q * 0.05), Small = T.Cloud(W * 1.9);
float Streak = T.Cloud(float2(Along * 2.6, P.z * 0.16));
float Top = T.Cloud(Q * 0.7);

float3 Color = Base;
// Paint of another colour on the plain walls of houses that are repeated.
float Strong = max(Color.r, max(Color.g, Color.b)), Weak = min(Color.r, min(Color.g, Color.b));
float Plain = smoothstep(0.35, 0.18, (Strong - Weak) / max(Strong, 0.01)) * smoothstep(0.22, 0.42, Strong);
float3 Paints[8] = {float3(1.0, 0.98, 0.92), float3(0.98, 0.84, 0.58), float3(0.62, 0.83, 0.80), float3(0.95, 0.68, 0.55),
	float3(0.72, 0.84, 0.62), float3(0.66, 0.76, 0.90), float3(0.98, 0.92, 0.70), float3(0.86, 0.72, 0.78)};
Color = lerp(Color, Color * Paints[min(int(Own * 8.0), 7)], Plain * Repaint);
Color *= lerp(1.0, lerp(0.86, 1.08, frac(Own * 7.31)), Repaint);

// Sun and rain wash the colour out unevenly.
Color *= lerp(0.80, 1.06, Big) * lerp(0.92, 1.04, Small);
Color = lerp(Color, T.Grey(Color) * float3(1.02, 1.0, 0.95), 0.14);

// Dark mould runs down from ledges, and sits on flat tops.
float Mould = smoothstep(0.50, 0.78, Streak * 0.62 + Big * 0.38) * Stands;
Color *= 1.0 - 0.52 * Mould * (0.6 + 0.4 * Small);
float Flat = smoothstep(0.7, 0.95, Up.z);
Color = lerp(Color, float3(0.05, 0.05, 0.04), Flat * smoothstep(0.42, 0.72, Top) * 0.55);

// Rain throws red soil against the foot of the wall.
float Reach = 0.25 + 0.75 * T.Cloud(float2(Along * 0.8, 4.0));
float Mud = smoothstep(Reach, 0.0, High) * Stands * (0.45 + 0.55 * Small) * step(-0.5, High);
Color = lerp(Color, float3(0.235, 0.125, 0.072), Mud * 0.72);

Rough = saturate(lerp(RoughIn, max(RoughIn, 0.82), 0.35 + 0.5 * saturate(Mould + Mud + Flat)));
return Color;
"""


def node(material, kind, x, y, **values):
    made = EDITING.create_material_expression(material, kind, x, y)
    for name, value in values.items():
        made.set_editor_property(name, value)
    return made


def link(source, out, target, pin):
    if not EDITING.connect_material_expressions(source, out, target, pin):
        raise RuntimeError(f"could not connect {source.get_name()} to {pin}")


def wear(material):
    """Put the program between a material and its colour and roughness."""
    color = EDITING.get_material_property_input_node(material, PROPERTY.MP_BASE_COLOR)
    rough = EDITING.get_material_property_input_node(material, PROPERTY.MP_ROUGHNESS)
    if color is None or rough is None:
        raise RuntimeError(f"{material.get_name()} has no colour or roughness of its own")
    color_out = EDITING.get_material_property_input_node_output_name(material, PROPERTY.MP_BASE_COLOR)
    rough_out = EDITING.get_material_property_input_node_output_name(material, PROPERTY.MP_ROUGHNESS)
    place = node(material, unreal.MaterialExpressionWorldPosition, 400, 1600)
    near = node(material, unreal.MaterialExpressionTruncateLWC, 600, 1600)
    link(place, "", near, "")
    inside = node(material, unreal.MaterialExpressionTransformPosition, 600, 1750,
                  transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,
                  transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    link(place, "", inside, "")
    inputs = [("Place", near, ""), ("Up", node(material, unreal.MaterialExpressionVertexNormalWS, 600, 1900), ""), ("Inside", inside, ""),
              ("Own", node(material, unreal.MaterialExpressionPerInstanceRandom, 600, 2000), ""),
              ("Repaint", node(material, unreal.MaterialExpressionScalarParameter, 600, 2100, parameter_name="Repaint", default_value=0.0), ""),
              ("Base", color, color_out), ("RoughIn", rough, rough_out)]
    custom = node(material, unreal.MaterialExpressionCustom, 900, 1700, code=CODE, description="Weather",
                  output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    pins = []
    for pin, _, _ in inputs:
        item = unreal.CustomInput()
        item.set_editor_property("input_name", pin)
        pins.append(item)
    custom.set_editor_property("inputs", pins)
    more = unreal.CustomOutput()
    more.set_editor_property("output_name", "Rough")
    more.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    custom.set_editor_property("additional_outputs", [more])
    for pin, source, out in inputs:
        link(source, out, custom, pin)
    for pin, target in (("return", PROPERTY.MP_BASE_COLOR), ("Rough", PROPERTY.MP_ROUGHNESS)):
        if not EDITING.connect_material_property(custom, pin, target):
            raise RuntimeError(f"could not connect {target}")


def worn(parent, done):
    """Our weathered copy of a parent, and of the parents above it."""
    old = parent.get_path_name()
    if old.startswith(FOLDER):
        return parent
    if old not in done:
        wanted = f"{FOLDER}/{parent.get_name()}"
        new = not ASSETS.does_asset_exist(wanted)
        if new and not ASSETS.duplicate_asset(old.split(".")[0], wanted):
            raise RuntimeError(f"could not copy {old}")
        copy = done[old] = ASSETS.load_asset(wanted)
        if isinstance(copy, unreal.Material):
            if new:
                wear(copy)
        else:
            EDITING.set_material_instance_parent(copy, worn(parent.get_editor_property("parent"), done))
        ASSETS.save_loaded_asset(copy, only_if_is_dirty=False)
        unreal.log(f"Kerala weather: {copy.get_name()}")
    return done[old]


def main():
    done, changed, left = {}, 0, 0
    for folder in ("Buildings", "World"):
        for path in ASSETS.list_assets(f"/Game/Kerala/{folder}/Parts", recursive=True):
            asset = ASSETS.load_asset(path)
            if not isinstance(asset, unreal.MaterialInstanceConstant):
                continue
            parent = asset.get_editor_property("parent")
            if "Blend" in parent.get_name():
                left += 1
                continue
            EDITING.set_material_instance_parent(asset, worn(parent, done))
            name = path.split("/Parts/")[1].split("/")[0]
            EDITING.set_material_instance_scalar_parameter_value(
                asset, "Repaint", 0.85 if folder == "World" and name.startswith(REPEATED) else 0.0)
            ASSETS.save_loaded_asset(asset, only_if_is_dirty=False)
            changed += 1
    unreal.log(f"Kerala weather: finished, {changed} changed, {left} see-through ones left alone")


if __name__ == "__main__":
    main()
