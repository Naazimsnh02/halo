"""Turn verified generations into a chat SFT dataset: only scripts that ran and built the requested scene.

    python build_sft.py --tasks runs/data/train_para.jsonl --gen runs/data/train_gen.jsonl --out data/train.jsonl

Several generation files may be given; for each request the first passing script wins.
"""

import argparse
import json

from tasks import SYSTEM_PROMPT


def load(path):
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--gen", required=True, nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    tasks = {t["id"]: t for t in load(a.tasks)}
    chosen = {}
    for path in a.gen:
        base = path[: -len(".jsonl")]
        gen = {g["id"]: g for g in load(path)}
        for s in load(base + ".scored.jsonl"):
            if s["passed"] and s["id"] not in chosen:
                chosen[s["id"]] = gen[s["id"]]
    with open(a.out, "w", encoding="utf-8") as fh:
        for i, g in sorted(chosen.items()):
            t = tasks[i]
            fh.write(json.dumps({
                "id": i, "family": t["family"], "writer": g["model"], "paraphrased": t.get("paraphrased", False),
                "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                             {"role": "user", "content": t["prompt"]},
                             {"role": "assistant", "content": "```python\n" + g["code"].strip() + "\n```"}],
            }) + "\n")
    print(f"kept {len(chosen)}/{len(tasks)} requests")


if __name__ == "__main__":
    main()
