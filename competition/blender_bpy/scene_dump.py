"""Run a generated script in an empty Blender scene, then write the scene as JSON.

Runs inside Blender:
    blender -b --factory-startup --python scene_dump.py -- SCRIPT.py OUT.json [FRAMES]

FRAMES is a comma-separated list of frames at which every object's world transform is sampled (for keyframe
checks). The JSON holds the script's error (or null) and the scene as it stands after the script, even when the
script failed part way, so a checker can tell "crashed" from "ran but built the wrong scene".
"""

import json
import math
import sys
import traceback

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1 :]
script_path, out_path = argv[0], argv[1]
frames = [int(f) for f in argv[2].split(",") if f] if len(argv) > 2 and argv[2] else []

# Start from a truly empty scene: no default cube, camera or light.
bpy.ops.wm.read_factory_settings(use_empty=True)

error = None
code = open(script_path, encoding="utf-8").read()
try:
    exec(compile(code, "generated.py", "exec"), {"__name__": "__main__"})
except BaseException:  # SystemExit included: a script that calls sys.exit() still gets its scene dumped
    lines = traceback.format_exc().strip().splitlines()
    error = "\n".join(lines[-6:])


ID_BOOKKEEPING = {"rna_type", "name_full", "session_uid", "deep_hash", "id_type", "is_evaluated", "original",
                  "users", "use_fake_user", "use_extra_user", "is_embedded_data", "tag", "is_runtime_data",
                  "library", "library_weak_reference", "override_library", "preview", "asset_data", "is_missing",
                  "is_library_indirect", "is_editmode"}


def json_safe(v):
    try:
        json.dumps(v, allow_nan=False)
        return True
    except (TypeError, ValueError):
        return False


def simple_props(idblock):
    """Every plain RNA property (bool, int, float, enum, string, short float vectors) of a datablock."""
    out = {}
    for p in idblock.bl_rna.properties:
        if p.identifier in ID_BOOKKEEPING or p.is_hidden:
            continue
        try:
            v = getattr(idblock, p.identifier)
        except Exception:
            continue
        if p.type in ("BOOLEAN", "INT", "FLOAT"):
            if getattr(p, "is_array", False) or getattr(p, "array_length", 0) > 0:
                try:
                    v = [float(x) for x in v]
                except TypeError:
                    continue
                if len(v) > 16:
                    continue
            out[p.identifier] = v
        elif p.type == "ENUM":
            out[p.identifier] = sorted(v) if isinstance(v, set) else v
        elif p.type == "STRING":
            out[p.identifier] = v
        elif p.type == "POINTER" and v is not None and hasattr(v, "name") and isinstance(getattr(v, "name"), str):
            out[p.identifier] = v.name
        if p.identifier in out and not json_safe(out[p.identifier]):
            del out[p.identifier]
    return out


def socket_value(node, name):
    s = node.inputs.get(name)
    if s is None or not hasattr(s, "default_value"):
        return None
    v = s.default_value
    try:
        return [float(x) for x in v]
    except TypeError:
        return float(v)


def material_info(mat):
    info = {"name": mat.name, "use_nodes": bool(getattr(mat, "use_nodes", False)),
            "diffuse_color": [float(x) for x in mat.diffuse_color]}
    if mat.node_tree:
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            p = {}
            for name in ("Base Color", "Metallic", "Roughness", "IOR", "Alpha", "Emission Color",
                         "Emission Strength", "Transmission Weight", "Coat Weight", "Subsurface Weight",
                         "Specular IOR Level", "Sheen Weight"):
                p[name] = socket_value(bsdf, name)
            p["linked"] = sorted(s.name for s in bsdf.inputs if s.is_linked)
            info["principled"] = p
            out_node = next((n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
            info["principled_connected"] = bool(
                out_node and any(l.from_node == bsdf for l in mat.node_tree.links if l.to_node == out_node))
    return info


scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
objects = {}
for o in scene.objects:
    e = o.evaluated_get(dg)
    mw = e.matrix_world
    corners = [mw @ Vector(c) for c in e.bound_box]
    d = {
        "type": o.type,
        "data_name": o.data.name if o.data else None,
        "location": list(mw.translation),
        "local_location": list(o.location),
        "rotation_deg": [math.degrees(a) for a in o.rotation_euler],
        "scale": list(o.scale),
        "dimensions": list(e.dimensions),
        "bbox_min": [min(c[i] for c in corners) for i in range(3)],
        "bbox_max": [max(c[i] for c in corners) for i in range(3)],
        "parent": o.parent.name if o.parent else None,
        "collections": [c.name for c in o.users_collection],
        "hide_render": o.hide_render,
        "modifiers": [dict(simple_props(m), type=m.type, name=m.name) for m in o.modifiers],
        "materials": [s.material.name if s.material else None for s in o.material_slots],
        "forward": list((mw.to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()),
    }
    if o.type == "MESH":
        try:
            m = e.to_mesh()
            d["mesh"] = {"verts": len(m.vertices), "faces": len(m.polygons),
                         "smooth_faces": sum(1 for p in m.polygons if p.use_smooth)}
            bm = bmesh.new()
            bm.from_mesh(m)
            bm.transform(mw)
            d["mesh"]["volume"] = abs(bm.calc_volume())
            # Axes along which a ray through the bounding-box center passes the mesh without a hit (a through hole).
            tree = BVHTree.FromBMesh(bm)
            center = Vector([(d["bbox_min"][i] + d["bbox_max"][i]) / 2 for i in range(3)])
            clear = []
            for ax in range(3):
                direction = Vector([1.0 if i == ax else 0.0 for i in range(3)])
                if tree.ray_cast(center - direction * 1000.0, direction, 2000.0)[0] is None:
                    clear.append(ax)
            d["mesh"]["clear_axes"] = clear
            bm.free()
            e.to_mesh_clear()
        except Exception:
            pass
    if o.type in ("LIGHT", "CAMERA"):
        d["data"] = simple_props(o.data)
    objects[o.name] = d

samples = {}
for f in frames:
    scene.frame_set(f)
    samples[str(f)] = {o.name: {"location": list(o.matrix_world.translation),
                                "rotation_deg": [math.degrees(a) for a in o.matrix_world.to_euler()],
                                "scale": list(o.matrix_world.to_scale())} for o in scene.objects}

world = None
if scene.world:
    world = {"name": scene.world.name, "color": [float(x) for x in scene.world.color]}
    if scene.world.node_tree:
        bg = next((n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            world["background"] = {"color": socket_value(bg, "Color"), "strength": socket_value(bg, "Strength")}

r = scene.render
scene_info = {
    "camera": scene.camera.name if scene.camera else None,
    "engine": r.engine,
    "resolution": [r.resolution_x, r.resolution_y, r.resolution_percentage],
    "fps": r.fps / r.fps_base,
    "frame_start": scene.frame_start,
    "frame_end": scene.frame_end,
    "cycles_samples": getattr(getattr(scene, "cycles", None), "samples", None),
    "eevee_samples": getattr(getattr(scene, "eevee", None), "taa_render_samples", None),
    "unit_system": scene.unit_settings.system,
}

out = {
    "error": error,
    "blender": bpy.app.version_string,
    "objects": objects,
    "materials": {m.name: material_info(m) for m in bpy.data.materials if m.users > 0},
    "collections": {c.name: {"objects": [o.name for o in c.objects],
                             "children": [ch.name for ch in c.children]} for c in bpy.data.collections},
    "world": world,
    "scene": scene_info,
    "samples": samples,
}
with open(out_path, "w", encoding="utf-8") as fh:
    json.dump(out, fh)
