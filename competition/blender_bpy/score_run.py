"""Run a generation file's scripts in Blender (Modal) and score them against the requests' checks.

    python score_run.py --tasks runs/pilot_tasks.jsonl --gen runs/pilot/glm53.jsonl

Writes <gen>.dumps.jsonl (scene dumps) and <gen>.scored.jsonl (per-item verdicts) and prints a per-family table.
"""

import argparse
import collections
import json
import os
import subprocess
import sys

from check import score

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--gen", required=True)
    ap.add_argument("--rerun", action="store_true", help="run Blender again even if a dumps file exists")
    a = ap.parse_args()
    tasks = {t["id"]: t for t in load(a.tasks)}
    gen = {g["id"]: g for g in load(a.gen)}
    base = a.gen[:-len(".jsonl")]
    scripts, dumps_path = base + ".scripts.jsonl", base + ".dumps.jsonl"
    if a.rerun or not os.path.exists(dumps_path):
        with open(scripts, "w", encoding="utf-8") as fh:
            for i, g in gen.items():
                if i in tasks:
                    fh.write(json.dumps({"id": i, "code": g.get("code", ""), "frames": tasks[i]["frames"]}) + "\n")
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        subprocess.run([sys.executable, "-m", "modal", "run", os.path.join(HERE, "blender_modal.py"),
                        "--inp", scripts, "--out", dumps_path], check=True, env=env, capture_output=True)
    dumps = {d["id"]: d["dump"] for d in load(dumps_path)}
    per = collections.defaultdict(lambda: [0, 0, 0, 0.0])
    with open(base + ".scored.jsonl", "w", encoding="utf-8") as fh:
        for i, t in tasks.items():
            d = dumps.get(i, {"error": "no output", "objects": {}})
            if not gen.get(i, {}).get("code", "").strip():
                d = {"error": "no script in the reply", "objects": {}}
            s = score(t, d)
            for key in (t["family"], "ALL"):
                p = per[key]
                p[0] += 1
                p[1] += s["ran"]
                p[2] += s["passed"]
                p[3] += s["frac"]
            fh.write(json.dumps({"id": i, "family": t["family"], **s, "error": d.get("error")}) + "\n")
    print(f"{os.path.basename(a.gen)}")
    print(f"{'family':12} {'n':>4} {'runs':>6} {'passes':>7} {'checks':>7}")
    for k in sorted(per, key=lambda k: (k == "ALL", k)):
        n, ran, ok, frac = per[k]
        print(f"{k:12} {n:4d} {ran / n:6.0%} {ok / n:7.0%} {frac / n:7.0%}")


if __name__ == "__main__":
    main()
