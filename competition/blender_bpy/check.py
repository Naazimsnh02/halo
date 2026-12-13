"""Score a scene dump against a request's checks.

score(task, dump) -> {"ran": bool, "passed": bool, "frac": float, "failed": [kinds]}
"ran" means the script finished without raising; "passed" means it ran and every check holds.
"""

import math

TOL_ABS = 0.01
TOL_REL = 0.005


def close(a, b, tol_abs=TOL_ABS, tol_rel=TOL_REL):
    if isinstance(b, (list, tuple)):
        return isinstance(a, (list, tuple)) and len(a) >= len(b) and all(
            close(x, y, tol_abs, tol_rel) for x, y in zip(a, b))
    if isinstance(b, str) or isinstance(a, str):
        return a == b
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= tol_abs + tol_rel * abs(float(b))


def angle_close(a, b, tol=0.5):
    d = (float(a) - float(b)) % 360.0
    return min(d, 360.0 - d) <= tol


def bbox(o):
    size = [o["bbox_max"][i] - o["bbox_min"][i] for i in range(3)]
    center = [(o["bbox_max"][i] + o["bbox_min"][i]) / 2 for i in range(3)]
    return size, center


def check_object(c, objs):
    o = objs.get(c["name"])
    if o is None:
        return False
    ta, tr = c.get("tol_abs", TOL_ABS), c.get("tol_rel", TOL_REL)
    size, center = bbox(o)
    if "type" in c and o["type"] != c["type"]:
        return False
    if "bbox_size" in c and not close(size, c["bbox_size"], ta, tr):
        return False
    if "bbox_center" in c and not close(center, c["bbox_center"], max(ta, 0.01), tr):
        return False
    if "location" in c and not close(o["location"], c["location"], ta, tr):
        return False
    if "hide_render" in c and o.get("hide_render") != c["hide_render"]:
        return False
    if "parent" in c and o["parent"] != c["parent"]:
        return False
    if "collection" in c and c["collection"] not in o["collections"]:
        return False
    data = o.get("data", {})
    if "data_type" in c and data.get("type") != c["data_type"]:
        return False
    for k, v in c.get("data", {}).items():
        if not close(data.get(k), v, 0.01, 0.01):
            return False
    return True


def check_material(c, dump):
    o = dump["objects"].get(c["object"])
    if o is None or c["material"] not in o["materials"]:
        return False
    m = dump["materials"].get(c["material"])
    if not m or "principled" not in m or not m.get("principled_connected"):
        return False
    p = m["principled"]
    return all(close(p.get(k), v, 0.01, 0.0) for k, v in c["principled"].items())


def check_modifier(c, objs):
    o = objs.get(c["name"])
    if o is None:
        return False
    for m in o["modifiers"]:
        if m["type"] == c["type"] and all(close(m.get(k), v, 0.001, 0.001) for k, v in c.get("props", {}).items()):
            return True
    return False


def check_box_set(c, objs):
    named = {n: o for n, o in objs.items() if n.startswith(c["prefix"])}
    boxes = c["boxes"]
    if len(named) != len(boxes):
        return False
    tr = c.get("tol_rel", TOL_REL)

    def fits(o, b):
        size, center = bbox(o)
        return close(size, b["size"], TOL_ABS, tr) and close(center, b["center"], TOL_ABS, tr)

    if c.get("ordered"):
        return all(f"{c['prefix']}{i + 1}" in named and fits(named[f"{c['prefix']}{i + 1}"], b)
                   for i, b in enumerate(boxes))
    free = list(named.values())
    for b in boxes:
        hit = next((o for o in free if fits(o, b)), None)
        if hit is None:
            return False
        free.remove(hit)
    return True


def check_looks_at(c, objs):
    o = objs.get(c["name"])
    if o is None:
        return False
    want = [c["target"][i] - o["location"][i] for i in range(3)]
    n = math.sqrt(sum(x * x for x in want)) or 1.0
    cosang = sum(o["forward"][i] * want[i] / n for i in range(3))
    return math.degrees(math.acos(max(-1.0, min(1.0, cosang)))) <= c["max_deg"]


def check_sample(c, dump):
    s = dump.get("samples", {}).get(str(c["frame"]), {}).get(c["name"])
    if s is None:
        return False
    if "location" in c and not close(s["location"], c["location"]):
        return False
    if "rotation_z" in c and not angle_close(s["rotation_deg"][2], c["rotation_z"]):
        return False
    return True


def check_one(c, dump):
    objs = dump.get("objects", {})
    k = c["kind"]
    if k == "object":
        return check_object(c, objs)
    if k == "rotation":
        o = objs.get(c["name"])
        return o is not None and angle_close(o["rotation_deg"][c["axis"]], c["deg"])
    if k == "material":
        return check_material(c, dump)
    if k == "modifier":
        return check_modifier(c, objs)
    if k == "extent":
        o = objs.get(c["name"])
        return o is not None and close(o["bbox_max"][c["axis"]] - o["bbox_min"][c["axis"]], c["length"])
    if k == "symmetric":
        o = objs.get(c["name"])
        a = c["axis"]
        return o is not None and o["bbox_max"][a] > 0.05 and close(o["bbox_min"][a], -o["bbox_max"][a])
    if k == "looks_at":
        return check_looks_at(c, objs)
    if k == "scene":
        sc = dump.get("scene", {})
        return all(close(sc.get(key), v, 0.001, 0.0) for key, v in c["props"].items())
    if k == "engine":
        e = dump.get("scene", {}).get("engine")
        return e == "CYCLES" if c["engine"] == "CYCLES" else e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT")
    if k == "world":
        bg = (dump.get("world") or {}).get("background") or {}
        return close(bg.get("color"), c["color"], 0.01, 0.0) and close(bg.get("strength"), c["strength"], 0.01, 0.0)
    if k == "sample":
        return check_sample(c, dump)
    if k == "box_set":
        return check_box_set(c, objs)
    if k == "hole":
        # A through hole along the axis, and the volume removed matches the requested radius (within 5%,
        # which covers the cutter's polygon count).
        mesh = (objs.get(c["name"]) or {}).get("mesh") or {}
        if c["axis"] not in mesh.get("clear_axes", []) or len(mesh["clear_axes"]) != 1:
            return False
        removed = c["size"] ** 3 - mesh.get("volume", 0.0)
        return close(removed, math.pi * c["radius"] ** 2 * c["size"], 0.0, 0.05)
    raise ValueError(f"unknown check kind {k!r}")


def safe_check(c, dump):
    """A malformed check (a field missing or of the wrong type, as an LLM-authored check can be) fails."""
    try:
        return check_one(c, dump)
    except (KeyError, TypeError, IndexError, AttributeError) as e:
        if c.get("kind") not in KINDS_KNOWN:
            raise ValueError(f"unknown check kind {c.get('kind')!r}") from e
        return False


KINDS_KNOWN = {"object", "rotation", "material", "modifier", "extent", "symmetric", "looks_at", "scene", "engine",
               "world", "sample", "box_set", "hole"}


def score(task: dict, dump: dict) -> dict:
    ran = dump.get("error") is None and "objects" in dump
    results = [(c["kind"], safe_check(c, dump)) for c in task["checks"]]
    ok = sum(r for _, r in results)
    return {"ran": ran, "passed": ran and ok == len(results), "frac": ok / len(results),
            "failed": [k for k, r in results if not r]}
