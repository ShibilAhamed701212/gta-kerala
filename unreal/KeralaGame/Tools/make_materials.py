"""Make the surfaces of the ground, roads and water. Run it inside the Unreal editor, like import_models.py, after get_surfaces.py.

/Game/Kerala/Ground     grass, soil, sand and leaves from photographs. A map from the game says what lies where, and they run into each other
/Game/Kerala/Road       worn tar with cracks, repairs, faded lines, smooth wheel tracks, dust along the edges and some wet spots
/Game/Kerala/Paving     the blocks of the footpaths
/Game/Kerala/Kerb       kerbstones with worn black and white paint
/Game/Kerala/Concrete   bridges and the tunnel
/Game/Kerala/Water      a smooth surface with small waves
/Game/Kerala/Leaf       leaves and grass that let the light through, coloured by make_plants.py's vertex colours
/Game/Kerala/Bark       stems and trunks
/Game/Kerala/Paint      a dull plain colour, for simple shapes

The patterns are short programs in Unreal's shader language, because as single nodes they would be hundreds of steps.
Without these the game uses Unreal's own shiny grey paint.
"""
import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_programs import START  # noqa: E402

PICTURES = Path(__file__).resolve().parents[1] / "Intermediate" / "Surfaces"
LIBRARY = unreal.MaterialEditingLibrary
PROPERTY = unreal.MaterialProperty
ASSETS = unreal.EditorAssetLibrary
KINDS = {"color": unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, "bumps": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,
         "rough": unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR}


def node(material, kind, x, y, **values):
    made = LIBRARY.create_material_expression(material, kind, x, y)
    for name, value in values.items():
        made.set_editor_property(name, value)
    return made


def link(source, target, pin):
    out = "RGBA" if pin == "Map" else ""
    if not LIBRARY.connect_material_expressions(source, out, target, pin):
        raise RuntimeError(f"could not connect {source.get_name()} to {pin} of {target.get_name()}")


def start(name):
    path = f"/Game/Kerala/{name}"
    if ASSETS.does_asset_exist(path):
        ASSETS.delete_asset(path)
    return path, unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, "/Game/Kerala", unreal.Material, unreal.MaterialFactoryNew())


def bring_picture(name, part, done={}):
    asset = f"{name}_{part}"
    if asset in done:
        return done[asset]
    folder = "/Game/Kerala/Pictures"
    if not ASSETS.does_asset_exist(f"{folder}/{asset}"):
        task = unreal.AssetImportTask()
        for key, value in {"filename": str(PICTURES / f"{asset}.jpg"), "destination_path": folder, "destination_name": asset,
                           "automated": True, "replace_existing": True, "save": False}.items():
            task.set_editor_property(key, value)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    picture = ASSETS.load_asset(f"{folder}/{asset}")
    if picture is None:
        raise RuntimeError(f"{asset} did not come in")
    picture.set_editor_property("srgb", part == "color")
    picture.set_editor_property("compression_settings", {
        "color": unreal.TextureCompressionSettings.TC_DEFAULT, "bumps": unreal.TextureCompressionSettings.TC_NORMALMAP,
        "rough": unreal.TextureCompressionSettings.TC_MASKS}[part])
    ASSETS.save_loaded_asset(picture, only_if_is_dirty=False)
    done[asset] = picture
    return picture


