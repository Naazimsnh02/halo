"""Split the fresh items with their DeepSeek drafts and machine flags into chunks for adjudication."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from score import _words  # noqa: E402
from verifier import verify  # noqa: E402

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
items = [json.loads(l) for l in open(ROOT / "data/fresh_candidates.jsonl", encoding="utf-8")]
drafts = {r["id"]: r["prediction"] for r in map(json.loads, open(HERE / "draft_deepseek_v4pro.jsonl", encoding="utf-8"))}
n_chunks = int(sys.argv[1]) if len(sys.argv) > 1 else 5
(HERE / "chunks").mkdir(exist_ok=True)
rows = []
for it in items:
    d = drafts.get(it["id"], "")
    v = verify(it["input"], d) if d else None
    changed = [w for w in _words(it["input"]) if w not in _words(d)] if d else []
    rows.append({"id": it["id"], "input": it["input"], "draft": d,
                 "verifier": "no draft" if v is None else ("pass" if v.ok else f"FAIL: {v.reason}"),
                 "words_changed": changed})
for k in range(n_chunks):
    part = rows[k::n_chunks]
    with open(HERE / "chunks" / f"chunk{k}.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in part)
    print(k, len(part), "verifier fails", sum(r["verifier"] != "pass" for r in part))
