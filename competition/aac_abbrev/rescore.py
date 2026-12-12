"""Rescore saved per-item results with a looser measure next to exact match. No model is called.

    python competition/aac_abbrev/rescore.py DIR [DIR ...]      # folders that eval.py --out wrote

Exact match rejects a shown sentence that differs from the intended one by one small word. For the five
sentences shown in the first round this prints, per model and set:

    exact   the intended sentence is among them (eval.py's top-5)
    close   one of them is at least 90 similar to the intended sentence by rapidfuzz's ratio, apostrophes removed

Needs rapidfuzz.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from rapidfuzz import fuzz

def main() -> None:
    hits: dict[tuple[str, str], list[tuple[bool, bool]]] = defaultdict(list)
    for folder in sys.argv[1:]:
        for path in sorted(Path(folder).glob("*_s*_*.jsonl")):
            model, _, set_name = path.stem.split("_", 2)
            for row in map(json.loads, path.open(encoding="utf-8")):
                target, shown = row["target"], row["rounds"][0]["shown"]
                hits[(model, set_name)].append((
                    target in shown,
                    any(fuzz.ratio(re.sub(r"'", "", s), re.sub(r"'", "", target)) >= 90 for s in shown)))
    result = {}
    for (model, set_name), v in sorted(hits.items()):
        rates = [sum(x[i] for x in v) / len(v) for i in range(2)]
        result[f"{model}|{set_name}"] = {"n": len(v), "exact": rates[0], "close": rates[1]}
        print(f"{model:6} {set_name:11} n={len(v):5}  exact {rates[0]:.1%}  close {rates[1]:.1%}")
    print("RESULT " + json.dumps({"top5": result}))


if __name__ == "__main__":
    main()