def program(name, code, pictures=(), extra=(), cover=False, leaf=False):
    """A material from one program. It gives Color, and sets Normal, Rough and Open.
    pictures are (short name, surface): the program reads them as <short>C, <short>N and <short>R."""
    path, material = start(name)
    if leaf:
        material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        material.set_editor_property("two_sided", True)
    else:
        material.set_editor_property("tangent_space_normal", False)
    place = node(material, unreal.MaterialExpressionWorldPosition, -1400, -200)
    near = node(material, unreal.MaterialExpressionTruncateLWC, -1200, -200)
    link(place, near, "")
    inputs = [("Place", near), ("Up", node(material, unreal.MaterialExpressionVertexNormalWS, -1200, -100))]
    inputs += [(pin, make(material)) for pin, make in extra]
    for row, (short, surface) in enumerate(pictures):
        for column, part in enumerate(("color", "bumps", "rough")):
            look = node(material, unreal.MaterialExpressionTextureObject, -1400 + 180 * column, 200 + 180 * row,
                        texture=bring_picture(surface, part), sampler_type=KINDS[part])
            inputs.append((short + "CNR"[column], look))
    if cover:
        white = ASSETS.load_asset("/Engine/EngineResources/WhiteSquareTexture")
        inputs.append(("Cover", node(material, unreal.MaterialExpressionTextureObjectParameter, -900, 900, parameter_name="Cover",
                                     texture=white, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if white.get_editor_property("srgb")
                                     else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)))
        inputs.append(("Map", node(material, unreal.MaterialExpressionVectorParameter, -900, 1100, parameter_name="Map")))

    custom = node(material, unreal.MaterialExpressionCustom, -500, 0, code=START + code, description=name,
                  output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    pins = []
    for pin, _ in inputs:
        item = unreal.CustomInput()
        item.set_editor_property("input_name", pin)
        pins.append(item)
    custom.set_editor_property("inputs", pins)
    more = []
    outputs = [("Glow", "CMOT_FLOAT3", PROPERTY.MP_SUBSURFACE_COLOR)] if leaf else [
        ("Normal", "CMOT_FLOAT3", PROPERTY.MP_NORMAL), ("Open", "CMOT_FLOAT1", PROPERTY.MP_AMBIENT_OCCLUSION)]
    outputs.append(("Rough", "CMOT_FLOAT1", PROPERTY.MP_ROUGHNESS))
    for pin, kind, _ in outputs:
        item = unreal.CustomOutput()
        item.set_editor_property("output_name", pin)
        item.set_editor_property("output_type", getattr(unreal.CustomMaterialOutputType, kind))
        more.append(item)
    custom.set_editor_property("additional_outputs", more)
    for pin, source in inputs:
        link(source, custom, pin)
    for pin, target in [("return", PROPERTY.MP_BASE_COLOR)] + [(pin, target) for pin, _, target in outputs]:
        if not LIBRARY.connect_material_property(custom, pin, target):
            raise RuntimeError(f"{name}: could not connect {pin}")
    finish(material, path)


def finish(material, path):
    for use in (unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES, unreal.MaterialUsage.MATUSAGE_NANITE):
        LIBRARY.set_material_usage(material, use)
    # Not compiled here: that prepares every possible use and takes over 20 minutes. The game compiles what it needs.
    ASSETS.save_asset(path, only_if_is_dirty=False)
    unreal.log(f"Kerala paint: {path} is in")


def coordinate(number):
    return lambda material: node(material, unreal.MaterialExpressionTextureCoordinate, -1200, 100 * number, coordinate_index=number)


def seconds(material):
    return node(material, unreal.MaterialExpressionTime, -1200, 100)


# The photographs' bumps are made for DirectX: green leans along the picture's downward side, which is the world's +Y here.
GROUND = """
float2 At = (Q + Map.xy) * Map.zw;
// Move the place that is looked up a little, so that the edge between two kinds of ground wanders.
float2 Wander = float2(T.Cloud(Q * 0.45), T.Cloud(Q * 0.45 + 71.0)) - 0.5;
float4 What = Texture2DSampleLevel(Cover, CoverSampler, At + Wander * 5.0 * Map.zw, 0);
float Big = T.Cloud(Q * 0.021 + 3.0), Mid = T.Cloud(Q * 0.16), Small = T.Cloud(Q * 0.9);
float Lush = What.a;

float2 G1 = Q / 1.9, G2 = Q / 2.3, S1 = Q / 2.1, S2 = Q / 2.6, B1 = Q / 2.4;
float Far = saturate(Mid * 1.3 - 0.25) * 0.55;
#define TWICE(Pic, UV) lerp(Texture2DSample(Pic, Pic##Sampler, UV).rgb, Texture2DSample(Pic, Pic##Sampler, UV.yx * 0.137 + 0.37).rgb, Far)

float3 Green = TWICE(GC, G1), Dry = TWICE(DC, G2), Leaf = TWICE(LC, G2);
float3 Red = TWICE(RC, S1), Sandy = TWICE(EC, S2), Beach = TWICE(BC, B1);

// Young rice is bright, a forest floor is dark with fallen leaves.
Green *= lerp(float3(1.1, 1.05, 0.9), float3(1.25, 1.95, 0.75), Lush) * lerp(0.9, 1.5, Lush);
float Bare = smoothstep(0.52, 0.72, Mid * 0.6 + Small * 0.4 + (0.45 - Lush) * 0.25);
float Litter = smoothstep(0.45, 0.1, Lush) * smoothstep(0.35, 0.6, Small * 0.5 + Big * 0.5);
float3 Grass = lerp(lerp(Green, Dry * float3(0.95, 1.0, 0.8), Bare), Leaf, Litter);
float RedShare = smoothstep(0.3, 0.62, Big * 0.55 + Small * 0.45);
float3 Soil = lerp(Sandy * float3(0.9, 0.78, 0.64), Red * float3(1.22, 1.16, 1.06), 0.12 + 0.62 * RedShare);
Soil = lerp(Soil, T.Grey(Soil) * float3(1.12, 1.0, 0.84), 0.28);

// The higher spots of the one stick out of the other, so the join is not a soft smear.
float Grow = What.r + (Mid - 0.5) * 0.9 + (Small - 0.5) * 0.7 + (T.Grey(Grass) - T.Grey(Soil)) * 0.5;
float IsGrass = smoothstep(0.42, 0.60, Grow);
float IsSand = smoothstep(0.35, 0.65, What.b + (Small - 0.5) * 0.5);
float3 Color = lerp(lerp(Soil, Grass, IsGrass), Beach, IsSand);
Color *= lerp(0.78, 1.2, Big) * lerp(0.9, 1.1, Small);

float3 Ng = lerp(lerp(Texture2DSample(GN, GNSampler, G1).xyz, Texture2DSample(DN, DNSampler, G2).xyz, Bare), Texture2DSample(LN, LNSampler, G2).xyz, Litter);
float3 Ns = lerp(Texture2DSample(EN, ENSampler, S2).xyz, Texture2DSample(RN, RNSampler, S1).xyz, 0.12 + 0.62 * RedShare);
float3 N = lerp(lerp(Ns, Ng, IsGrass), Texture2DSample(BN, BNSampler, B1).xyz, IsSand);
N.xy = N.xy * 2.0 - 1.0;
Normal = normalize(Up + float3(N.xy * 0.85, 0));

float3 Rg = lerp(Texture2DSample(GR, GRSampler, G1).rgb, Texture2DSample(DR, DRSampler, G2).rgb, Bare);
float3 Rs = lerp(Texture2DSample(ER, ERSampler, S2).rgb, Texture2DSample(RR, RRSampler, S1).rgb, RedShare);
float3 R = lerp(lerp(Rs, Rg, IsGrass), Texture2DSample(BR, BRSampler, B1).rgb, IsSand);
Rough = clamp(R.g, 0.55, 1.0);
Open = R.r;
return Color;
"""

ROAD = """
float Across = Where.x, Along = Where.y, Half = max(Wide.x, 1.0);
float Edge = Half - abs(Across);
float Big = T.Cloud(Q * 0.06), Mid = T.Cloud(Q * 0.35), Small = T.Cloud(Q * 1.7), Fine = T.Noise(Q * 14.0);
float2 A1 = Q / 2.7, A2 = Q / 1.7, D1 = Q / 2.1;

float3 Old = Texture2DSample(AC, ACSampler, A1).rgb;
float3 Fresh = Texture2DSample(FC, FCSampler, A2).rgb;
// Newer tar in patches with fairly straight sides, as repairs leave them.
float2 Cell = float2(Across / 1.9 + 0.5, Along / 5.3);
float Chance = T.Hash(floor(Cell) + 3.0);
float2 Box = abs(frac(Cell) - 0.5) + float2(0.16, 0.22) * T.Hash(floor(Cell) + 11.0);
float Patch = step(0.9, Chance) * smoothstep(0.46, 0.40, max(Box.x, Box.y) + (Small - 0.5) * 0.10) * 0.6;
float Mixed = saturate(Patch + smoothstep(0.56, 0.7, Big) * 0.45);
float3 Color = lerp(Old * 1.05, Fresh * 0.62, Mixed);

// Wheels polish two tracks in each lane, and drip oil between them.
float Lane = abs(abs(Across) - Half * 0.5);
float Track = exp(-pow((Lane - 0.75) / 0.28, 2.0)) * smoothstep(3.2, 4.5, Half);
float Oil = exp(-pow(Lane / 0.3, 2.0)) * smoothstep(0.45, 0.75, Mid);
Color *= 1.0 - 0.13 * Track - 0.25 * Oil;
Color *= lerp(0.8, 1.22, Big) * lerp(0.9, 1.1, Small);

// Red dust blows in from the sides and gathers in the hollows.
float3 Soil = Texture2DSample(RC, RCSampler, D1).rgb * float3(1.3, 1.05, 0.9);
float Reach = 0.25 + 1.5 * Mid;
float Dust = smoothstep(Reach, Reach * 0.2, Edge) * (0.55 + 0.45 * Small);
Dust = saturate(Dust + smoothstep(0.6, 0.85, Mid) * 0.22 * (1.0 - Track));
Color = lerp(Color, lerp(Soil, float3(0.30, 0.22, 0.15), 0.35), Dust * 0.85);

// The paint on the road: broken in the middle, unbroken near the edges of the wide roads. Much of it has worn off.
float Dash = smoothstep(0.065, 0.05, abs(Across)) * step(frac(Along / 9.0), 0.4);
float Side = smoothstep(0.06, 0.045, abs(Edge - 0.45)) * step(4.9, Half);
float Left = smoothstep(0.34, 0.5, Small * 0.55 + Fine * 0.2 + Big * 0.3);
float Line = saturate(Dash * step(3.4, Half) + Side) * Left * (1.0 - Dust * 0.8);
Color = lerp(Color, float3(0.62, 0.60, 0.54) * lerp(0.75, 1.0, T.Grey(Old) * 4.0), Line * 0.85);

float2 B = lerp(Texture2DSample(AN, ANSampler, A1).xy, Texture2DSample(FN, FNSampler, A2).xy, Mixed);
B = lerp(B, Texture2DSample(RN, RNSampler, D1).xy, Dust) * 2.0 - 1.0;
float3 R = lerp(Texture2DSample(AR, ARSampler, A1).rgb, Texture2DSample(FR, FRSampler, A2).rgb, Mixed);
Rough = lerp(clamp(R.g, 0.6, 1.0) - 0.16 * Track - 0.15 * Oil - 0.1 * Line, 0.95, Dust);

// A few shallow puddles left from the rain, near the edges, with a wider damp rim.
float Low = T.Cloud(Q * 0.23 + 40.0) + smoothstep(2.5, 0.3, Edge) * 0.10;
float Damp = smoothstep(0.72, 0.78, Low), Pool = smoothstep(0.775, 0.795, Low);
Color *= 1.0 - 0.45 * Damp;
Rough = lerp(Rough, lerp(0.45, 0.04, Pool), Damp);
B *= lerp(0.8, 0.0, Pool);
Normal = normalize(Up + float3(B, 0) * smoothstep(0.3, 0.9, Up.z));
Open = lerp(R.r, 1.0, Pool);
return Color;
"""

PAVING = """
float Big = T.Cloud(Q * 0.11), Small = T.Cloud(Q * 1.3);
float2 A1 = Q / 1.35;
float3 Color = Texture2DSample(AC, ACSampler, A1).rgb * lerp(float3(0.95, 0.9, 0.86), float3(1.25, 1.2, 1.14), Big) * lerp(0.75, 1.1, Small);
// Dust from the road and moss by the walls.
float3 Soil = Texture2DSample(RC, RCSampler, Q / 2.1).rgb * float3(1.25, 1.05, 0.9);
float Dust = smoothstep(0.5, 0.72, Small * 0.5 + Big * 0.5 + 0.18 * smoothstep(0.5, 0.16, Where.x));
float Moss = smoothstep(0.52, 0.7, Small * 0.6 + T.Cloud(Q * 0.4 + 9.0) * 0.4 + 0.2 * smoothstep(1.1, 1.5, Where.x));
Color = lerp(Color, Soil, Dust * 0.7);
Color = lerp(Color, float3(0.055, 0.07, 0.025), Moss * 0.6);
float2 B = Texture2DSample(AN, ANSampler, A1).xy * 2.0 - 1.0;
float3 R = Texture2DSample(AR, ARSampler, A1).rgb;
Normal = normalize(Up + float3(B, 0) * (1.0 - Dust * 0.6));
Rough = lerp(clamp(R.g, 0.55, 1.0), 0.95, Dust);
Open = R.r;
return Color;
"""

# Concrete stands as well as lies, so the photograph is laid on from the side that the surface faces most.
FLAT = """
float3 Lean = abs(Up);
float2 W = Lean.z > 0.6 ? Q : (Lean.x > Lean.y ? float2(P.y, -P.z) : float2(P.x, -P.z));
float3 AlongU = Lean.z > 0.6 ? float3(1, 0, 0) : (Lean.x > Lean.y ? float3(0, 1, 0) : float3(1, 0, 0));
float3 AlongV = Lean.z > 0.6 ? float3(0, 1, 0) : float3(0, 0, -1);
float Big = T.Cloud(W * 0.15), Small = T.Cloud(W * 1.4);
float2 UV = W / 2.2;
float3 Color = Texture2DSample(AC, ACSampler, UV).rgb;
float2 B = Texture2DSample(AN, ANSampler, UV).xy * 2.0 - 1.0;
float3 R = Texture2DSample(AR, ARSampler, UV).rgb;
float Streak = T.Cloud(float2(W.x * 2.2, W.y * 0.12));
float Stain = smoothstep(0.48, 0.75, Streak * 0.65 + Big * 0.35) * (1.0 - smoothstep(0.5, 0.8, Lean.z));
"""

CONCRETE = FLAT + """
Color = Color * lerp(0.7, 1.05, Big) * (1.0 - 0.6 * Stain);
Color = lerp(Color, float3(0.05, 0.055, 0.03), smoothstep(0.55, 0.75, Small * 0.5 + Streak * 0.5) * 0.4);
Normal = normalize(Up + AlongU * B.x + AlongV * B.y);
Rough = clamp(R.g, 0.6, 1.0);
Open = R.r;
return Color;
"""

KERB = FLAT + """
float White = step(frac(Where.y / 1.2), 0.5);
float Left = smoothstep(0.36, 0.52, Small * 0.7 + T.Noise(W * 11.0) * 0.3);
float3 Paint = lerp(float3(0.03, 0.03, 0.032), float3(0.62, 0.59, 0.50), White);
Color = lerp(Color * 0.75, Paint * lerp(0.7, 1.0, Big), Left * 0.9);
float Low = smoothstep(0.10, 0.0, Where.x) * step(Lean.z, 0.6);
Color = lerp(Color, float3(0.20, 0.13, 0.08), saturate(Low * 0.7 + smoothstep(0.6, 0.8, Small) * 0.5));
// A dark joint between two stones.
Color *= lerp(0.35, 1.0, smoothstep(0.0, 0.015, abs(frac(Where.y / 0.6 + 0.5) - 0.5) * 0.6));
Normal = normalize(Up + (AlongU * B.x + AlongV * B.y) * 0.7);
Rough = lerp(0.9, 0.65, Left);
Open = R.r;
return Color;
"""

WATER = """
float2 Slope = 0;
float2 Way[5] = {float2(0.8, 0.6), float2(-0.35, 0.94), float2(0.96, -0.28), float2(-0.7, -0.71), float2(0.2, -0.98)};
float Long = 7.0;
for (int I = 0; I < 5; ++I)
{
	float2 Push = (T.Noise(Q / (Long * 2.5) + I * 7.3) - 0.5) * 5.0;
	float Wave = 6.2832 / Long;
	Slope += Way[I] * cos(dot(Q, Way[I]) * Wave + Push.x + Seconds * sqrt(9.8 * Wave) * 0.6) * 0.022;
	Long *= 0.47;
}
float2 Ripple = float2(T.Cloud(Q * 1.9 + Seconds * 0.5), T.Cloud(Q * 1.9 + 50.0 - Seconds * 0.45)) - 0.5;
Normal = normalize(float3(Slope + Ripple * 0.10, 1.0));
Rough = 0.06;
Open = 1.0;
return lerp(float3(0.010, 0.035, 0.030), float3(0.022, 0.055, 0.040), T.Cloud(Q * 0.02));
"""

PLAIN = """
float Big = T.Cloud(Q * 0.11 + P.z * 0.1), Small = T.Cloud((Q + P.z) * 2.8);
Normal = Up;
Rough = 0.9;
Open = 1.0;
return Tint.rgb * lerp(0.8, 1.2, Big) * lerp(0.85, 1.15, Small);
"""


LEAF = """
// Tint: how old the leaf is, how far along it this is, and a number of its own. Own: a number for each plant.
float Shift = Tint.b * 0.6 + Own * 0.4;
float3 Young = lerp(float3(0.050, 0.095, 0.018), float3(0.105, 0.150, 0.030), Shift);
float3 Color = lerp(Young * 0.75, Young * 1.15, Tint.g);
Color = lerp(Color, float3(0.23, 0.155, 0.065) * lerp(0.7, 1.2, Shift), smoothstep(0.15, 0.75, Tint.r + (Shift - 0.5) * 0.25));
Color *= lerp(0.8, 1.15, Own);
Glow = Color * float3(1.5, 1.9, 0.7) * (1.0 - 0.6 * Tint.r);
Rough = lerp(0.42, 0.8, Tint.r);
Color = lerp(Color, T.Grey(Color) * float3(1.0, 1.02, 0.80), 0.22) * 0.88;
return Color;
"""

BARK = """
float2 W = float2(atan2(Up.y, Up.x) * 0.5, P.z);
float Long = T.Cloud(float2(W.x * 6.0 + Q.x * 0.3, P.z * 1.1)), Small = T.Cloud(float2(W.x * 14.0, P.z * 9.0) + Q * 0.5);
float3 Color = lerp(float3(0.085, 0.066, 0.05), float3(0.235, 0.20, 0.165), Long * 0.6 + Small * 0.4);
Color *= lerp(0.62, 1.1, Tint.r);
// Pale and green growth on the shaded side.
Color = lerp(Color, float3(0.16, 0.18, 0.12), smoothstep(0.55, 0.75, T.Cloud(W * float2(3.0, 1.7) + Q)) * 0.5);
float Cut = T.Cloud(float2(W.x * 14.0, P.z * 9.0 + 0.1) + Q * 0.5) - Small;
Normal = normalize(Up + float3(0, 0, Cut * 1.2));
Rough = 0.92;
Open = lerp(0.6, 1.0, Small);
return Color;
"""


# The parts that make_houses.py puts together. Red in the corners says which paint a wall gets, see there.
WALL = FLAT + """
float High = Inside.z / 100.0;
float Stands = saturate(1.0 - Lean.z * 1.4);
float Grey = T.Grey(Color) / 0.30;
float3 Paints[14] = {float3(0.62, 0.55, 0.40), float3(0.60, 0.42, 0.17), float3(0.30, 0.47, 0.43), float3(0.56, 0.32, 0.22), float3(0.40, 0.48, 0.28),
	float3(0.34, 0.44, 0.54), float3(0.66, 0.62, 0.52), float3(0.58, 0.49, 0.27), float3(0.55, 0.40, 0.38), float3(0.63, 0.60, 0.55), float3(0.48, 0.46, 0.42),
	float3(0.64, 0.56, 0.44), float3(0.24, 0.40, 0.44), float3(0.60, 0.51, 0.45)};
float3 Seconds[6] = {float3(0.58, 0.55, 0.48), float3(0.30, 0.10, 0.06), float3(0.28, 0.27, 0.25), float3(0.34, 0.20, 0.10), float3(0.62, 0.60, 0.54), float3(0.13, 0.20, 0.22)};
float3 First = Paints[min(int(Own * 14.0), 13)], Second = Seconds[min(int(frac(Own * 9.7) * 6.0), 5)];
float Role = Tint.r;
float3 Paint = Role < 0.25 ? First : (Role < 0.62 ? Second : float3(0.63, 0.61, 0.55));
Color = Paint * lerp(0.72, 1.12, saturate(Grey * 0.75)) * lerp(0.86, 1.06, Big) * lerp(0.94, 1.04, Small);

// Old paint has come off in places, and the plaster shows.
float Age = frac(Own * 5.31);
float Off = smoothstep(0.66, 0.72, Small * 0.55 + Big * 0.45 + 0.10 * Age);
Color = lerp(Color, float3(0.34, 0.32, 0.28) * lerp(0.7, 1.1, Grey), Off * 0.8 * Stands);

if (Role > 0.62 && Role < 0.88)
{
	// Bare laterite: blocks of red stone with cement between them.
	float2 Cell = float2(W.x / 0.40, W.y / 0.20);
	Cell.x += 0.5 * fmod(abs(floor(Cell.y)), 2.0);
	float2 In = abs(frac(Cell) - 0.5);
	float Joint = smoothstep(0.455, 0.485, max(In.x + 0.018, In.y - 0.01 + (Small - 0.5) * 0.03));
	float3 Block = lerp(float3(0.27, 0.125, 0.068), float3(0.33, 0.175, 0.10), T.Hash(floor(Cell))) * lerp(0.6, 1.15, T.Cloud(W * 7.0));
	Color = lerp(Block, float3(0.30, 0.28, 0.25), Joint * Stands);
	B *= 2.0;
}

// Mould runs down from every ledge, more on the old houses. Red soil splashes up at the foot.
float Mould = smoothstep(0.60 - 0.13 * Age, 0.85 - 0.10 * Age, Streak * 0.62 + Big * 0.38) * Stands;
Color *= 1.0 - 0.62 * Mould * (0.55 + 0.45 * Small);
float Flat = smoothstep(0.7, 0.95, Up.z);
Color = lerp(Color, float3(0.055, 0.055, 0.042), Flat * (0.35 + 0.5 * smoothstep(0.4, 0.7, Small)));
float Reach = 0.35 + 0.8 * T.Cloud(float2(W.x * 0.8, 4.0));
float Mud = smoothstep(Reach, 0.0, High) * Stands * (0.4 + 0.6 * Small);
Color = lerp(Color, float3(0.235, 0.125, 0.072), Mud * 0.75);

Normal = normalize(Up + (AlongU * B.x + AlongV * B.y) * 0.55);
Rough = clamp(lerp(0.78, R.g, 0.5) + 0.12 * (Mould + Mud), 0.6, 1.0);
Open = R.r;
return Color;
"""

TILE = """
float Big = T.Cloud(Q * 0.35), Small = T.Cloud(Q * 3.1 + P.z);
// Every tile has its own burn, and some are new. Tint: age, nothing, a number for each tile.
float3 Color = lerp(float3(0.21, 0.066, 0.030), float3(0.37, 0.135, 0.062), Tint.b);
Color = lerp(Color, float3(0.115, 0.062, 0.042), Tint.r * 0.75);
Color *= lerp(0.75, 1.15, Small);
float Moss = smoothstep(0.50, 0.72, Big * 0.6 + Small * 0.4 + 0.18 * (frac(Own * 3.7) - 0.5));
Color = lerp(Color, lerp(float3(0.045, 0.045, 0.035), float3(0.085, 0.095, 0.035), Small), Moss * 0.75);
Normal = normalize(Up + (float3(T.Noise(Q * 23.0), T.Noise(Q * 23.0 + 9.0), T.Noise(Q * 23.0 + 21.0)) - 0.5) * 0.28);
Rough = lerp(0.72, 0.95, Moss);
Open = 1.0;
return Color;
"""

JOINERY = """
float Small = T.Cloud(float2(Q.x + Q.y, P.z) * 2.7), Fine = T.Noise(float2((Q.x + Q.y) * 31.0, P.z * 5.0));
float3 Color = Tint.rgb * lerp(0.72, 1.12, Small) * lerp(0.86, 1.08, Fine);
float Dust = smoothstep(0.55, 0.8, Small) * 0.3 + smoothstep(0.6, 1.0, Up.z) * 0.45;
Color = lerp(Color, float3(0.22, 0.16, 0.11), Dust);
Normal = Up;
Rough = lerp(0.42, 0.9, saturate(Dust * 1.5 + Small * 0.35));
Open = 1.0;
return Color;
"""

GLASS = """
// Dark rooms behind dusty panes, some with a curtain.
float Small = T.Cloud(float2(Q.x + Q.y, P.z) * 1.6);
float Fold = 0.75 + 0.25 * sin((Q.x + Q.y) * 42.0 + 3.0 * Small);
float3 Cloth = lerp(float3(0.34, 0.27, 0.18), float3(0.16, 0.22, 0.24), frac(Tint.r * 7.0 + Own * 5.0));
float3 Color = lerp(float3(0.012, 0.016, 0.018), Cloth * Fold * 0.5, step(0.55, frac(Tint.r * 3.3 + Own)));
Color = lerp(Color, float3(0.20, 0.17, 0.13), smoothstep(0.5, 0.8, Small) * 0.25);
Normal = normalize(Up + (float3(T.Noise(Q * 1.3 + P.z), T.Noise(Q * 1.3 + P.z + 7.0), 0.5) - 0.5) * 0.02);
Rough = lerp(0.07, 0.35, smoothstep(0.45, 0.8, Small));
Open = 1.0;
return Color;
"""


def inside(material):
    """The place on the model, measured from its foot."""
    place = node(material, unreal.MaterialExpressionWorldPosition, -1600, 400)
    turned = node(material, unreal.MaterialExpressionTransformPosition, -1400, 400,
                  transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,
                  transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    link(place, turned, "")
    return turned


def own_number(material):
    return node(material, unreal.MaterialExpressionPerInstanceRandom, -1200, 300)


def vertex_color(material):
    return node(material, unreal.MaterialExpressionVertexColor, -1200, 200)


def tint(material):
    return node(material, unreal.MaterialExpressionVectorParameter, -1200, 100, parameter_name="Color")


WHERE = [("Where", coordinate(0)), ("Wide", coordinate(1))]
program("Ground", GROUND, [("G", "sparse_grass"), ("D", "grass_path_2"), ("L", "forest_leaves_02"), ("R", "red_laterite_soil_stones"),
                           ("E", "gravelly_sand"), ("B", "coast_sand_01")], cover=True)
program("Road", ROAD, [("A", "asphalt_02"), ("F", "asphalt_pit_lane"), ("R", "red_laterite_soil_stones")], WHERE)
program("Paving", PAVING, [("A", "interlocking_concrete_pavers"), ("R", "red_laterite_soil_stones")], WHERE)
program("Concrete", CONCRETE, [("A", "concrete_wall_008")])
program("Kerb", KERB, [("A", "concrete_wall_008")], WHERE)
program("Water", WATER, extra=[("Seconds", seconds)])
program("Paint", PLAIN, extra=[("Tint", tint)])
program("Leaf", LEAF, extra=[("Tint", vertex_color), ("Own", own_number)], leaf=True)
program("Bark", BARK, extra=[("Tint", vertex_color)])
HOUSE = [("Tint", vertex_color), ("Own", own_number)]
program("Wall", WALL, [("A", "concrete_wall_008")], HOUSE + [("Inside", inside)])
program("Tile", TILE, extra=HOUSE)
program("Joinery", JOINERY, extra=HOUSE)
program("Glass", GLASS, extra=HOUSE)
