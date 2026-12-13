"""Self-replay data: general prompts answered by the base model itself, mixed into training to keep its behaviour.

    python self_replay.py prompts data/replay_prompts.jsonl
    modal run modal_predict.py --gold data/replay_prompts.jsonl --out runs/replay_base.jsonl --max-tokens 3500
    python self_replay.py merge data/replay_prompts.jsonl runs/replay_base.jsonl data/replay.jsonl

Prompts: first user turns from HuggingFaceH4/ultrachat_200k (train_sft) and questions from the GSM8K train split
(the GSM8K self-check uses the test split). Answers that look cut off at the token limit are dropped.
"""

from __future__ import annotations

import json
import random
import sys

from datasets import load_dataset

from general_check import PROMPT

N_CHAT, N_MATH = 1600, 400


def prompts(out: str) -> None:
    rng = random.Random(0)
    chat = load_dataset("HuggingFaceH4/ultrachat_200k", split="train_sft").shuffle(seed=0).select(range(6000))
    users = [r["messages"][0]["content"] for r in chat if 20 <= len(r["messages"][0]["content"]) <= 1500][:N_CHAT]
    math = load_dataset("openai/gsm8k", "main", split="train").shuffle(seed=0).select(range(N_MATH))
    questions = [f"{PROMPT}\n\n{r['question']}" if rng.random() < 0.5 else r["question"] for r in math]
    with open(out, "w", encoding="utf-8") as f:
        for i, text in enumerate(users + questions):
            f.write(json.dumps({"id": f"replay-{i:04d}", "messages": [{"role": "user", "content": text}]},
                               ensure_ascii=False) + "\n")


def merge(prompts_path: str, preds_path: str, out: str) -> None:
    preds = {r["id"]: r["prediction"] for r in map(json.loads, open(preds_path, encoding="utf-8"))}
    kept = 0
    with open(out, "w", encoding="utf-8") as f:
        for r in map(json.loads, open(prompts_path, encoding="utf-8")):
            answer = preds.get(r["id"], "")
            if not answer or len(answer) > 11000:  # empty, or likely cut off at the 3,500-token limit
                continue
            f.write(json.dumps({"messages": [*r["messages"], {"role": "assistant", "content": answer}]},
                               ensure_ascii=False) + "\n")
            kept += 1
    print(f"kept {kept} replay rows in {out}")


if __name__ == "__main__":
    {"prompts": prompts, "merge": merge}[sys.argv[1]](*sys.argv[2:])
