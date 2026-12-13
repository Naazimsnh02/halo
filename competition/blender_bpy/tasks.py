"""Seeded generator of Blender scripting requests, each with the checks its scene must pass.

    python tasks.py --seed 1 --per-family 12 --out runs/pilot_tasks.jsonl

A request is a plain-English description of a scene. Its checks read only the scene the script leaves behind
(scene_dump.py), never the code, so any script that builds the right scene passes.
"""

import argparse
import json
import math
import random

SYSTEM_PROMPT = (
    "You write Python scripts for Blender 5.3 (bpy). The script runs headless with `blender -b --python` in an "
    "empty scene: there are no objects, cameras or lights. Units are meters, angles are degrees unless stated "
    "otherwise, and colors are linear RGB values. Give objects, materials and collections exactly the names "
    "requested. Reply with one ```python code block and nothing else."
)


def fmt(x):
    return f"{x:g}"


def vec(v):
    return "(" + ", ".join(fmt(a) for a in v) + ")"


def pick(r, lo, hi, step):
    n = int(round((hi - lo) / step))
    return round(lo + step * r.randint(0, n), 4)


def color(r):
    return [pick(r, 0.0, 1.0, 0.05) for _ in range(3)]


NAMES = ["Crate", "Pillar", "Block", "Plinth", "Slab", "Beam", "Tower", "Base", "Panel", "Brick", "Shelf", "Box"]
ROUND = ["Orb", "Ball", "Globe", "Bead", "Dome", "Marble"]
MATS = ["Steel", "RedPaint", "Glass", "Gold", "Rubber", "Neon", "Clay", "Ceramic", "Plastic", "Chrome"]


def box_spec(r, name):
    size = [pick(r, 0.2, 3.0, 0.1) for _ in range(3)]
    if r.random() < 0.5:
        xy = [pick(r, -4, 4, 0.5), pick(r, -4, 4, 0.5)]
        center = [xy[0], xy[1], round(size[2] / 2, 4)]
        where = f"resting on the ground (its bottom at Z=0), centered at X={fmt(xy[0])}, Y={fmt(xy[1])}"
    else:
        center = [pick(r, -4, 4, 0.5), pick(r, -4, 4, 0.5), pick(r, 0, 3, 0.5)]
        where = f"with its center at {vec(center)}"
    text = (f"a box named '{name}' that is {fmt(size[0])} m along X, {fmt(size[1])} m along Y and "
            f"{fmt(size[2])} m tall, {where}")
    return text, [{"kind": "object", "name": name, "type": "MESH", "bbox_size": size, "bbox_center": center}]


def round_spec(r, name):
    kind = r.choice(["sphere", "cylinder", "cone", "torus"])
    c = [pick(r, -4, 4, 0.5), pick(r, -4, 4, 0.5), pick(r, 0, 3, 0.5)]
    if kind == "sphere":
        rad = pick(r, 0.2, 2.0, 0.1)
        return (f"a UV sphere named '{name}' with radius {fmt(rad)} m centered at {vec(c)}",
                [{"kind": "object", "name": name, "type": "MESH", "bbox_size": [2 * rad] * 3, "bbox_center": c,
                  "tol_rel": 0.02}])
    if kind == "cylinder":
        rad, h = pick(r, 0.1, 1.5, 0.1), pick(r, 0.2, 3.0, 0.1)
        return (f"a cylinder named '{name}' with radius {fmt(rad)} m and height {fmt(h)} m, standing upright with "
                f"its center at {vec(c)}",
                [{"kind": "object", "name": name, "type": "MESH", "bbox_size": [2 * rad, 2 * rad, h],
                  "bbox_center": c, "tol_rel": 0.02}])
    if kind == "cone":
        rad, h = pick(r, 0.2, 1.5, 0.1), pick(r, 0.3, 3.0, 0.1)
        z0 = pick(r, 0, 2, 0.5)
        return (f"a cone named '{name}' with base radius {fmt(rad)} m and height {fmt(h)} m, pointing up, with its "
                f"base sitting at Z={fmt(z0)} centered on X={fmt(c[0])}, Y={fmt(c[1])}",
                [{"kind": "object", "name": name, "type": "MESH", "bbox_size": [2 * rad, 2 * rad, h],
                  "bbox_center": [c[0], c[1], round(z0 + h / 2, 4)], "tol_rel": 0.02}])
    big, small = pick(r, 0.5, 2.0, 0.1), pick(r, 0.05, 0.4, 0.05)
    return (f"a torus named '{name}' lying flat, with major radius {fmt(big)} m and minor radius {fmt(small)} m, "
            f"centered at {vec(c)}",
            [{"kind": "object", "name": name, "type": "MESH", "bbox_size": [2 * (big + small)] * 2 + [2 * small],
              "bbox_center": c, "tol_rel": 0.02}])


