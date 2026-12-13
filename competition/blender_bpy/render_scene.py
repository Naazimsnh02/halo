"""Run a generated script in an empty Blender scene and render a preview of what it built.

Runs inside Blender:
    blender -b --factory-startup --python render_scene.py -- SCRIPT.py OUT.png [FRAME] [hq]

The script runs unchanged. Then a preview camera is added that frames the visible meshes, leaving flat ground
planes out of the framing, from a three-quarter view, a sun and a soft world are added only if the script made no light, and Cycles renders on the CPU at a low
sample count with denoising. A script that raises still renders whatever it built before the error. Writes
OUT.png and OUT.png.json with the error (or null).
"""

import json
import math
import sys
import traceback

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1 :]
script_path, out_path = argv[0], argv[1]
frame = int(argv[2]) if len(argv) > 2 and argv[2] else None
high_quality = len(argv) > 3 and argv[3] == "hq"

bpy.ops.wm.read_factory_settings(use_empty=True)
error = None
try:
    exec(compile(open(script_path, encoding="utf-8").read(), "generated.py", "exec"), {"__name__": "__main__"})
except BaseException:
    error = "\n".join(traceback.format_exc().strip().splitlines()[-3:])

scene = bpy.context.scene
if frame is not None:
    scene.frame_set(frame)
dg = bpy.context.evaluated_depsgraph_get()
boxes = []
for o in scene.objects:
    if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render:
        e = o.evaluated_get(dg)
        boxes.append([e.matrix_world @ Vector(c) for c in e.bound_box])


def is_ground(box):
    size = [max(p[i] for p in box) - min(p[i] for p in box) for i in range(3)]
    return size[2] < 0.02 * max(size[0], size[1], 1e-6)


# Frame what stands on a ground plane, not the plane itself, so a small build on a wide lawn fills the image.
framed = [b for b in boxes if not is_ground(b)] or boxes
points = [p for b in framed for p in b]
if points:
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
else:
    lo, hi = Vector((-1, -1, 0)), Vector((1, 1, 1))
center, radius = (lo + hi) / 2, max((hi - lo).length / 2, 0.5)

cam_data = bpy.data.cameras.new("PreviewCam")
cam_data.lens = 50
cam_data.clip_end = 10000
cam = bpy.data.objects.new("PreviewCam", cam_data)
scene.collection.objects.link(cam)
direction = Vector((1.0, -1.3, 1.0)).normalized()
fov = 2 * math.atan(18 / cam_data.lens)  # sensor 36 mm, the narrower axis decides
cam.location = center + direction * (radius / math.sin(fov / 2) * 1.08)
cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

half = radius * 6
floor_mesh = bpy.data.meshes.new("PreviewFloor")
floor_mesh.from_pydata([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], [], [(0, 1, 2, 3)])
floor = bpy.data.objects.new("PreviewFloor", floor_mesh)
floor.location = (center.x, center.y, lo.z - 0.002)
scene.collection.objects.link(floor)
floor_mat = bpy.data.materials.new("PreviewFloor")
floor_mat.use_nodes = True
floor_bsdf = floor_mat.node_tree.nodes["Principled BSDF"]
floor_bsdf.inputs["Base Color"].default_value = (0.18, 0.18, 0.2, 1)
floor_bsdf.inputs["Roughness"].default_value = 0.9
floor.data.materials.append(floor_mat)

if not any(o.type == "LIGHT" for o in scene.objects):
    sun = bpy.data.objects.new("PreviewSun", bpy.data.lights.new("PreviewSun", "SUN"))
    sun.data.energy = 3.5
    sun.data.angle = math.radians(8)
    sun.rotation_euler = (math.radians(40), math.radians(0), math.radians(-30))
    scene.collection.objects.link(sun)
if scene.world is None:
    scene.world = bpy.data.worlds.new("PreviewWorld")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.12, 0.13, 0.16, 1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
if high_quality:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 160 if high_quality else 48
scene.cycles.use_denoising = True
r.resolution_x, r.resolution_y = (1280, 960) if high_quality else (640, 480)
r.resolution_percentage = 100
r.film_transparent = False
r.image_settings.file_format = "PNG"
r.filepath = out_path
bpy.ops.render.render(write_still=True)
with open(out_path + ".json", "w", encoding="utf-8") as fh:
    json.dump({"error": error}, fh)
