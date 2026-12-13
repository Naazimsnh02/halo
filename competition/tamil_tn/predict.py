"""Get predictions from any OpenAI-compatible chat endpoint (Nebius Token Factory, a vLLM server).

    python predict.py gate.jsonl preds.jsonl --model mistralai/Ministral-3-8B-Instruct-2512-BF16 \
        --base-url "$VLLM_SERVER_URL" [--api-key-env NEBIUS_API_KEY] [--workers 8]

Greedy decoding (temperature 0); rows already in preds.jsonl are skipped, so a rerun resumes.
"""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from style_guide import style_messages


def chat(base_url: str, api_key: str | None, model: str, messages: list[dict], max_tokens: int, timeout: int = 120) -> str:
    body = json.dumps({"model": model, "messages": messages, "temperature": 0, "max_tokens": max_tokens}).encode()
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    url = base_url.rstrip("/") + "/chat/completions"
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return (json.loads(resp.read())["choices"][0]["message"].get("content") or "").strip()
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 4 or (isinstance(e, urllib.error.HTTPError) and e.code in (400, 401, 403, 404)):
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("unreachable")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("gold")
    ap.add_argument("out")
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default=os.environ.get("VLLM_SERVER_URL", "http://localhost:8000/v1"))
    ap.add_argument("--api-key-env", default=None, help="name of the env var holding the key")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--timeout", type=int, default=120, help="seconds per request")
    ap.add_argument("--style", action="store_true", help="prompt with the house conventions and five examples")
    args = ap.parse_args()
    api_key = os.environ[args.api_key_env] if args.api_key_env else None

    done = set()
    if os.path.exists(args.out):
        done = {json.loads(line)["id"] for line in open(args.out, encoding="utf-8")}
    rows = [r for r in map(json.loads, open(args.gold, encoding="utf-8")) if r["id"] not in done]

    def run(row: dict) -> dict:
        if args.style:
            prompt = style_messages(row.get("input") or row["text"])
        else:
            prompt = [m for m in row["messages"] if m["role"] != "assistant"]
        start = time.time()
        prediction = chat(args.base_url, api_key, args.model, prompt, args.max_tokens, args.timeout)
        return {"id": row["id"], "prediction": prediction, "seconds": round(time.time() - start, 2)}

    with open(args.out, "a", encoding="utf-8") as f, ThreadPoolExecutor(args.workers) as pool:
        for i, res in enumerate(pool.map(run, rows), 1):
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
            f.flush()
            if i % 25 == 0:
                print(f"{i}/{len(rows)}", flush=True)


if __name__ == "__main__":
    main()
