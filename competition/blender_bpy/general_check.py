"""General-ability check (GSM8K test, 200 questions) and self-replay data (base answers to general prompts).

    python general_check.py prompts                        # data/gsm8k_200.jsonl and data/replay_prompts.jsonl
    modal run modal_vllm.py --tasks data/gsm8k_200.jsonl --model Qwen/Qwen3-4B-Instruct-2507 --out runs/gsm_base.jsonl
    python general_check.py score data/gsm8k_200.jsonl runs/gsm_base.jsonl
    python general_check.py replay data/replay_prompts.jsonl runs/replay_base.jsonl data/replay.jsonl

Rows with "messages" go to the model without the Blender system prompt. Replay prompts come from UltraChat
(train_sft) and the GSM8K train split; the check uses the GSM8K test split.
"""

import json
import random
import re
import sys

from datasets import load_dataset

PROMPT = "Solve the problem. End your answer with a line of the form 'Answer: <number>'."
N_CHAT, N_MATH, N_CHECK = 1200, 300, 200


def last_number(text: str):
    m = re.findall(r"Answer:\s*\$?(-?[\d,]*\.?\d+)", text or "") or re.findall(r"-?[\d,]*\.?\d+", text or "")
    return float(m[-1].replace(",", "")) if m else None


def prompts() -> None:
    test = load_dataset("openai/gsm8k", "main", split="test").shuffle(seed=0).select(range(N_CHECK))
    with open("data/gsm8k_200.jsonl", "w", encoding="utf-8") as f:
        for i, r in enumerate(test):
            f.write(json.dumps({"id": f"gsm-{i:03d}", "answer": float(r["answer"].split("####")[-1].replace(",", "")),
                                "messages": [{"role": "user", "content": f"{PROMPT}\n\n{r['question']}"}]}) + "\n")
    rng = random.Random(0)
    chat = load_dataset("HuggingFaceH4/ultrachat_200k", split="train_sft").shuffle(seed=0).select(range(5000))
    users = [r["messages"][0]["content"] for r in chat if 20 <= len(r["messages"][0]["content"]) <= 1500][:N_CHAT]
    math = load_dataset("openai/gsm8k", "main", split="train").shuffle(seed=0).select(range(N_MATH))
    questions = [f"{PROMPT}\n\n{r['question']}" if rng.random() < 0.5 else r["question"] for r in math]
    with open("data/replay_prompts.jsonl", "w", encoding="utf-8") as f:
        for i, text in enumerate(users + questions):
            f.write(json.dumps({"id": f"replay-{i:04d}", "messages": [{"role": "user", "content": text}]},
                               ensure_ascii=False) + "\n")


def score(gold_path: str, pred_path: str) -> None:
    gold = {r["id"]: r["answer"] for r in map(json.loads, open(gold_path, encoding="utf-8"))}
    preds = {r["id"]: r["raw"] for r in map(json.loads, open(pred_path, encoding="utf-8"))}
    ok = sum(1 for i, a in gold.items() if (p := last_number(preds.get(i))) is not None and abs(p - a) < 1e-6)
    print(f"{pred_path}: GSM8K {ok}/{len(gold)} = {ok / len(gold):.1%}")


def replay(prompts_path: str, preds_path: str, out: str) -> None:
    preds = {r["id"]: r for r in map(json.loads, open(preds_path, encoding="utf-8"))}
    kept = 0
    with open(out, "w", encoding="utf-8") as f:
        for r in map(json.loads, open(prompts_path, encoding="utf-8")):
            p = preds.get(r["id"])
            if not p or p.get("finish") != "stop" or not p["raw"].strip():
                continue
            f.write(json.dumps({"messages": [*r["messages"], {"role": "assistant", "content": p["raw"]}]},
                               ensure_ascii=False) + "\n")
            kept += 1
    print(f"kept {kept} replay rows in {out}")


if __name__ == "__main__":
    {"prompts": prompts, "score": score, "replay": replay}[sys.argv[1]](*sys.argv[2:])