def fam_primitives(r):
    n = r.randint(1, 3)
    names = r.sample(NAMES, n)
    parts, checks = [], []
    for i, nm in enumerate(names):
        if i == 0 or r.random() < 0.5:
            t, c = box_spec(r, nm)
        else:
            t, c = round_spec(r, f"{r.choice(ROUND)}{i}")
        parts.append(t)
        checks += c
    if r.random() < 0.3:
        deg = r.choice([15, 30, 45, 60, 90, 120])
        nm = checks[0]["name"]
        parts.append(f"then rotate '{nm}' by {deg} degrees around the Z axis")
        checks[0] = {k: v for k, v in checks[0].items() if k != "bbox_size"}
        checks.append({"kind": "rotation", "name": nm, "axis": 2, "deg": deg})
    return "Create " + "; ".join(parts) + ".", checks, []


def principled_spec(r):
    vals, text = {}, []
    base = color(r)
    vals["Base Color"] = base + [1.0]
    text.append(f"base color {vec(base)}")
    vals["Metallic"] = pick(r, 0, 1, 0.1)
    vals["Roughness"] = pick(r, 0, 1, 0.05)
    text.append(f"metallic {fmt(vals['Metallic'])}, roughness {fmt(vals['Roughness'])}")
    extra = r.sample(["emission", "alpha", "transmission", "coat", "ior"], r.randint(0, 2))
    if "emission" in extra:
        ec, es = color(r), pick(r, 0.5, 20, 0.5)
        vals["Emission Color"] = ec + [1.0]
        vals["Emission Strength"] = es
        text.append(f"emission color {vec(ec)} at strength {fmt(es)}")
    if "alpha" in extra:
        vals["Alpha"] = pick(r, 0.1, 0.9, 0.1)
        text.append(f"alpha {fmt(vals['Alpha'])}")
    if "transmission" in extra:
        vals["Transmission Weight"] = pick(r, 0.5, 1.0, 0.1)
        text.append(f"transmission {fmt(vals['Transmission Weight'])}")
    if "coat" in extra:
        vals["Coat Weight"] = pick(r, 0.2, 1.0, 0.1)
        text.append(f"clearcoat (coat weight) {fmt(vals['Coat Weight'])}")
    if "ior" in extra:
        vals["IOR"] = pick(r, 1.1, 2.4, 0.05)
        text.append(f"IOR {fmt(vals['IOR'])}")
    return ", ".join(text), vals


def fam_materials(r):
    n = r.randint(1, 2)
    objs = r.sample(NAMES + ROUND, n)
    mats = r.sample(MATS, n)
    parts, checks = [], []
    for i, (o, m) in enumerate(zip(objs, mats)):
        shape = r.choice(["cube of size 1 m", "UV sphere of radius 0.5 m", "cylinder of radius 0.4 m and height 1 m"])
        loc = [i * 2.5, 0, 0.5]
        desc, vals = principled_spec(r)
        parts.append(f"a {shape} named '{o}' at {vec(loc)} with a new material '{m}' using the Principled BSDF "
                     f"with {desc}")
        checks.append({"kind": "object", "name": o, "type": "MESH", "bbox_center": loc, "tol_abs": 0.05})
        checks.append({"kind": "material", "object": o, "material": m, "principled": vals})
    return "Create " + "; and ".join(parts) + ".", checks, []


