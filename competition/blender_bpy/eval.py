"""Score a model on Blender scripting: generate with vLLM on a Modal GPU, run every script in headless Blender 5.3.1
on Modal, check the scene. One command per model:

    python eval.py --tag base
    python eval.py --tag tuned --adapter <hub repo id | vol:<dir>>
    python eval.py --tag fresh --fresh-seed 4242          # brand-new requests from the generator

Sets: data/test_tasks.jsonl (generator seed 7, 25 per task type, held out of training) and data/test_para.jsonl
(the same requests reworded by paraphrase.py). Each seed samples at temperature 0.7, top-p 0.8. Writes
runs/eval/<tag>/<set>_s<seed>.* and prints per-seed and mean pass rates.
"""

import argparse
import json
import os
import statistics
import subprocess
import sys

import tasks as task_gen

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "Qwen/Qwen3-4B-Instruct-2507"


def sh(args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    r = subprocess.run(args, cwd=HERE, env=env, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{' '.join(args)} failed:\n{r.stdout[-2000:]}\n{r.stderr[-3000:]}")
    return r.stdout


def summary(scored_path):
    rows = [json.loads(line) for line in open(scored_path, encoding="utf-8")]
    return sum(r["ran"] for r in rows) / len(rows), sum(r["passed"] for r in rows) / len(rows), len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--adapter", default="")
    ap.add_argument("--seeds", default="1,2,3")
    ap.add_argument("--sets", default="test,test_para")
    ap.add_argument("--fresh-seed", type=int, default=0, help="score fresh generator items instead of the sets")
    ap.add_argument("--per-family", type=int, default=25)
    a = ap.parse_args()
    out = os.path.join("runs", "eval", a.tag)
    os.makedirs(os.path.join(HERE, out), exist_ok=True)
    sets = {}
    if a.fresh_seed:
        path = os.path.join(out, f"fresh{a.fresh_seed}_tasks.jsonl")
        with open(os.path.join(HERE, path), "w", encoding="utf-8") as fh:
            for row in task_gen.build(a.fresh_seed, a.per_family):
                fh.write(json.dumps(row) + "\n")
        sets[f"fresh{a.fresh_seed}"] = path
    else:
        sets = {s: os.path.join("data", f"{s}_tasks.jsonl" if s == "test" else f"{s}.jsonl") for s in a.sets.split(",")}
    results = {}
    for name, path in sets.items():
        for seed in a.seeds.split(","):
            gen = os.path.join(out, f"{name}_s{seed}.jsonl")
            if not os.path.exists(os.path.join(HERE, gen)):
                sh([sys.executable, "-m", "modal", "run", "modal_vllm.py", "--tasks", path, "--model", a.model,
                    "--out", gen, "--temperature", "0.7", "--seed", seed]
                   + (["--adapter", a.adapter] if a.adapter else []))
            print(sh([sys.executable, "score_run.py", "--tasks", path, "--gen", gen]), flush=True)
            results.setdefault(name, []).append(summary(os.path.join(HERE, gen[:-6] + ".scored.jsonl")))
    print(f"model: {a.model} adapter: {a.adapter or '-'}")
    report = {}
    for name, rs in results.items():
        runs, passes = [r[0] for r in rs], [r[1] for r in rs]
        sd = statistics.stdev(passes) if len(passes) > 1 else 0.0
        report[name] = {"n": rs[0][2], "runs": runs, "passes": passes, "pass_mean": statistics.mean(passes),
                        "pass_sd": sd}
        print(f"{name:10} n={rs[0][2]}  runs {statistics.mean(runs):.1%}  scene correct "
              f"{statistics.mean(passes):.1%} ± {sd:.1%}  per seed {[f'{p:.1%}' for p in passes]}")
    with open(os.path.join(HERE, out, "report.json"), "w", encoding="utf-8") as fh:
        json.dump({"model": a.model, "adapter": a.adapter, "sets": report}, fh, indent=1)


if __name__ == "__main__":
    main()
