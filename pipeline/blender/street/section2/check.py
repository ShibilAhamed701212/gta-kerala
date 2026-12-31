"""Pass directory with <site>.glb and <site>.json (solved cameras) after --."""

import bpy, sys, json, math
from pathlib import Path
from mathutils import Matrix

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parent))
from survey import *

models = Path(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 1
sc.cycles.use_denoising = True
sc.render.resolution_x = 1211
sc.render.resolution_y = 908
sc.render.resolution_percentage = 100
sc.world = bpy.data.worlds.new("Day")
sc.world.color = (0.83, 0.87, 0.95)
sc.world.use_nodes = True
sc.world.node_tree.nodes.get("Background").inputs[0].default_value = (
    0.78,
    0.84,
    0.94,
    1,
)
sc.cycles.max_bounces = 2
sc.render.use_persistent_data = True
bpy.ops.object.light_add(type="SUN", rotation=(-0.72, -0.52, 0.12))
bpy.context.object.data.energy = 1.7
sc.view_settings.view_transform = "Standard"
bpy.ops.import_scene.gltf(
    filepath=str(base.parents[3] / "assets/maps/mgroad/street-2.glb")
)
front = json.load(open(base / "fronts.json"))
shots = []
for n, key in [
    ("sulson", "sulson-1"),
    ("salco", "salco-1"),
    ("aramana", "aramana-1"),
    ("silks", "silks-1"),
    ("beauty", None),
    ("adnox", "adnox-1"),
]:
    L, R = en(front[n]["front"])
    angle = math.atan2(*(R - L)[::-1])
    M = Matrix.Translation((*L, 0.19)) @ Matrix.Rotation(angle, 4, "Z")
    M = M @ Matrix.Translation((-front[n].get("left_x", 0), 0, 0))
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=str(models / (n + ".glb")))
    for obj in set(sc.objects) - before:
        if obj.parent is None:
            obj.matrix_world = M @ obj.matrix_world
    if key:
        q = json.load(open(models / (n + ".json")))["photos"][key]["camera"]
        q[2] -= front[n]["ground"]
        r, u, f = rot(*q[3:6])
        bpy.ops.object.camera_add()
        o = bpy.context.object
        o.data.lens = 36 * q[6] / 1211
        o.data.sensor_fit = "HORIZONTAL"
        o.matrix_world = M @ Matrix(
            [(*row, x) for row, x in zip(np.array([r, u, -f]).T, q)] + [(0, 0, 0, 1)]
        )
        shots.append((key, o))
for k, o in shots:
    sc.camera = o
    sc.render.filepath = str(base / "renders" / (k + ".png"))
    bpy.ops.render.render(write_still=True)