def fam_modifiers(r):
    which = r.sample(["array", "bevel", "subsurf", "mirror", "solidify"], r.randint(1, 2))
    if "solidify" in which and len(which) > 1:
        which = ["solidify"]
    name = r.choice(NAMES)
    checks, text = [], []
    if "solidify" in which:
        sz, t = pick(r, 1, 4, 0.5), pick(r, 0.02, 0.3, 0.02)
        text.append(f"Create a {fmt(sz)} m by {fmt(sz)} m plane named '{name}' lying flat at the origin and give it "
                    f"a Solidify modifier with thickness {fmt(t)} m")
        checks.append({"kind": "modifier", "name": name, "type": "SOLIDIFY", "props": {"thickness": t}})
        checks.append({"kind": "object", "name": name, "bbox_size": [sz, sz, t], "tol_abs": 0.005})
        return ". ".join(text) + ".", checks, []
    s = pick(r, 0.2, 1.5, 0.1)
    loc = [pick(r, 0.5, 3, 0.5) if "mirror" in which else 0.0, 0.0, round(s / 2, 4)]
    text.append(f"Create a cube named '{name}' with {fmt(s)} m sides, its center at {vec(loc)}")
    for w in which:
        if w == "array":
            n, gap, ax = r.randint(2, 8), pick(r, 0, 1, 0.1), r.choice([0, 1])
            text.append(f"add an Array modifier making {n} copies in a row along {'XY'[ax]} with a {fmt(gap)} m gap "
                        f"between neighbouring copies")
            checks.append({"kind": "modifier", "name": name, "type": "ARRAY", "props": {"count": n}})
            if "mirror" not in which:
                checks.append({"kind": "extent", "name": name, "axis": ax, "length": round(n * s + (n - 1) * gap, 4)})
        elif w == "bevel":
            wd, seg = pick(r, 0.01, 0.1, 0.01), r.randint(1, 6)
            text.append(f"add a Bevel modifier with width {fmt(wd)} m and {seg} segments")
            checks.append({"kind": "modifier", "name": name, "type": "BEVEL", "props": {"width": wd, "segments": seg}})
        elif w == "subsurf":
            lv, rl = r.randint(1, 3), r.randint(2, 4)
            text.append(f"add a Subdivision Surface modifier with {lv} viewport levels and {rl} render levels")
            checks.append({"kind": "modifier", "name": name, "type": "SUBSURF",
                           "props": {"levels": lv, "render_levels": rl}})
        elif w == "mirror":
            text.append("add a Mirror modifier that mirrors it across the X axis through the world origin")
            checks.append({"kind": "modifier", "name": name, "type": "MIRROR"})
            checks.append({"kind": "symmetric", "name": name, "axis": 0})
    return ", then ".join(text) + ".", checks, []


def fam_lights(r):
    n = r.randint(1, 2)
    kinds = r.sample(["POINT", "SUN", "SPOT", "AREA"], n)
    parts, checks = [], []
    for k in kinds:
        nm = {"POINT": "Bulb", "SUN": "Sunlight", "SPOT": "Spotlight", "AREA": "Softbox"}[k] + str(r.randint(1, 9))
        loc = [pick(r, -5, 5, 0.5), pick(r, -5, 5, 0.5), pick(r, 1, 8, 0.5)]
        col = color(r)
        props = {"color": col}
        if k == "SUN":
            e = pick(r, 0.5, 10, 0.5)
            t = f"a sun light named '{nm}' at {vec(loc)} with strength {fmt(e)} and color {vec(col)}"
        else:
            e = pick(r, 50, 2000, 50)
            t = f"a {k.lower()} light named '{nm}' at {vec(loc)} with power {fmt(e)} W and color {vec(col)}"
        props["energy"] = e
        if k == "SPOT":
            ang, bl = r.choice([20, 30, 45, 60, 75, 90]), pick(r, 0, 1, 0.1)
            t += f", a {ang} degree cone angle and blend {fmt(bl)}"
            props["spot_size"] = math.radians(ang)
            props["spot_blend"] = bl
        if k == "AREA":
            sz = pick(r, 0.5, 4, 0.5)
            t += f", square shape with size {fmt(sz)} m"
            props["size"] = sz
        parts.append(t)
        checks.append({"kind": "object", "name": nm, "type": "LIGHT", "location": loc, "data": props,
                       "data_type": k})
    return "Add " + "; and ".join(parts) + ".", checks, []


