"""Check an adjudicated chunk: ids and order, value verifier on output and every accept, copied words, skips.

    python runs/fresh_gold/check_chunk.py runs/fresh_gold/chunks/chunk0.jsonl runs/fresh_gold/gold/chunk0.jsonl
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from score import _words  # noqa: E402
from verifier import verify  # noqa: E402

src = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
gold = [json.loads(l) for l in open(sys.argv[2], encoding="utf-8")]
problems = 0
if [r["id"] for r in src] != [g["id"] for g in gold]:
    print("ID MISMATCH: gold must have the same ids in the same order as the chunk"); problems += 1
by_id = {r["id"]: r for r in src}
for g in gold:
    r = by_id.get(g["id"])
    if r is None:
        continue
    if g.get("skip"):
        if not g.get("note"):
            print(f"{g['id']}: skip without a note"); problems += 1
        continue
    for k, text in [("output", g["output"]), *[(f"accept[{i}]", a) for i, a in enumerate(g.get("accept", []))]]:
        v = verify(r["input"], text)
        if not v.ok:
            print(f"{g['id']} {k}: verifier FAIL: {v.reason}"); problems += 1
    lost = [w for w in _words(r["input"]) if w not in _words(g["output"])]
    if lost:
        print(f"{g['id']} output: input words not in output (ok only if a figure rule consumes them): {lost}"); problems += 1
skips = sum(bool(g.get("skip")) for g in gold)
print(f"rows {len(gold)}  skips {skips}  flagged {problems}")
