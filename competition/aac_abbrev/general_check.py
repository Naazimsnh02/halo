"""A general-skills check: GSM8K word problems with the model's stock prompt and its reasoning on.

    python competition/aac_abbrev/general_check.py --model <served name> [--base-url $VLLM_SERVER_URL] [--n 200]

The adapter is trained to answer abbreviated typing at once. This checks that served under the stock harmony
template it still reasons as the base does. Scored by exact match of the final number.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor

GSM8K = "https://raw.githubusercontent.com/openai/grade-school-math/master/grade_school_math/data/test.jsonl"
ASK = "\n\nSolve it, then give the final number on the last line as: Answer: <number>"


def number(text: str) -> str | None:
    found = re.findall(r"-?\d[\d,]*\.?\d*", text.replace("$", ""))
    return found[-1].replace(",", "").rstrip(".") if found else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default=os.environ.get("VLLM_SERVER_URL", "http://localhost:8000/v1"))
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--max-tokens", type=int, default=2048)
    a = ap.parse_args()
    with urllib.request.urlopen(GSM8K, timeout=60) as r:  # noqa: S310 - fixed https address
        rows = [json.loads(x) for x in r.read().decode().splitlines()][: a.n]

    def ask(row: dict) -> tuple[bool, int]:
        body = {"model": a.model, "temperature": 0, "max_tokens": a.max_tokens,
                "messages": [{"role": "user", "content": row["question"] + ASK}]}
        req = urllib.request.Request(a.base_url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=900) as r:  # noqa: S310 - the caller's own server
            out = json.load(r)
        text = out["choices"][0]["message"].get("content") or ""
        gold = row["answer"].split("####")[-1].strip().replace(",", "")
        got = number(text.split("Answer:")[-1]) if "Answer:" in text else number(text)
        return got is not None and float(got) == float(gold), out["usage"]["completion_tokens"]

    with ThreadPoolExecutor(32) as ex:
        res = list(ex.map(ask, rows))
    acc, tok = sum(r[0] for r in res) / len(res), sum(r[1] for r in res) / len(res)
    print(f"model: {a.model}  GSM8K {acc:.1%} on {len(res)} problems, {tok:.0f} output tokens each")
    print("RESULT " + json.dumps({"model": a.model, "gsm8k": acc, "n": len(res), "completion_tokens": tok}))


if __name__ == "__main__":
    main()