def fam_camera(r):
    nm = r.choice(["MainCam", "ShotCam", "Camera_A", "HeroCam", "Overview"])
    loc = [pick(r, -10, 10, 1), pick(r, -10, -3, 1), pick(r, 1, 8, 0.5)]
    target = [pick(r, -2, 2, 0.5), pick(r, -2, 2, 0.5), pick(r, 0, 2, 0.5)]
    lens = r.choice([18, 24, 28, 35, 50, 85, 105, 135])
    tgt_name = r.choice(NAMES)
    text = (f"Create a cube named '{tgt_name}' with 1 m sides centered at {vec(target)}. Add a camera named '{nm}' at "
            f"{vec(loc)} with a {lens} mm focal length, pointed so it looks straight at the center of '{tgt_name}', "
            f"and make it the scene's active camera.")
    checks = [{"kind": "object", "name": tgt_name, "type": "MESH", "bbox_center": target},
              {"kind": "object", "name": nm, "type": "CAMERA", "location": loc, "data": {"lens": lens}},
              {"kind": "looks_at", "name": nm, "target": target, "max_deg": 1.0},
              {"kind": "scene", "props": {"camera": nm}}]
    if r.random() < 0.4:
        res = r.choice([[1920, 1080], [1080, 1920], [1280, 720], [2048, 2048], [3840, 2160]])
        text += f" Set the render resolution to {res[0]} x {res[1]} at 100%."
        checks.append({"kind": "scene", "props": {"resolution": res + [100]}})
    return text, checks, []


def fam_hierarchy(r):
    coll = r.choice(["Props", "Furniture", "Set_Dressing", "Background", "Hero_Assets"])
    parent = r.choice(["Rig", "Root", "Pivot", "Anchor"])
    child = r.choice(NAMES)
    p = [pick(r, -3, 3, 0.5), pick(r, -3, 3, 0.5), pick(r, 0, 2, 0.5)]
    off = [pick(r, -2, 2, 0.5), pick(r, -2, 2, 0.5), pick(r, 0.5, 2, 0.5)]
    deg = r.choice([0, 90, 180, -90])
    text = (f"Create a new collection named '{coll}' linked to the scene. Inside it, add an empty named '{parent}' at "
            f"{vec(p)} and a cube named '{child}' with 0.5 m sides. Parent '{child}' to '{parent}' so that the cube's "
            f"center sits at an offset of {vec(off)} from the empty in world space.")
    rad = math.radians(deg)
    rot = [off[0] * math.cos(rad) - off[1] * math.sin(rad), off[0] * math.sin(rad) + off[1] * math.cos(rad), off[2]]
    if deg:
        text += f" Finally rotate '{parent}' by {deg} degrees around Z; the cube must follow its parent."
    final = [round(p[i] + rot[i], 4) for i in range(3)]
    checks = [{"kind": "object", "name": parent, "type": "EMPTY", "location": p, "collection": coll},
              {"kind": "object", "name": child, "type": "MESH", "parent": parent, "bbox_center": final,
               "bbox_size": [0.5] * 3, "collection": coll}]
    return text, checks, []


def fam_animation(r):
    nm = r.choice(NAMES + ROUND)
    fps = r.choice([24, 25, 30, 60])
    frames = sorted(r.sample(range(1, 241), r.randint(2, 4)))
    frames[0] = 1
    frames = sorted(set(frames))
    end = max(frames) + r.choice([0, 10, 20])
    locs = [[pick(r, -5, 5, 0.5), pick(r, -5, 5, 0.5), pick(r, 0, 3, 0.5)] for _ in frames]
    text = (f"Set the scene to {fps} fps with frames 1 to {end}. Create a cube named '{nm}' with 1 m sides and "
            f"animate its location with keyframes: " +
            "; ".join(f"frame {f} at {vec(l)}" for f, l in zip(frames, locs)) + ".")
    checks = [{"kind": "scene", "props": {"fps": fps, "frame_start": 1, "frame_end": end}},
              {"kind": "object", "name": nm, "type": "MESH"}]
    checks += [{"kind": "sample", "name": nm, "frame": f, "location": l} for f, l in zip(frames, locs)]
    if r.random() < 0.5:
        f2, deg = r.choice(frames[1:]), r.choice([45, 90, 180, 270])
        text += f" Also keyframe its Z rotation at 0 degrees on frame 1 and {deg} degrees on frame {f2}."
        checks.append({"kind": "sample", "name": nm, "frame": f2, "rotation_z": deg})
    return text, checks, frames


