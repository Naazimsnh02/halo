"""Build the replay rows: the base model's own reasoned answers to general prompts.

    python competition/aac_abbrev/make_replay.py prompts                       # data/replay_prompts.jsonl
    python competition/aac_abbrev/make_replay.py answers --model base --out /ckpt/replay/replay.jsonl

Training only on abbreviated typing made the adapter answer every prompt at once, with no reasoning. Mixing in
rows where the untuned model reasons as usual keeps that behaviour. The prompts are first user turns of UltraChat
(HuggingFaceH4/ultrachat_200k, MIT) and GSM8K train questions (openai/grade-school-math, MIT). No gold answer is
used: every reply and its reasoning come from the served base model, openai/gpt-oss-20b.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
PROMPTS = HERE / "data" / "replay_prompts.jsonl"
GSM8K_TRAIN = "https://raw.githubusercontent.com/openai/grade-school-math/master/grade_school_math/data/train.jsonl"


def prompts(n_chat: int, n_math: int, seed: int) -> None:
    import pyarrow.parquet as pq  # noqa: PLC0415 - only this step needs it
    from huggingface_hub import hf_hub_download  # noqa: PLC0415

    rng = random.Random(seed)
    path = hf_hub_download("HuggingFaceH4/ultrachat_200k", "data/train_sft-00000-of-00003-a3ecf92756993583.parquet",
                           repo_type="dataset")
    chat = [m[0]["content"].strip() for m in pq.read_table(path, columns=["messages"]).column(0).to_pylist()]
    chat = [c for c in chat if 20 <= len(c) <= 400]
    with urllib.request.urlopen(GSM8K_TRAIN, timeout=60) as r:  # noqa: S310 - fixed https address
        math = [json.loads(x)["question"] for x in r.read().decode().splitlines()]
    rows = [{"source": "ultrachat", "prompt": p} for p in rng.sample(chat, n_chat)]
    rows += [{"source": "gsm8k-train", "prompt": p} for p in rng.sample(math, n_math)]
    rng.shuffle(rows)
    for i, row in enumerate(rows):
        row["effort"] = "low" if i % 2 else "medium"
    with PROMPTS.open("w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)
    print(f"{PROMPTS.name}: {len(rows)} prompts")


def answers(model: str, base_url: str, out: str, max_tokens: int) -> None:
    rows = [json.loads(x) for x in PROMPTS.open(encoding="utf-8")]

    def ask(row: dict) -> dict | None:
        body = {"model": model, "temperature": 0.7, "seed": 42, "max_tokens": max_tokens,
                "messages": [{"role": "user", "content": row["prompt"]}],
                "chat_template_kwargs": {"reasoning_effort": row["effort"]}}
        req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=900) as r:  # noqa: S310 - the caller's own server
                choice = json.load(r)["choices"][0]
        except OSError:
            return None
        msg = choice["message"]
        content = (msg.get("content") or "").strip()
        thinking = (msg.get("reasoning") or msg.get("reasoning_content") or "").strip()
        thinking = thinking.removeprefix("analysis")  # the channel name the parser leaves in front
        if "assistantfinal" in thinking + content or "<|" in content:
            return None  # channel markers leaked into the text
        if choice["finish_reason"] != "stop" or not content:
            return None  # cut off by the token limit, or no final answer
        return {"messages": [{"role": "user", "content": row["prompt"]},
                             {"role": "assistant", "content": content, "thinking": thinking}],
                "effort": row["effort"], "source": row["source"]}

    with ThreadPoolExecutor(64) as ex:
        done = [r for r in ex.map(ask, rows) if r]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r) + "\n" for r in done)
    with_thinking = sum(bool(r["messages"][1]["thinking"]) for r in done)
    print(f"{out}: kept {len(done)} of {len(rows)} rows, {with_thinking} with reasoning")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["prompts", "answers"])
    ap.add_argument("--n-chat", type=int, default=5000)
    ap.add_argument("--n-math", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--model", default="base")
    ap.add_argument("--base-url", default=os.environ.get("VLLM_SERVER_URL", "http://localhost:8000/v1"))
    ap.add_argument("--out", default=str(HERE / "data" / "replay.jsonl"))
    ap.add_argument("--max-tokens", type=int, default=700)
    a = ap.parse_args()
    if a.what == "prompts":
        prompts(a.n_chat, a.n_math, a.seed)
    else:
        answers(a.model, a.base_url, a.out, a.max_tokens)
