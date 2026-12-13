"""Greedy batch predictions inside the Halo image (transformers + peft, one GPU), for GSM8K and pseudo-labelling.

    python competition/tamil_tn/hf_predict.py --gold data/gsm8k_200.jsonl --out /root/out/gsm8k.jsonl \
        [--adapter <repo id or path>] --max-tokens 1024

Rows carry `messages` (the assistant turn, if any, is dropped) or a plain `input`, which gets the training system
prompt; --split keeps only rows whose `split` field matches. Writes {id, prediction} lines.
"""

from __future__ import annotations

import argparse
import json
import time

import torch
from transformers import AutoModelForImageTextToText, AutoTokenizer

from generator import INSTRUCTION

MODEL = "mistralai/Ministral-3-8B-Instruct-2512-BF16"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--adapter", default="")
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--split", default="")
    args = ap.parse_args()

    rows = [json.loads(line) for line in open(args.gold, encoding="utf-8")]
    rows = [r for r in rows if not args.split or r.get("split") == args.split]
    for r in rows:
        if "messages" not in r:
            r["messages"] = [{"role": "system", "content": INSTRUCTION}, {"role": "user", "content": r["input"]}]
    tokenizer = AutoTokenizer.from_pretrained(args.model, padding_side="left")
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForImageTextToText.from_pretrained(args.model, dtype=torch.bfloat16, device_map="cuda")
    if args.adapter:
        from peft import PeftModel  # noqa: PLC0415  (only needed with an adapter)
        model = PeftModel.from_pretrained(model, args.adapter).merge_and_unload()
    model.eval()

    prompts = [tokenizer.apply_chat_template([m for m in r["messages"] if m["role"] != "assistant"],
                                             add_generation_prompt=True, tokenize=False) for r in rows]
    order = sorted(range(len(rows)), key=lambda i: len(prompts[i]))
    preds: dict[int, str] = {}
    t0 = time.time()
    for start in range(0, len(order), args.batch_size):
        idx = order[start:start + args.batch_size]
        enc = tokenizer([prompts[i] for i in idx], return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        with torch.no_grad():
            out = model.generate(**enc, do_sample=False, max_new_tokens=args.max_tokens, pad_token_id=tokenizer.pad_token_id)
        for i, seq in zip(idx, out[:, enc["input_ids"].shape[1]:]):
            preds[i] = tokenizer.decode(seq, skip_special_tokens=True).strip()
        print(f"{min(start + args.batch_size, len(order))}/{len(order)}", flush=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for i, r in enumerate(rows):
            f.write(json.dumps({"id": r["id"], "prediction": preds[i]}, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} predictions to {args.out} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