def fam_composite(r):
    kind = r.choice(["table", "stairs", "grid", "fence"])
    if kind == "table":
        w, d, H, t, leg = pick(r, 0.8, 2.4, 0.1), pick(r, 0.5, 1.2, 0.1), pick(r, 0.6, 1.1, 0.05), 0.05, pick(r, 0.04, 0.1, 0.01)
        text = (f"Build a simple table from separate cube objects: a top named 'TableTop' {fmt(w)} m along X by "
                f"{fmt(d)} m along Y and {fmt(t)} m thick, whose upper surface is at height {fmt(H)} m, centered "
                f"over the origin; and four square legs named 'Leg_1' to 'Leg_4', each {fmt(leg)} m thick, standing "
                f"on the ground and reaching the underside of the top, flush with the top's four corners.")
        boxes = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                boxes.append({"center": [round(sx * (w / 2 - leg / 2), 4), round(sy * (d / 2 - leg / 2), 4),
                                         round((H - t) / 2, 4)], "size": [leg, leg, round(H - t, 4)]})
        checks = [{"kind": "object", "name": "TableTop", "type": "MESH", "bbox_size": [w, d, t],
                   "bbox_center": [0, 0, round(H - t / 2, 4)]},
                  {"kind": "box_set", "prefix": "Leg_", "boxes": boxes}]
        return text, checks, []
    if kind == "stairs":
        n, w, dep, h = r.randint(3, 10), pick(r, 0.8, 2, 0.1), pick(r, 0.2, 0.4, 0.05), pick(r, 0.12, 0.22, 0.01)
        text = (f"Build a staircase of {n} solid steps named 'Step_1' (lowest) to 'Step_{n}'. Each step is a box "
                f"{fmt(w)} m wide along X, centered on X=0, {fmt(dep)} m deep along Y, and reaches from the ground up "
                f"to its tread: step i's top is at i x {fmt(h)} m. Step 1's front edge is at Y=0 and the stairs climb "
                f"towards +Y, each step starting where the previous one ends.")
        boxes = [{"center": [0, round(dep * (i - 0.5), 4), round(i * h / 2, 4)], "size": [w, dep, round(i * h, 4)]}
                 for i in range(1, n + 1)]
        return text, [{"kind": "box_set", "prefix": "Step_", "boxes": boxes, "ordered": True}], []
    if kind == "grid":
        rows, cols, rad, sp = r.randint(2, 5), r.randint(2, 6), pick(r, 0.1, 0.4, 0.05), pick(r, 1, 2, 0.25)
        text = (f"Make a {rows} by {cols} grid of UV spheres (rows along Y, columns along X), each with radius "
                f"{fmt(rad)} m and resting on the ground, spaced {fmt(sp)} m apart center to center, with the whole "
                f"grid centered on the origin. Name them 'Ball_1', 'Ball_2' and so on.")
        boxes = [{"center": [round((c - (cols - 1) / 2) * sp, 4), round((rw - (rows - 1) / 2) * sp, 4), rad],
                  "size": [2 * rad] * 3} for rw in range(rows) for c in range(cols)]
        return text, [{"kind": "box_set", "prefix": "Ball_", "boxes": boxes, "tol_rel": 0.03}], []
    n, gap, ph, pw = r.randint(3, 9), pick(r, 0.8, 2.5, 0.1), pick(r, 0.8, 1.6, 0.1), pick(r, 0.08, 0.15, 0.01)
    length = round((n - 1) * gap + pw, 4)
    text = (f"Build a fence along the X axis: {n} square posts named 'Post_1' to 'Post_{n}', each {fmt(pw)} m thick "
            f"and {fmt(ph)} m tall, standing on the ground at Y=0 with {fmt(gap)} m between post centers, the first "
            f"post centered at X=0. Add one rail named 'Rail', a box 0.1 m tall and 0.05 m deep that runs the full "
            f"length from the outer face of the first post to the outer face of the last, with its top flush with "
            f"the post tops.")
    boxes = [{"center": [round(i * gap, 4), 0, round(ph / 2, 4)], "size": [pw, pw, ph]} for i in range(n)]
    checks = [{"kind": "box_set", "prefix": "Post_", "boxes": boxes},
              {"kind": "object", "name": "Rail", "type": "MESH", "bbox_size": [length, 0.05, 0.1],
               "bbox_center": [round(length / 2 - pw / 2, 4), 0, round(ph - 0.05, 4)]}]
    return text, checks, []


