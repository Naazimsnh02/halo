"""Free-form requests written by an LLM together with checks in check.py's schema.

    python author.py --seed 500 --n 3000 --out runs/free/tasks.jsonl

Each call gets a random theme and writing style and returns one request plus its checks. A row is kept only if
its checks parse and use known kinds. The checks are verified later in the strongest way available: a separate
model call writes a script from the request alone (generate.py), Blender builds it, and the row survives only if
that scene passes the author's checks (score_run.py), so a request and its checks must agree.
"""

import argparse
import concurrent.futures as cf
import json
import random
import re
import time

from openai import OpenAI

from generate import HF_ROUTER, hf_token
from paraphrase import STYLES

KINDS = {"object", "rotation", "material", "modifier", "extent", "symmetric", "looks_at", "scene", "engine", "world",
         "sample", "box_set"}

THEMES = [
    "a park bench", "a bus stop shelter", "a simple house with a pitched roof made of boxes", "a picnic table",
    "a bunk bed", "a desk with a monitor", "a kitchen island with stools", "a dartboard on a wall",
    "a lighthouse made of stacked cylinders", "a robot built from primitives", "a tree made of a cylinder trunk and spheres",
    "a stack of books", "a staircase landing", "a garden planter row", "a podium with three steps for a race",
    "a goal post", "a basketball hoop", "a coffee mug and saucer", "a bowling lane with pins", "a wind turbine",
    "a lamp on a nightstand", "a set of traffic lights", "a crane hook", "a parking lot with car blocks",
    "a museum display with a spotlight", "a product shot of a perfume bottle", "a turntable render setup",
    "a three-point lighting rig", "a night scene with a moon light", "a sunset sky setup",
    "a ceiling fan", "a pendulum swing animation", "an elevator going up", "a sliding door animation",
    "a rotating carousel", "a bouncing cube", "a camera dolly move", "a clock with hands",
    "a pool table with balls", "a domino row", "a picket fence", "a bridge over a gap", "a water tower",
    "a pier with posts", "a stage with spotlights", "a shelf of jars", "a chimney on a roof",
    "a satellite dish", "a hanging sign", "a bird house on a pole", "a column colonnade", "a sofa",
    "a TV stand", "a bathtub", "a bed with pillows", "a wardrobe", "a whiteboard on a stand", "a mailbox row",
    "a kiosk", "a stepping stone path", "an obelisk", "a pyramid", "a dice", "a gift box with a ribbon",
    "a laptop", "a smartphone on a table", "a chess pawn", "a rocket", "a sci-fi crate with bevels",
    "a cushion made smooth with subdivision", "a wall with a window hole", "a pipe with a hole", "a nut and bolt",
    "a donut on a plate", "a candle with a glowing flame light", "neon signage", "a glass vase",
    "a metal sphere sculpture", "a rubber duck from spheres", "a snow globe", "a tabletop game board",
    "a spiral of cubes", "a ring of stones", "a grid of crates in a warehouse", "a row of street lamps",
    "an orbiting moon animation", "a swinging door", "a spinning top animation", "a falling box animation",
    "a collection-organized room", "an empty-parented solar panel array", "a car made of boxes and cylinders",
    "a train with wagons", "a boat hull from boxes", "a tent", "a campfire with a point light",
    "a fireplace", "a staircase spiral", "a ramp", "a skate park quarter pipe from boxes", "a scoreboard",
]

