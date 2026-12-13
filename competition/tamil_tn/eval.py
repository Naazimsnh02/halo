"""Evaluate a served model on fresh eval items for one seed, plus the fixed real-text set.

    python competition/tamil_tn/eval.py --model <served name> --seed 1 [--base-url $VLLM_SERVER_URL] [--style]

Seed 1000 is the frozen set (data/eval.jsonl); any other seed redraws every item from the eval-only templates.
Writes runs/eval_s<seed>_<model>.jsonl (predictions) and .json (scores by split and class), and prints the report.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys

from score import score

HERE = pathlib.Path(__file__).parent


def build_items(seed: int) -> pathlib.Path:
    path = HERE / "data" / ("eval.jsonl" if seed == 1000 else f"eval_s{seed}.jsonl")
    if seed != 1000:
        subprocess.run([sys.executable, "build_sets.py", "--eval-only", "--eval-seed", str(seed),
                        "--eval-out", str(path.relative_to(HERE))], cwd=HERE, check=True, stdout=subprocess.DEVNULL)
    wild = HERE / "data" / "wild.jsonl"
    combined = HERE / "data" / f"eval_s{seed}_all.jsonl"
    with open(combined, "w", encoding="utf-8") as out:
        for src in (path, wild):
            if src.exists():
                out.write(src.read_text(encoding="utf-8"))
    return combined


def report(gold: list[dict], preds: dict[str, str]) -> dict:
    by_split: dict[str, list[dict]] = {}
    for g in gold:
        by_split.setdefault(g.get("split", "eval"), []).append(g)
    result = {"ALL": score(gold, preds)["ALL"]}
    result |= {f"split:{k}": score(v, preds)["ALL"] for k, v in by_split.items()}
    result |= {f"class:{k}": v for k, v in score(gold, preds).items() if k != "ALL"}
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--base-url", default=os.environ.get("VLLM_SERVER_URL", "http://localhost:8000/v1"))
    ap.add_argument("--api-key-env", default=None)
    ap.add_argument("--style", action="store_true")
    ap.add_argument("--preds", help="score an existing predictions file instead of querying a server")
    args = ap.parse_args()

    items = build_items(args.seed)
    tag = args.model.replace("/", "_") + ("_style" if args.style else "")
    preds_path = pathlib.Path(args.preds) if args.preds else HERE / "runs" / f"eval_s{args.seed}_{tag}.jsonl"
    if not args.preds:
        cmd = [sys.executable, "predict.py", str(items), str(preds_path), "--model", args.model,
               "--base-url", args.base_url, "--max-tokens", "2048"]
        cmd += ["--api-key-env", args.api_key_env] if args.api_key_env else []
        cmd += ["--style"] if args.style else []
        subprocess.run(cmd, cwd=HERE, check=True)
    gold = [json.loads(line) for line in open(items, encoding="utf-8")]
    preds = {r["id"]: r["prediction"] for r in map(json.loads, open(preds_path, encoding="utf-8"))}
    result = report(gold, preds)
    preds_path.with_suffix(".json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    for key, s in result.items():
        print(f"{key:20} n={s['n']:5}  match {s['match']:6.1%}  faithful {s['faithful']:6.1%}  digits {s['digits_left']:5.1%}")


if __name__ == "__main__":
    main()