def fam_render(r):
    eng = r.choice(["CYCLES", "EEVEE"])
    res = r.choice([[1920, 1080], [1280, 720], [1080, 1080], [3840, 2160], [1080, 1920]])
    pct = r.choice([50, 75, 100])
    bg, st = color(r), pick(r, 0.2, 3, 0.1)
    samples = r.choice([64, 128, 256, 512])
    text = (f"Configure the scene: render with {'Cycles' if eng == 'CYCLES' else 'EEVEE'}"
            + (f" using {samples} samples" if eng == "CYCLES" else "") +
            f", resolution {res[0]} x {res[1]} at {pct}%, and a world background color {vec(bg)} at strength "
            f"{fmt(st)}. Add a 2 m cube named 'Subject' on the ground at the origin.")
    props = {"resolution": res + [pct]}
    checks = [{"kind": "engine", "engine": eng}, {"kind": "scene", "props": props},
              {"kind": "world", "color": bg, "strength": st},
              {"kind": "object", "name": "Subject", "type": "MESH", "bbox_size": [2, 2, 2], "bbox_center": [0, 0, 1]}]
    if eng == "CYCLES":
        checks.append({"kind": "scene", "props": {"cycles_samples": samples}})
    return text, checks, []


def fam_ring(r):
    n, rad = r.randint(3, 12), pick(r, 1.5, 6, 0.5)
    pr, ph = pick(r, 0.1, 0.4, 0.05), pick(r, 0.5, 3, 0.25)
    start = r.choice([0, 90])
    prefix = r.choice(["Pillar_", "Column_", "Seat_", "Stone_"])
    text = (f"Arrange {n} cylinders in a circle of radius {fmt(rad)} m around the origin, named '{prefix}1' to "
            f"'{prefix}{n}'. Each cylinder has radius {fmt(pr)} m and height {fmt(ph)} m and stands on the ground. "
            f"'{prefix}1' sits on the {'+X' if start == 0 else '+Y'} axis and the rest follow counter-clockwise "
            f"(seen from above) at equal angles.")
    boxes = []
    for i in range(n):
        a = math.radians(start + 360 * i / n)
        boxes.append({"center": [round(rad * math.cos(a), 4), round(rad * math.sin(a), 4), round(ph / 2, 4)],
                      "size": [2 * pr, 2 * pr, ph]})
    return text, [{"kind": "box_set", "prefix": prefix, "boxes": boxes, "ordered": True, "tol_rel": 0.02}], []


