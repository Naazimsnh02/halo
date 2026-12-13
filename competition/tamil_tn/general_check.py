"""General-capability self-check: 200 GSM8K test problems, base model against the tuned adapter.

    python general_check.py build data/gsm8k_200.jsonl            # or: build data/gsm8k_full.jsonl 1319
    modal run modal_predict.py --gold data/gsm8k_200.jsonl --out runs/gsm8k_base.jsonl --max-tokens 1024
    python general_check.py score data/gsm8k_200.jsonl runs/gsm8k_base.jsonl
"""

from __future__ import annotations

import json
import re
import sys

PROMPT = "Solve the problem. Think step by step, then give the final answer as a number on the last line, after '####'."


def build(out: str, n: str = "200") -> None:
    from datasets import load_dataset  # noqa: PLC0415  (only needed to build the file once)

    ds = load_dataset("openai/gsm8k", "main", split="test").shuffle(seed=0)
    ds = ds.select(range(min(int(n), len(ds))))
    with open(out, "w", encoding="utf-8") as f:
        for i, r in enumerate(ds):
            answer = r["answer"].split("####")[-1].strip().replace(",", "")
            f.write(json.dumps({"id": f"gsm-{i:03d}", "answer": answer,
                                "messages": [{"role": "user", "content": f"{PROMPT}\n\n{r['question']}"}]}) + "\n")


def final_number(text: str) -> str | None:
    tail = text.split("####")[-1] if "####" in text else text
    nums = re.findall(r"-?\d[\d,]*(?:\.\d+)?", tail)
    return nums[-1].replace(",", "").rstrip(".") if nums else None


def score(gold_path: str, preds_path: str) -> None:
    gold = {r["id"]: r["answer"] for r in map(json.loads, open(gold_path, encoding="utf-8"))}
    preds = {r["id"]: r["prediction"] for r in map(json.loads, open(preds_path, encoding="utf-8"))}
    correct = sum(final_number(preds.get(i, "")) in (a, a + ".0") for i, a in gold.items())
    print(f"{preds_path}: {correct}/{len(gold)} = {correct / len(gold):.1%}")


if __name__ == "__main__":
    {"build": build, "score": score}[sys.argv[1]](*sys.argv[2:])
