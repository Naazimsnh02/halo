"""Score a model on Tamil text normalization inside the Halo image (transformers + peft, greedy, one GPU).

    python competition/tamil_tn/eval_hf.py --seed 1 [--adapter naazimsnh02/ministral3-8b-tamil-tn-lora]

Each seed draws 1,400 fresh synthetic items from the eval-only templates (build_sets.py --eval-seed); the six
real-text sets are fixed: wild, wildtest, wild3, wild4 (Tamil Wikipedia) and fresh_dev, fresh_test (Sangraha and
newer Wikipedia, adjudicated gold; fresh_test is the frozen test). Prints match and faithful per split with the v6
metrics (match_v6, values, copy, unconverted; score.py) and writes predictions and scores under --out.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

import torch
from transformers import AutoModelForImageTextToText, AutoTokenizer

from eval import report
from score import report_v6

HERE = pathlib.Path(__file__).parent
MODEL = "mistralai/Ministral-3-8B-Instruct-2512-BF16"
REAL_TEXT = ("wild", "wildtest", "wild3", "wild4", "fresh_dev", "fresh_test")


def build_items(seed: int, out: pathlib.Path) -> list[dict]:
    synthetic = out / f"eval_seed{seed}.jsonl"
    subprocess.run([sys.executable, "build_sets.py", "--eval-only", "--eval-seed", str(1000 + seed),
                    "--eval-out", str(synthetic)], cwd=HERE, check=True, stdout=subprocess.DEVNULL)
    rows = [json.loads(line) for line in open(synthetic, encoding="utf-8")]
    for name in REAL_TEXT:
        rows += [{**json.loads(line), "split": f"real:{name}"} for line in open(HERE / "data" / f"{name}.jsonl", encoding="utf-8")]
    return rows


def generate(model, tokenizer, rows: list[dict], batch_size: int) -> dict[str, str]:
    prompts = [tokenizer.apply_chat_template([m for m in r["messages"] if m["role"] != "assistant"],
                                             add_generation_prompt=True, tokenize=False) for r in rows]
    order = sorted(range(len(rows)), key=lambda i: len(prompts[i]))  # similar lengths share a batch
    preds: dict[str, str] = {}
    for start in range(0, len(order), batch_size):
        idx = order[start:start + batch_size]
        enc = tokenizer([prompts[i] for i in idx], return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        longest = enc["attention_mask"].sum(1).max().item()
        with torch.no_grad():
            out = model.generate(**enc, do_sample=False, max_new_tokens=min(1024, 3 * longest),
                                 pad_token_id=tokenizer.pad_token_id)
        for i, seq in zip(idx, out[:, enc["input_ids"].shape[1]:]):
            preds[rows[i]["id"]] = tokenizer.decode(seq, skip_special_tokens=True).strip()
        print(f"{min(start + batch_size, len(order))}/{len(order)}", flush=True)
    return preds


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--adapter", default="", help="a LoRA adapter: Hub repo id or local path")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--out", default="/tmp/tamil_tn_eval")
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(args.seed)

    rows = build_items(args.seed, out)
    tokenizer = AutoTokenizer.from_pretrained(args.model, padding_side="left")
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForImageTextToText.from_pretrained(args.model, dtype=torch.bfloat16, device_map="cuda")
    if args.adapter:
        from peft import PeftModel  # noqa: PLC0415  (only needed with an adapter)
        model = PeftModel.from_pretrained(model, args.adapter).merge_and_unload()
    model.eval()

    t0 = time.time()
    preds = generate(model, tokenizer, rows, args.batch_size)
    tag = f"{'adapter' if args.adapter else 'base'}_seed{args.seed}"
    with open(out / f"preds_{tag}.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"id": r["id"], "split": r["split"], "prediction": preds[r["id"]]}, ensure_ascii=False) + "\n")
    result = report(rows, preds)
    synthetic = [r for r in rows if not r["split"].startswith("real:")]
    result["synthetic"] = report(synthetic, preds)["ALL"]
    result["v6"] = report_v6(rows, preds) | {"synthetic": report_v6(synthetic, preds)["ALL"]}
    (out / f"scores_{tag}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"model {args.model} adapter {args.adapter or '-'} seed {args.seed}, {len(rows)} items, {time.time() - t0:.0f} s")
    for key in ["ALL", "synthetic", *[k for k in result if k.startswith("split:")]]:
        s, v = result[key], result["v6"][key]
        print(f"{key:22} n={s['n']:5}  match {s['match']:6.1%}  faithful {s['faithful']:6.1%}  digits left {s['digits_left']:5.1%}"
              f"  match_v6 {v['match_v6']:6.1%}  values {v['values']:6.1%}  copy {v['copy']:6.1%}  unconverted {v['unconverted']:5.1%}")


if __name__ == "__main__":
    main()
