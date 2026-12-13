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

v6 metrics (`score_row_v6`, `score_v6`, `report_v6`), beside the ones above and never changing them:
- values: the spoken values as a multiset equal an accepted reading's, with the v6 reader (half-hour times,
  hyphenated codes and number + particle forms are read; suffixes ignored).
- unconverted: the prediction keeps a digit or symbol that no accepted reading keeps.
- copy: every input word the reading keeps unchanged is also unchanged, and in order, in the prediction.
- value_correct: values and not unconverted.
"""

from __future__ import annotations

import difflib
import json
import re
import sys
from collections import defaultdict

from collections import Counter

from roundtrip import canonical, canonical_v6, figures, values

LEFTOVER = re.compile(r"[0-9₹$%]")
UNREAD = {"digit": re.compile(r"[0-9௦-௯]"), "currency": re.compile(r"[₹$€£¥]"), "percent": re.compile(r"%"),
          "sign": re.compile(r"[°±]")}
WORD = re.compile(r"[஀-௿A-Za-z]")
EDGE_PUNCT = " \t,.;:!?()[]{}\"'‘’“”"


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


def _readings(gold: dict) -> list[str]:
    return [gold["output"], *gold.get("accept", [])]


def values_match(gold: dict, pred: str) -> bool:
    return values(pred, gold["input"]) in [values(r, gold["input"]) for r in _readings(gold)]


def unconverted(gold: dict, pred: str) -> bool:
    """The prediction keeps a kind of digit or symbol that no accepted reading keeps."""
    refs = _readings(gold)
    return any(rx.search(pred) and not any(rx.search(r) for r in refs) for rx in UNREAD.values())


def _words(text: str) -> list[str]:
    """Whitespace tokens that hold a letter and no digit, edge punctuation removed."""
    out = []
    for tok in text.replace("\u200c", "").replace("\u200d", "").split():
        tok = tok.strip(EDGE_PUNCT)
        if tok and WORD.search(tok) and not UNREAD["digit"].search(tok) and not UNREAD["currency"].search(tok):
            out.append(tok)
    return out


def _kept_words(source: str, reading: str) -> list[str]:
    """The source words a reading keeps unchanged, in order (the words a figure's reading rewrites drop out)."""
    a, b = _words(source), _words(reading)
    blocks = difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()
    return [w for blk in blocks for w in a[blk.a:blk.a + blk.size]]


def _is_subsequence(needle: list[str], hay: list[str]) -> bool:
    it = iter(hay)
    return all(w in it for w in needle)


def copy_kept(gold: dict, pred: str) -> bool:
    """Every source word that some accepted reading keeps is kept, in order, by the prediction."""
    pred_words = _words(pred)
    return any(_is_subsequence(_kept_words(gold["input"], r), pred_words) for r in _readings(gold))


def match_v6(gold: dict, pred: str) -> bool:
    """`match` under the v6 canonical form (dative and unit spelling variants read as one)."""
    return canonical_v6(pred) in {canonical_v6(r) for r in _readings(gold)}


def score_row_v6(gold: dict, pred: str) -> dict[str, bool]:
    vals, left = values_match(gold, pred), unconverted(gold, pred)
    return {**score_row(gold, pred), "match_v6": match_v6(gold, pred), "values": vals, "unconverted": left, "copy": copy_kept(gold, pred),
            "value_correct": vals and not left}


def _aggregate(gold_rows: list[dict], preds: dict[str, str], row_fn, keys) -> dict[str, dict[str, float]]:
    sums: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for g in gold_rows:
        flags = row_fn(g, preds.get(g["id"], ""))
        for key in keys(g):
            sums[key]["n"] += 1
            for k, v in flags.items():
                sums[key][k] += v
    return {c: {"n": int(s["n"]), **{k: round(v / s["n"], 4) for k, v in s.items() if k != "n"}}
            for c, s in sums.items()}


def score_v6(gold_rows: list[dict], preds: dict[str, str]) -> dict[str, dict[str, float]]:
    """`score` with the v6 metrics added, overall and per class."""
    return _aggregate(gold_rows, preds, score_row_v6, lambda g: ("ALL", g["class"]))


def report_v6(gold_rows: list[dict], preds: dict[str, str]) -> dict[str, dict[str, float]]:
    """Old and v6 metrics for ALL, each `split:` and each `class:` (the keys of eval.report)."""
    def keys(g: dict):
        return ("ALL", f"split:{g.get('split', 'eval')}", f"class:{g['class']}")
    return _aggregate(gold_rows, preds, score_row_v6, keys)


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
