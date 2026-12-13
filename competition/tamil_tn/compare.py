"""Paired comparison of two models on the dev sets, for the v6 replacement rule. Test sets are never read.

    python compare.py --a runs/daytona/v5_neweval --b runs/daytona/v6a --fresh-a <preds> --fresh-b <preds>

Real sets (wild, wild3, wild4, fresh dev) are scored with match_v6 and values against the current gold in data/;
McNemar's exact test is on the pooled dev items of seed 1. Synthetic is the mean over seeds of eval_hf's scores.
"""
from __future__ import annotations

import argparse
import json
import pathlib
from math import comb

from score import match_v6, values_match

DEV = ("wild", "wild3", "wild4")


def load(path: pathlib.Path) -> dict[str, str]:
    return {r["id"]: r["prediction"] for r in map(json.loads, open(path, encoding="utf-8"))}


def mcnemar(b_only: int, a_only: int) -> float:
    n = b_only + a_only
    if n == 0:
        return 1.0
    k = min(b_only, a_only)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=pathlib.Path, required=True)
    ap.add_argument("--b", type=pathlib.Path, required=True)
    ap.add_argument("--fresh-a", type=pathlib.Path)
    ap.add_argument("--fresh-b", type=pathlib.Path)
    args = ap.parse_args()
    pa, pb = load(args.a / "eval/preds_adapter_seed1.jsonl"), load(args.b / "eval/preds_adapter_seed1.jsonl")
    sets = {name: list(map(json.loads, open(f"data/{name}.jsonl", encoding="utf-8"))) for name in DEV}
    if args.fresh_a and args.fresh_b:
        sets["fresh_dev"] = list(map(json.loads, open("data/fresh_dev.jsonl", encoding="utf-8")))
        pa |= load(args.fresh_a)
        pb |= load(args.fresh_b)
    a_only = b_only = 0
    print(f"{'set':10} {'n':>4}  {'match A':>8} {'match B':>8}  {'values A':>8} {'values B':>8}  A-only B-only")
    for name, gold in sets.items():
        ma = [match_v6(g, pa[g["id"]]) for g in gold]
        mb = [match_v6(g, pb[g["id"]]) for g in gold]
        va = sum(values_match(g, pa[g["id"]]) for g in gold)
        vb = sum(values_match(g, pb[g["id"]]) for g in gold)
        ao = sum(x and not y for x, y in zip(ma, mb))
        bo = sum(y and not x for x, y in zip(ma, mb))
        a_only += ao
        b_only += bo
        n = len(gold)
        print(f"{name:10} {n:4}  {100*sum(ma)/n:7.1f}% {100*sum(mb)/n:7.1f}%  {100*va/n:7.1f}% {100*vb/n:7.1f}%  {ao:6} {bo:6}")
    print(f"pooled dev: B wins {b_only}, A wins {a_only}, McNemar exact p = {mcnemar(b_only, a_only):.2g}")
    print("synthetic (mean of seeds, eval_hf 'synthetic' block):")
    for label, run in (("A", args.a), ("B", args.b)):
        seeds = sorted(run.glob("eval/scores_adapter_seed*.json"))
        blocks = [json.load(open(s))["synthetic"] for s in seeds]
        keys = [k for k, v in blocks[0].items() if isinstance(v, (int, float))]
        print(f"  {label}: " + "  ".join(f"{k} {sum(b[k] for b in blocks)/len(blocks):.2f}" for k in keys))


if __name__ == "__main__":
    main()
