"""Ask a model for one script per request through an OpenAI-compatible endpoint.

    python generate.py --tasks runs/pilot_tasks.jsonl --model zai-org/GLM-5.3:fireworks-ai --out runs/x.jsonl
    python generate.py ... --base-url http://host:8000/v1 --model Qwen/Qwen3-4B-Instruct-2507   # a vLLM server

The default endpoint is the HuggingFace Inference router, authenticated with HF_TOKEN or the cached login token.
Each output row holds id, model, raw reply, extracted code and token usage.
"""

import argparse
import concurrent.futures as cf
import json
import os
import pathlib
import re
import time

from openai import OpenAI

from tasks import SYSTEM_PROMPT

HF_ROUTER = "https://router.huggingface.co/v1"
FENCE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.S)


def extract_code(text: str) -> str:
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    blocks = FENCE.findall(text)
    if blocks:
        return max(blocks, key=len)
    return text.strip()


def hf_token() -> str:
    tok = os.environ.get("HF_TOKEN")
    if tok:
        return tok
    return pathlib.Path.home().joinpath(".cache", "huggingface", "token").read_text().strip()


def messages(task: dict) -> list[dict]:
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": task["prompt"]}]


def ask(client, model, task, max_tokens, temperature, extra):
    for attempt in range(5):
        try:
            r = client.chat.completions.create(model=model, messages=messages(task), max_tokens=max_tokens,
                                               temperature=temperature, extra_body=extra or None)
            text = r.choices[0].message.content or ""
            u = r.usage
            return {"id": task["id"], "model": model, "raw": text, "code": extract_code(text),
                    "finish": r.choices[0].finish_reason,
                    "usage": {"in": u.prompt_tokens, "out": u.completion_tokens} if u else None}
        except Exception as e:  # provider hiccups: retry with backoff, then record the failure
            err = f"{type(e).__name__}: {e}"
            time.sleep(2 ** attempt)
    return {"id": task["id"], "model": model, "raw": "", "code": "", "error": err[:500]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--base-url", default=HF_ROUTER)
    ap.add_argument("--api-key", default=None)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--extra", default="{}", help='JSON merged into the request body, e.g. {"reasoning_effort": "none"}')
    a = ap.parse_args()
    key = a.api_key or (hf_token() if a.base_url == HF_ROUTER else os.environ.get("VLLM_API_KEY", "EMPTY"))
    client = OpenAI(base_url=a.base_url, api_key=key, timeout=300)
    extra = json.loads(a.extra)
    tasks = [json.loads(line) for line in open(a.tasks, encoding="utf-8") if line.strip()]
    done = set()
    if os.path.exists(a.out):
        done = {json.loads(line)["id"] for line in open(a.out, encoding="utf-8") if '"error"' not in line}
    todo = [t for t in tasks if t["id"] not in done]
    with open(a.out, "a", encoding="utf-8") as fh, cf.ThreadPoolExecutor(a.workers) as ex:
        for row in ex.map(lambda t: ask(client, a.model, t, a.max_tokens, a.temperature, extra), todo):
            fh.write(json.dumps(row) + "\n")
            fh.flush()
    print(f"{a.model}: wrote {len(todo)} rows to {a.out}")


if __name__ == "__main__":
    main()
