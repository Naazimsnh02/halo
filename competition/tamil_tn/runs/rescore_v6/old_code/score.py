"""Score predictions against generator gold.

    python score.py gold.jsonl preds.jsonl

preds.jsonl rows: {"id": ..., "prediction": ...}. Metrics, overall and per class:
- match (house style): canonical equality with the gold or one of the row's `accept` readings (number
  spellings normalized, every other word exact).
- faithful (convention-free): the spoken figures, read back as an unordered multiset (adjacent spans merged,
  case suffixes kept, ordinal ஆம் ignored), equal the gold's or an accepted reading's. A reordered date or
  another number spelling still counts; a wrong figure or a lost case suffix does not.
- strict: whitespace-normalized string equality with the gold.
- digits_left: the prediction still holds a digit, ₹, $ or %.
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict

from collections import Counter

from roundtrip import canonical, figures

LEFTOVER = re.compile(r"[0-9₹$%]")


def _squash(text: str) -> str:
    return " ".join(text.split())


def score_row(gold: dict, pred: str) -> dict[str, bool]:
    out = gold["output"]
    readings = {canonical(r) for r in [out, *gold.get("accept", [])]}
    pred_canon = canonical(pred)
    return {
        "match": pred_canon in readings,
        "strict": _squash(pred) == _squash(out),
        "faithful": Counter(figures(pred)) in [Counter(figures(r)) for r in [out, *gold.get("accept", [])]],
        "digits_left": bool(LEFTOVER.search(pred)),
    }


def score(gold_rows: list[dict], preds: dict[str, str]) -> dict[str, dict[str, float]]:
    sums: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for g in gold_rows:
        flags = score_row(g, preds.get(g["id"], ""))
        for key in ("ALL", g["class"]):
            sums[key]["n"] += 1
            for k, v in flags.items():
                sums[key][k] += v
    return {c: {"n": int(s["n"]), **{k: round(v / s["n"], 4) for k, v in s.items() if k != "n"}}
            for c, s in sums.items()}


def main() -> None:
    gold = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
    preds = {}
    for line in open(sys.argv[2], encoding="utf-8"):
        row = json.loads(line)
        preds[row["id"]] = row["prediction"]
    report = score(gold, preds)
    sys.stdout.buffer.write((json.dumps(report, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