def fam_boolean(r):
    name = r.choice(NAMES)
    s, hr = pick(r, 1, 3, 0.5), None
    hr = pick(r, 0.1, round(s / 2 - 0.1, 2), 0.05)
    ax = r.choice([0, 1, 2])
    text = (f"Create a cube named '{name}' with {fmt(s)} m sides resting on the ground at the origin (bottom at Z=0). "
            f"Cut a round hole of radius {fmt(hr)} m straight through its center along the {'XYZ'[ax]} axis: use a "
            f"cylinder named 'Cutter' that is longer than the cube, and a Boolean modifier on '{name}' set to "
            f"Difference with 'Cutter' as its object. Keep the modifier live (do not apply it) and hide 'Cutter' from "
            f"renders and the viewport.")
    checks = [{"kind": "object", "name": name, "type": "MESH", "bbox_size": [s] * 3, "bbox_center": [0, 0, s / 2]},
              {"kind": "modifier", "name": name, "type": "BOOLEAN", "props": {"operation": "DIFFERENCE",
                                                                             "object": "Cutter"}},
              {"kind": "object", "name": "Cutter", "type": "MESH", "hide_render": True},
              {"kind": "hole", "name": name, "axis": ax, "radius": hr, "size": s}]
    return text, checks, []


def fam_staging(r):
    """A small product shot: ground, subject with material, three named lights, a camera aimed at the subject."""
    subj = r.choice(NAMES + ROUND)
    mat = r.choice(MATS)
    gs = pick(r, 6, 20, 2)
    sz = pick(r, 0.5, 2, 0.25)
    desc, vals = principled_spec(r)
    checks = [{"kind": "object", "name": "Ground", "type": "MESH", "bbox_size": [gs, gs, 0], "bbox_center": [0, 0, 0]},
              {"kind": "object", "name": subj, "type": "MESH", "bbox_size": [sz] * 3,
               "bbox_center": [0, 0, round(sz / 2, 4)]},
              {"kind": "material", "object": subj, "material": mat, "principled": vals}]
    lights = []
    for role in ("Key", "Fill", "Rim"):
        loc = [pick(r, -6, 6, 0.5), pick(r, -6, 6, 0.5), pick(r, 2, 6, 0.5)]
        e = pick(r, 100, 1500, 50)
        lights.append(f"an area light named '{role}' at {vec(loc)} with power {fmt(e)} W")
        checks.append({"kind": "object", "name": role, "type": "LIGHT", "location": loc, "data": {"energy": e},
                       "data_type": "AREA"})
        checks.append({"kind": "looks_at", "name": role, "target": [0, 0, round(sz / 2, 4)], "max_deg": 1.0})
    cam = [pick(r, -8, 8, 1), pick(r, -10, -4, 1), pick(r, 1, 5, 0.5)]
    lens = r.choice([35, 50, 85])
    text = (f"Set up a product shot. Add a {fmt(gs)} m square ground plane named 'Ground' at the origin. Put a cube "
            f"named '{subj}' with {fmt(sz)} m sides on the ground at the center, with a new material '{mat}' using the "
            f"Principled BSDF with {desc}. Light it with " + "; ".join(lights) + "; each light aims at the center of "
            f"'{subj}'. Add a camera named 'ShotCam' at {vec(cam)} with a {lens} mm lens aimed at the center of "
            f"'{subj}', and make it the active camera.")
    checks += [{"kind": "object", "name": "ShotCam", "type": "CAMERA", "location": cam, "data": {"lens": lens}},
               {"kind": "looks_at", "name": "ShotCam", "target": [0, 0, round(sz / 2, 4)], "max_deg": 1.0},
               {"kind": "scene", "props": {"camera": "ShotCam"}}]
    return text, checks, []


FAMILIES = {"primitives": fam_primitives, "materials": fam_materials, "modifiers": fam_modifiers,
            "lights": fam_lights, "camera": fam_camera, "hierarchy": fam_hierarchy, "animation": fam_animation,
            "composite": fam_composite, "render": fam_render, "ring": fam_ring, "boolean": fam_boolean,
            "staging": fam_staging}


def build(seed: int, per_family: int, families=None) -> list[dict]:
    rows = []
    for fam in families or FAMILIES:
        r = random.Random(f"{seed}:{fam}")
        for i in range(per_family):
            prompt, checks, frames = FAMILIES[fam](r)
            rows.append({"id": f"s{seed}-{fam}-{i:04d}", "family": fam, "prompt": prompt, "checks": checks,
                         "frames": frames})
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--per-family", type=int, default=12)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.out, "w", encoding="utf-8") as fh:
        for row in build(a.seed, a.per_family):
            fh.write(json.dumps(row) + "\n")
