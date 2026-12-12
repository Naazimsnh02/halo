"""How close is each eval sentence to its nearest training sentence, and does the gain depend on it?

    python competition/aac_abbrev/overlap_check.py --seeds 1 2 3 [--train-file train_v5.jsonl] [--results DIR ...]

Sentences are lower-cased with punctuation removed, then compared with every training sentence
by rapidfuzz's ratio, 100 for identical strings. The training sentences are the task rows of --train-file, or
without it data/train_targets.txt.gz, which also lists the sentences of earlier training files. With --results, the folders of
per-item files that eval.py --out wrote, it also prints top-5 by similarity band for each model.
Needs rapidfuzz and numpy.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from rapidfuzz import fuzz, process

from abbrev import SYSTEM, read_targets

HERE = Path(__file__).parent
BANDS = [(0, 80, "below 80"), (80, 90, "80 to 89"), (90, 100, "90 to 99"), (100, 101, "identical")]


def plain(sentence: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]", "", sentence.lower()).split())


def band(score: float) -> str:
    return next(name for low, high, name in BANDS if low <= score < high)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--results", nargs="*", default=[])
    ap.add_argument("--train-file", default="", help="a training file of build_sets.py train, under data/")
    a = ap.parse_args()
    if a.train_file:
        rows = (json.loads(x)["messages"] for x in (HERE / "data" / a.train_file).open(encoding="utf-8"))
        train = sorted({plain(m[-1]["content"]) for m in rows if m[0]["content"] == SYSTEM})
    else:
        train = sorted({plain(t) for t in read_targets()})
    print(f"{len(train)} training sentences")
    nearest: dict[str, float] = {}
    for set_name in ("soda", "taskmaster"):
        items = [json.loads(x) for s in a.seeds
                 for x in (HERE / "data" / f"eval_s{s}_{set_name}.jsonl").open(encoding="utf-8")]
        for i in range(0, len(items), 300):
            chunk = items[i:i + 300]
            scores = process.cdist([plain(x["target"]) for x in chunk], train, scorer=fuzz.ratio, workers=-1,
                                   score_cutoff=50, dtype=np.uint8).max(axis=1)
            nearest.update({x["id"]: float(s) for x, s in zip(chunk, scores)})
        counts = defaultdict(int)
        for x in items:
            counts[band(nearest[x["id"]])] += 1
        print(f"{set_name}: {len(items)} items; nearest training sentence: "
              + ", ".join(f"{name} {counts[name] / len(items):.1%}" for _, _, name in BANDS))
    hits: dict[tuple[str, str, str], list[bool]] = defaultdict(list)
    for folder in a.results:
        for path in sorted(Path(folder).glob("*_s*_*.jsonl")):
            model, _, set_name = path.stem.split("_", 2)
            for row in map(json.loads, path.open(encoding="utf-8")):
                if row["id"] in nearest:
                    hits[(set_name, model, band(nearest[row["id"]]))].append(row["top5"])
    for (set_name, model, name), v in sorted(hits.items()):
        print(f"{set_name:11} {model:6} nearest {name:9}  n={len(v):5}  top5 {sum(v) / len(v):.1%}")
    print("RESULT " + json.dumps({"seeds": a.seeds, "top5_by_band": {
        f"{s}|{m}|{b}": {"n": len(v), "top5": sum(v) / len(v)} for (s, m, b), v in sorted(hits.items())}}))


if __name__ == "__main__":
    main()
