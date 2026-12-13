"""Reword generated requests the way different Blender users would write them, keeping every number and name.

    python paraphrase.py --tasks runs/train_tasks.jsonl --out runs/train_para.jsonl

A rewrite is kept only if it holds exactly the same multiset of numbers and the same quoted names as the original,
so the request's checks still describe it. Rows whose rewrite fails twice keep their original wording and are
marked "paraphrased": false.
"""

import argparse
import collections
import concurrent.futures as cf
import json
import random
import re
import time

from openai import OpenAI

from generate import HF_ROUTER, hf_token

NUM = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?")
NAME = re.compile(r"'([^']+)'")

STYLES = [
    "a short, casual chat message from a hobbyist",
    "a game developer describing a blockout for a level",
    "a numbered list of steps",
    "a product designer setting up a render, in plain business English",
    "a student who is new to Blender and explains what they want politely",
    "a terse technical artist who writes compact notes",
    "a request that starts with the goal and then lists the exact measurements",
    "an architect describing a quick massing model",
]

INSTRUCTIONS = (
    "Rewrite the Blender request below as {style}. Keep the meaning exactly. Rules:\n"
    "- Every number must appear exactly as written, digit for digit (do not convert units, round, spell out "
    "numbers or add new numbers; write lists of steps with bullets or words, not numerals).\n"
    "- Every name in single quotes must stay in single quotes, spelled exactly the same.\n"
    "- Keep every requirement; add none.\n"
    "Reply with the rewritten request only.\n\nRequest:\n{prompt}"
)


def signature(text: str):
    return collections.Counter(float(x) for x in NUM.findall(text)), set(NAME.findall(text))


def rewrite(client, model, row, extra):
    r = random.Random(row["id"])
    want = signature(row["prompt"])
    for attempt in range(2):
        style = r.choice(STYLES)
        try:
            resp = client.chat.completions.create(
                model=model, max_tokens=1500, temperature=0.9, extra_body=extra or None,
                messages=[{"role": "user", "content": INSTRUCTIONS.format(style=style, prompt=row["prompt"])}])
            text = re.sub(r"<think>.*?</think>", "", resp.choices[0].message.content or "", flags=re.S).strip()
        except Exception:
            time.sleep(2 ** attempt)
            continue
        if text and signature(text) == want:
            return {**row, "original_prompt": row["prompt"], "prompt": text, "style": style, "paraphrased": True}
    return {**row, "original_prompt": row["prompt"], "paraphrased": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="Qwen/Qwen4-35B-A3B:deepinfra")
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--extra", default="{}")
    a = ap.parse_args()
    client = OpenAI(base_url=HF_ROUTER, api_key=hf_token(), timeout=300)
    rows = [json.loads(line) for line in open(a.tasks, encoding="utf-8") if line.strip()]
    extra = json.loads(a.extra)
    ok = 0
    with open(a.out, "w", encoding="utf-8") as fh, cf.ThreadPoolExecutor(a.workers) as ex:
        for row in ex.map(lambda t: rewrite(client, a.model, t, extra), rows):
            ok += row["paraphrased"]
            fh.write(json.dumps(row) + "\n")
    print(f"paraphrased {ok}/{len(rows)}")


if __name__ == "__main__":
    main()
