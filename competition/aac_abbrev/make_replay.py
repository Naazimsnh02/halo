"""Build the replay rows: the base model's own reasoned answers to general prompts.

    python competition/aac_abbrev/make_replay.py prompts                       # data/replay_prompts.jsonl
    python competition/aac_abbrev/make_replay.py answers --model base --out /ckpt/replay/replay.jsonl
    python competition/aac_abbrev/make_replay.py tool-prompts                  # data/replay_tool_prompts.jsonl
    python competition/aac_abbrev/make_replay.py answers --prompts data/replay_tool_prompts.jsonl \
        --out /ckpt/replay/replay_tools.jsonl                                  # needs a server with a tool parser

Training only on abbreviated typing made the adapter answer every prompt at once, with no reasoning. Mixing in
rows where the untuned model reasons as usual keeps that behaviour. The prompts are first user turns of UltraChat
(HuggingFaceH4/ultrachat_200k, MIT) and GSM8K train questions (openai/grade-school-math, MIT). No gold answer is
used: every reply and its reasoning come from the served base model, openai/gpt-oss-20b.

The tool prompts declare tools (tool_catalogue.py): requests that need one of them, and UltraChat prompts that
need none. A reply that calls a tool is kept as the call the base made, so the adapter keeps calling tools.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tool_catalogue import declared, requests

HERE = Path(__file__).parent
PROMPTS = HERE / "data" / "replay_prompts.jsonl"
TOOL_PROMPTS = HERE / "data" / "replay_tool_prompts.jsonl"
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


def tool_prompts(seed: int, per_template: int, n_plain: int) -> None:
    rng = random.Random(seed)
    plain = [json.loads(x) for x in PROMPTS.open(encoding="utf-8")]
    plain = rng.sample([r for r in plain if r["source"] == "ultrachat"], n_plain)
    rows = requests(seed, per_template)
    rows += [{"source": "ultrachat-with-tools", "prompt": r["prompt"], "tools": t, "expects": None}
             for r, t in zip(plain, declared(seed, n_plain))]
    rng.shuffle(rows)
    for i, row in enumerate(rows):
        row["effort"] = "low" if i % 2 else "medium"
    with TOOL_PROMPTS.open("w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)
    print(f"{TOOL_PROMPTS.name}: {len(rows)} prompts")


def answers(model: str, base_url: str, out: str, max_tokens: int, prompts_path: Path) -> None:
    rows = [json.loads(x) for x in prompts_path.open(encoding="utf-8")]

    def ask(row: dict) -> dict | None:
        body = {"model": model, "temperature": 0.7, "seed": 42, "max_tokens": max_tokens,
                "messages": [{"role": "user", "content": row["prompt"]}],
                "chat_template_kwargs": {"reasoning_effort": row["effort"]},
                **({"tools": row["tools"]} if row.get("tools") else {})}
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
        # the parser leaves the channel name in front, and the next turn's role behind a calling turn
        thinking = thinking.removeprefix("analysis").removesuffix("assistant").strip()
        if "assistantfinal" in thinking + content or "<|" in content:
            return None  # channel markers leaked into the text
        calls = msg.get("tool_calls") or []
        if calls:  # the harmony template renders a calling turn's content as its reasoning
            if len(calls) != 1 or calls[0]["function"]["name"] not in {t["function"]["name"] for t in row["tools"]}:
                return None
            call = {"type": "function", "function": {"name": calls[0]["function"]["name"],
                                                      "arguments": calls[0]["function"]["arguments"]}}
            return {"messages": [{"role": "user", "content": row["prompt"]},
                                 {"role": "assistant", "content": thinking, "tool_calls": [call]}],
                    "tools": row["tools"], "effort": row["effort"], "source": row["source"]}
        if choice["finish_reason"] != "stop" or not content:
            return None  # cut off by the token limit, or no final answer
        return {**({"tools": row["tools"]} if row.get("tools") else {}), "messages": [{"role": "user", "content": row["prompt"]},
                             {"role": "assistant", "content": content, "thinking": thinking}],
                "effort": row["effort"], "source": row["source"]}

    with ThreadPoolExecutor(64) as ex:
        done = [r for r in ex.map(ask, rows) if r]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r) + "\n" for r in done)
    calling = sum("tool_calls" in r["messages"][1] for r in done)
    print(f"{out}: kept {len(done)} of {len(rows)} rows, {calling} that call a tool")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["prompts", "tool-prompts", "answers"])
    ap.add_argument("--prompts", default=str(PROMPTS), help="the prompt file `answers` reads")
    ap.add_argument("--per-template", type=int, default=22, help="requests per tool template")
    ap.add_argument("--n-plain", type=int, default=350, help="UltraChat prompts declared beside tools")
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
    elif a.what == "tool-prompts":
        tool_prompts(a.seed, a.per_template, a.n_plain)
    else:
        answers(a.model, a.base_url, a.out, a.max_tokens, Path(a.prompts))
