"""Keep machine-labelled real sentences only when deterministic checks pass, then pick a training subset.

    python pseudo_select.py data/pool_real.jsonl runs/pseudo/pool_preds.jsonl data/pseudo.jsonl --n 4000

A row is kept when the value verifier accepts the labelled reading, no digit or figure symbol is left, and every
word that is not next to a figure is copied unchanged and in order (Latin words included). The subset favours rows
with Latin letters, separators between digits and several figures, then fills up at random (seed 0).
"""
from __future__ import annotations

import argparse
import difflib
import json
import random
import re

from generator import INSTRUCTION
from score import _words
from verifier import verify

DIGIT = re.compile(r"[0-9௦-௯]")
HARD = {"latin": re.compile(r"[A-Za-z]"), "separator": re.compile(r"\d\s?[-–/:]\s?\d"), "multi": re.compile(r"(\d[\d,.]*\D+){3,}")}


def words_kept(src: str, out: str) -> bool:
    toks = src.split()
    near = set()
    for i, t in enumerate(toks):
        if DIGIT.search(t):
            near.update({i - 1, i, i + 1})
    needed = [w for i, t in enumerate(toks) if i not in near for w in _words(t)]
    hay = iter(_words(out))
    return all(w in hay for w in needed)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pool")
    ap.add_argument("preds")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=4000)
    args = ap.parse_args()
    pool = {r["id"]: r for r in map(json.loads, open(args.pool, encoding="utf-8"))}
    preds = {r["id"]: r["prediction"] for r in map(json.loads, open(args.preds, encoding="utf-8"))}
    kept, why = [], {"verifier": 0, "copy": 0, "empty": 0}
    for pid, pred in preds.items():
        src = pool[pid]["input"]
        if not pred.strip():
            why["empty"] += 1
        elif not verify(src, pred).ok:
            why["verifier"] += 1
        elif not words_kept(src, pred):
            why["copy"] += 1
        else:
            kept.append((pid, src, pred))
    rng = random.Random(0)
    rng.shuffle(kept)
    hard = [k for k in kept if any(rx.search(k[1]) for rx in HARD.values())]
    easy = [k for k in kept if k not in hard]
    chosen = hard[: args.n * 6 // 10]
    chosen += easy[: args.n - len(chosen)]
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        for pid, src, pred in sorted(chosen):
            f.write(json.dumps({"id": f"pseudo-{pid}", "messages": [
                {"role": "system", "content": INSTRUCTION}, {"role": "user", "content": src},
                {"role": "assistant", "content": pred}]}, ensure_ascii=False) + "\n")
    print(f"labelled {len(preds)}  rejected {why}  kept {len(kept)} (hard {len(hard)})  written {len(chosen)}")


if __name__ == "__main__":
    main()
