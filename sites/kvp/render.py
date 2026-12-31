import bpy, json
from mathutils import Matrix, Vector
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(Path.cwd().name + ".glb").resolve()))
bpy.data.objects["collision"].hide_render = True
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 2
s.cycles.use_denoising = True
s.cycles.max_bounces = 3
s.world = bpy.data.worlds.new("sky")
s.world.color = (0.72, 0.77, 0.79)
s.world.use_nodes = True
s.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.93, 0.98, 1, 1)
s.world.node_tree.nodes.get("Background").inputs[1].default_value = 1.03
s.view_settings.view_transform = "Standard"
bpy.ops.object.light_add(type="SUN", location=(1, -5, 6))
light = bpy.context.object
light.rotation_euler = (1.02, 0.18, -0.19)
light.data.energy = 0.73
light.data.angle = 0.21
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object
s.render.resolution_x = 1211
s.render.resolution_y = 908
s.render.resolution_percentage = 100
for i, c in enumerate(json.load(open("cameras.json"))):
    cam.matrix_world = (
        Matrix.Translation(Vector(c["position"]))
        @ Matrix(c["rotation"]).transposed().to_4x4()
        @ Matrix.Diagonal((1, -1, -1, 1))
    )
    cam.data.lens = c["lens"][0] * 36
    s.render.filepath = "/tmp/view%d.png" % i
    bpy.ops.render.render(write_still=True)