SCHEMA = """Check kinds (JSON objects). Lengths in meters, world space, Z up, ground is Z=0.
- {"kind":"object","name":N,"type":"MESH|LIGHT|CAMERA|EMPTY", optional "bbox_size":[x,y,z], "bbox_center":[x,y,z] (world axis-aligned bounding box of the evaluated mesh, modifiers included), "location":[x,y,z] (object origin, use for lights, cameras, empties), "parent":P, "collection":C, "hide_render":true, "data_type":"POINT|SUN|SPOT|AREA", "data":{...} (light: "energy" watts or sun strength, "color":[r,g,b], "spot_size" radians, "spot_blend", "size"; camera: "lens" mm), "tol_rel":0.02 for round meshes}
- {"kind":"rotation","name":N,"axis":0|1|2,"deg":D}   object Euler rotation in degrees
- {"kind":"material","object":N,"material":M,"principled":{"Base Color":[r,g,b,1],"Metallic":v,"Roughness":v,"IOR":v,"Alpha":v,"Emission Color":[r,g,b,1],"Emission Strength":v,"Transmission Weight":v,"Coat Weight":v}}  only the inputs the request states
- {"kind":"modifier","name":N,"type":"ARRAY|BEVEL|SUBSURF|MIRROR|SOLIDIFY|BOOLEAN","props":{...}}  e.g. ARRAY {"count":n}, BEVEL {"width":w,"segments":s}, SUBSURF {"levels":l,"render_levels":r}, SOLIDIFY {"thickness":t}, BOOLEAN {"operation":"DIFFERENCE","object":"Cutter"}
- {"kind":"looks_at","name":N,"target":[x,y,z],"max_deg":1.0}   a camera or light points at the target
- {"kind":"scene","props":{"camera":N,"resolution":[w,h,percent],"fps":f,"frame_start":a,"frame_end":b,"cycles_samples":s}}
- {"kind":"engine","engine":"CYCLES|EEVEE"}
- {"kind":"world","color":[r,g,b],"strength":s}
- {"kind":"sample","name":N,"frame":F,"location":[x,y,z]} or {"kind":"sample","name":N,"frame":F,"rotation_z":deg}  world transform at a keyframe; list every sampled frame in "frames"
- {"kind":"box_set","prefix":"Leg_","boxes":[{"center":[..],"size":[..]},...],"ordered":false}  exactly these objects named prefix+number, each with that bounding box"""

INSTRUCTIONS = """You write test requests for a model that turns plain-English requests into Blender 5.3 Python scripts.
Write ONE request about: {theme}. Write it as {style}. Use 1 to 8 objects.

Rules:
- The request must pin down everything the checks test: give every object an exact name in single quotes and give
  exact sizes, positions (or placements that follow by simple arithmetic, like "resting on top of"), colors and
  values. Never check anything the request leaves open.
- Checks must follow exactly from the request; work out every derived number carefully (centers of stacked boxes,
  bounding boxes after modifiers, positions after a parent rotates).
- Prefer bounding-box checks for meshes. Cubes and boxes are axis-aligned unless the request rotates them.
- Every check uses one of these kinds:
{schema}

Reply with JSON only: {{"prompt": "...", "frames": [...], "checks": [...]}}"""


def author(client, model, seed, i):
    r = random.Random(f"{seed}:{i}")
    theme, style = r.choice(THEMES), r.choice(STYLES)
    msg = INSTRUCTIONS.format(theme=theme, style=style, schema=SCHEMA)
    for attempt in range(3):
        try:
            resp = client.chat.completions.create(model=model, max_tokens=12000, temperature=1.0,
                                                  messages=[{"role": "user", "content": msg}])
            text = re.sub(r"<think>.*?</think>", "", resp.choices[0].message.content or "", flags=re.S)
            m = re.search(r"\{.*\}", text, re.S)
            spec = json.loads(m.group(0)) if m else None
        except Exception:
            time.sleep(2 ** attempt)
            continue
        if (spec and isinstance(spec.get("prompt"), str) and isinstance(spec.get("checks"), list) and spec["checks"]
                and all(isinstance(c, dict) and c.get("kind") in KINDS for c in spec["checks"])):
            frames = sorted({int(c["frame"]) for c in spec["checks"] if c["kind"] == "sample"})
            return {"id": f"fr{seed}-{i:05d}", "family": "freeform", "theme": theme, "style": style,
                    "prompt": spec["prompt"], "checks": spec["checks"], "frames": frames}
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="Qwen/Qwen4-35B-A3B:deepinfra")
    ap.add_argument("--workers", type=int, default=64)
    a = ap.parse_args()
    client = OpenAI(base_url=HF_ROUTER, api_key=hf_token(), timeout=600)
    kept = 0
    with open(a.out, "w", encoding="utf-8") as fh, cf.ThreadPoolExecutor(a.workers) as ex:
        for row in ex.map(lambda i: author(client, a.model, a.seed, i), range(a.n)):
            if row:
                kept += 1
                fh.write(json.dumps(row) + "\n")
    print(f"authored {kept}/{a.n}")


if __name__ == "__main__":
    main()
