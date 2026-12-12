"""A general-skills check with the model's stock prompt and its reasoning on: maths, knowledge, format, tools.

    python competition/aac_abbrev/general_check.py --model <served name> [--base-url $VLLM_SERVER_URL]

The adapter is trained to answer abbreviated typing at once. This checks that under the stock harmony template
it still behaves as the base does on other work. Every suite is scored by a rule, with no judge model:

    gsm8k      200 GSM8K test problems, the final number
    knowledge  200 MMLU test questions from four offsets of the `all` config, the letter
    format     100 instructions with a checkable form (word count, upper case, JSON keys, list length)
    tools      60 requests that need one of two declared tools, the tool's name and its key argument

The tools suite needs a server started with a tool parser (run_eval.py's flags plus
`--enable-auto-tool-choice --tool-parser-plugin /opt/gpt_oss_text_tool_parser.py --tool-call-parser gpt_oss_text`).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

GSM8K = "https://raw.githubusercontent.com/openai/grade-school-math/master/grade_school_math/data/test.jsonl"
MMLU = "https://datasets-server.huggingface.co/rows?dataset=cais/mmlu&config=all&split=test&offset={}&length=50"
TOPICS = ["volcanoes", "bicycles", "honey bees", "the Moon", "coffee", "glaciers", "chess", "bridges", "rice",
          "lighthouses", "owls", "the printing press", "salt", "tides", "violins", "deserts", "trains", "coral reefs",
          "paper", "thunderstorms", "olive trees", "compasses", "wool", "rivers", "telescopes"]
CITIES = ["Lagos", "Osaka", "Lima", "Nairobi", "Oslo", "Chennai", "Toronto", "Cairo", "Hanoi", "Madrid", "Quito",
          "Perth", "Warsaw", "Dhaka", "Seoul", "Accra", "Lyon", "Denver", "Tbilisi", "Jakarta", "Riga", "Muscat",
          "Bogota", "Zagreb", "Kyoto", "Havana", "Tunis", "Porto", "Almaty", "Dakar"]
PAIRS = [("USD", "EUR"), ("INR", "JPY"), ("GBP", "CAD"), ("AUD", "CHF"), ("BRL", "MXN"), ("SEK", "NOK")]
TOOLS = [
    {"type": "function", "function": {
        "name": "get_weather", "description": "Current weather for a city.",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}},
    {"type": "function", "function": {
        "name": "convert_currency", "description": "Convert an amount of money between two currencies.",
        "parameters": {"type": "object", "properties": {
            "amount": {"type": "number"}, "from_currency": {"type": "string"}, "to_currency": {"type": "string"}},
            "required": ["amount", "from_currency", "to_currency"]}}},
]
Case = tuple[str, Callable[[dict], bool], bool]  # prompt, check of the reply message, whether tools are declared


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as r:  # noqa: S310 - fixed https addresses
        return r.read()


def number(text: str) -> str | None:
    found = re.findall(r"-?\d[\d,]*\.?\d*", text.replace("$", ""))
    return found[-1].replace(",", "").rstrip(".") if found else None


def text_of(msg: dict) -> str:
    return (msg.get("content") or "").strip()


def gsm8k(n: int) -> list[Case]:
    def case(row: dict) -> Case:
        gold = float(row["answer"].split("####")[-1].strip().replace(",", ""))

        def check(msg: dict) -> bool:
            got = number(text_of(msg).split("Answer:")[-1])
            return got is not None and float(got) == gold

        return (row["question"] + "\n\nSolve it, then give the final number on the last line as: Answer: <number>",
                check, False)

    return [case(json.loads(x)) for x in fetch(GSM8K).decode().splitlines()[:n]]


def knowledge(n: int = 200) -> list[Case]:
    def case(row: dict) -> Case:
        options = "\n".join(f"{letter}. {choice}" for letter, choice in zip("ABCD", row["choices"]))
        gold = "ABCD"[row["answer"]]
        return (f"{row['question']}\n{options}\n\nGive the letter of the correct option on the last line as: Answer: <letter>",
                lambda msg: text_of(msg).split("Answer:")[-1].strip().strip("*.() ")[:1].upper() == gold, False)

    offsets = (0, 3500, 7000, 10500) if n <= 200 else range(0, 14000, 14000 // (n // 50))
    return [case(r["row"]) for offset in offsets for r in json.loads(fetch(MMLU.format(offset)))["rows"]]


def is_json_with(msg: dict, keys: set[str]) -> bool:
    try:
        value = json.loads(text_of(msg).removeprefix("```json").removesuffix("```").strip())
    except ValueError:
        return False
    return isinstance(value, dict) and set(value) == keys


def form() -> list[Case]:
    cases: list[Case] = []
    for i, topic in enumerate(TOPICS):
        n = 4 + i % 5
        lines = lambda msg: [x for x in text_of(msg).splitlines() if x.strip()]  # noqa: E731
        cases += [
            (f"Write exactly {n} words about {topic}. No more, no fewer, and nothing else.",
             lambda msg, n=n: len(text_of(msg).split()) == n, False),
            (f"Write one sentence about {topic} in capital letters only.",
             lambda msg: text_of(msg) == text_of(msg).upper() and any(c.isalpha() for c in text_of(msg)), False),
            (f'Reply with a JSON object that has exactly the keys "topic" and "fact", about {topic}. Nothing else.',
             lambda msg: is_json_with(msg, {"topic", "fact"}), False),
            (f"List exactly {n} facts about {topic}, one per line, each line starting with '- '. Nothing else.",
             lambda msg, n=n: len(lines(msg)) == n and all(x.startswith("- ") for x in lines(msg)), False),
        ]
    return cases


def called(msg: dict, name: str, needle: str) -> bool:
    calls = msg.get("tool_calls") or []
    return bool(calls) and calls[0]["function"]["name"] == name and needle.lower() in calls[0]["function"]["arguments"].lower()


def tools() -> list[Case]:
    cases: list[Case] = [(f"What is the weather like in {city} right now?",
                          lambda msg, city=city: called(msg, "get_weather", city), True) for city in CITIES]
    for i in range(30):
        a, b = PAIRS[i % len(PAIRS)]
        amount = 15 + 37 * i
        cases.append((f"How much is {amount} {a} in {b}?",
                      lambda msg, amount=amount: called(msg, "convert_currency", str(amount)), True))
    return cases


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default=os.environ.get("VLLM_SERVER_URL", "http://localhost:8000/v1"))
    ap.add_argument("--suites", default="gsm8k,knowledge,format,tools")
    ap.add_argument("--n", type=int, default=200, help="GSM8K problems")
    ap.add_argument("--knowledge-n", type=int, default=200, help="MMLU questions, in blocks of 50 spread over the test split")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--show-failures", type=int, default=0, help="print this many failed replies")
    a = ap.parse_args()
    build = {"gsm8k": lambda: gsm8k(a.n), "knowledge": lambda: knowledge(a.knowledge_n), "format": form, "tools": tools}

    def ask(case: Case) -> tuple[bool, int]:
        prompt, check, with_tools = case
        body = {"model": a.model, "temperature": 0, "max_tokens": a.max_tokens,
                "messages": [{"role": "user", "content": prompt}], **({"tools": TOOLS} if with_tools else {})}
        req = urllib.request.Request(a.base_url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=900) as r:  # noqa: S310 - the caller's own server
            out = json.load(r)
        msg = out["choices"][0]["message"]
        if not check(msg) and len(shown) < a.show_failures:
            shown.append(1)
            print("FAILED " + json.dumps({"prompt": prompt, "reply": msg}, ensure_ascii=False)[:1500], flush=True)
        return check(msg), out["usage"]["completion_tokens"]

    scores, shown = {}, []
    for suite in a.suites.split(","):
        with ThreadPoolExecutor(32) as ex:
            res = list(ex.map(ask, build[suite]()))
        scores[suite] = {"n": len(res), "accuracy": sum(r[0] for r in res) / len(res),
                         "completion_tokens": sum(r[1] for r in res) / len(res)}
        print(f"model: {a.model}  {suite:9} {scores[suite]['accuracy']:.1%} on {len(res)} items, "
              f"{scores[suite]['completion_tokens']:.0f} output tokens each", flush=True)
    print("RESULT " + json.dumps({"model": a.model, "general": scores}))


if __name__ == "__main__":
    main()
