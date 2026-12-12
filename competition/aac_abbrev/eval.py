"""Score a served model on abbreviated typing. One command, any OpenAI-compatible chat server (vLLM).

    python competition/aac_abbrev/eval.py --model <served name> --seed 1 [--base-url $VLLM_SERVER_URL]

`--seed` picks the eval items (seeds 1 to 3 are committed under data/; any other seed is built on the spot
from the public sources, which gives fresh items) and seeds the sampler. For every item the model is asked for
`--samples` completions at temperature 1; completions that do not fit the typed keys are dropped and the rest
are ranked by how often they were drawn. See scoring.py for the metrics. The model is served with its stock
harmony template at reasoning effort `low`, so an untuned model may reason before it answers.

    --system ngram     scores the bigram baseline instead of a served model (no server needed)
    --ablate X         removes one part of the system: no_context (the partner's turn and the words already
                       said are blanked), no_filter (samples that do not fit the keys are kept), no_hints (a
                       miss goes straight to typing the sentence in full)
    --samples 1 --temperature 0     one greedy reply instead of the sampled decoder
    --vocab N          every prompt carries a `Vocabulary:` line, as a keyboard with a personal word list would
                       send: the capitalised words of the intended sentence mixed with N others from the set

The table also has a line per set for the items whose sentence holds a name (abbrev.names_in).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from abbrev import messages, names_in, read_targets
from scoring import HINT_ROUNDS, rank, run, table

HERE = Path(__file__).parent
SETS = ["soda", "taskmaster"]


def load(seed: int, n: int, fresh: Path) -> dict[str, list[dict]]:
    paths = {s: HERE / "data" / f"eval_s{seed}_{s}.jsonl" for s in SETS}
    if not all(p.exists() for p in paths.values()):  # a seed that is not committed: build it outside the repository
        paths = {s: fresh / f"eval_s{seed}_{s}.jsonl" for s in SETS}
        if not all(p.exists() for p in paths.values()):
            subprocess.run([sys.executable, str(HERE / "build_sets.py"), "eval", "--seed", str(seed), "--n", str(n),
                            "--dest", str(fresh)], check=True, cwd=HERE)
    return {s: [json.loads(x) for x in p.open(encoding="utf-8")][:n] for s, p in paths.items()}


def add_vocab(items: list[dict], others: int) -> None:
    """Gives every item a vocabulary line: its own names and `others` names of other items, in a fixed order."""
    pool = sorted({w for it in items for w in names_in(it["target"])})
    for it in items:
        own = names_in(it["target"])
        rest = sorted((w for w in pool if w not in own), key=lambda w: hashlib.sha256(f"{it['id']}:{w}".encode()).digest())
        it["vocab"] = ", ".join(sorted(own + rest[:others], key=lambda w: hashlib.sha256(f"{w}:{it['id']}".encode()).digest()))


def served(base_url: str, api_key: str | None, model: str, samples: int, seed: int, max_tokens: int, workers: int,
           effort: str, ablate: str, temperature: float):
    url = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {api_key}"} if api_key else {})}
    usage: list[tuple[int, float]] = []  # (completion tokens, seconds) per request

    def one(unit: tuple[str, str, str, str]) -> list[str]:
        partner, said, keys, vocab = unit
        if ablate == "no_context":
            partner, said = "", ""
        body = {"model": model, "messages": messages(partner, said, keys, vocab=vocab), "n": samples, "temperature": temperature,
                "seed": seed, "max_tokens": max_tokens, "chat_template_kwargs": {"reasoning_effort": effort}}
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
        last = None
        for _ in range(3):
            try:
                start = time.monotonic()
                with urllib.request.urlopen(req, timeout=600) as r:  # noqa: S310 - the caller's own server
                    out = json.load(r)
                usage.append(((out.get("usage") or {}).get("completion_tokens", 0), time.monotonic() - start))
                return rank([(c["message"].get("content") or "").strip().split("\n")[0] for c in out["choices"]], keys,
                            key_filter=ablate != "no_filter")
            except Exception as e:  # noqa: BLE001 - retried, then raised
                last = e
        raise RuntimeError(f"request failed three times: {last}")

    def propose(batch):
        with ThreadPoolExecutor(workers) as ex:
            return list(ex.map(one, batch))

    return propose, usage


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--base-url", default=os.environ.get("VLLM_SERVER_URL", "http://localhost:8000/v1"))
    ap.add_argument("--api-key-env", default=None)
    ap.add_argument("--system", choices=["served", "ngram"], default="served")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--max-tokens", type=int, default=1024, help="room for an untuned model's reasoning")
    ap.add_argument("--reasoning-effort", default="low", help="the harmony template's effort level, same for every model")
    ap.add_argument("--ablate", choices=["none", "no_context", "no_filter", "no_hints"], default="none")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--vocab", type=int, default=None, help="add a vocabulary line with this many other names")
    ap.add_argument("--n", type=int, default=500, help="items per set")
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--out", default=None, help="directory for per-item results (outside the repository)")
    a = ap.parse_args()

    if a.system == "ngram":
        from ngram_baseline import build  # noqa: PLC0415 - reads the training targets, not needed for a model

        propose, name, usage = build(read_targets()), "ngram", []
    else:
        if not a.model:
            sys.exit("--model is required")
        key = os.environ[a.api_key_env] if a.api_key_env else None
        propose, usage = served(a.base_url, key, a.model, a.samples, a.seed, a.max_tokens, a.workers, a.reasoning_effort, a.ablate,
                                a.temperature)
        name = a.model
    results, named = {}, {}
    for set_name, items in load(a.seed, a.n, Path(a.out or tempfile.gettempdir()) / "eval_sets").items():
        if a.vocab is not None:
            add_vocab(items, a.vocab)
        summary, rows = run(items, propose, 0 if a.ablate == "no_hints" else HINT_ROUNDS)
        results[f"{set_name} (seed {a.seed})"] = summary
        with_name = [r for it, r in zip(items, rows) if names_in(it["target"])]
        if with_name:
            named[f"{set_name}, items with a name"] = {
                "n": len(with_name), "top1": sum(r["top1"] for r in with_name) / len(with_name),
                "top5": sum(r["top5"] for r in with_name) / len(with_name),
                "solved_within_hints": sum(r["solved_round"] is not None for r in with_name) / len(with_name),
                "keystroke_saving": sum(r["saving"] for r in with_name) / len(with_name)}
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            with (out / f"{name.replace('/', '_')}_s{a.seed}_{set_name}.jsonl").open("w", encoding="utf-8") as f:
                f.writelines(json.dumps(r) + "\n" for r in rows)
    total = sum(s["n"] for s in results.values())
    results[f"both sets (seed {a.seed})"] = {
        "n": total, **{k: sum(s[k] * s["n"] for s in results.values()) / total
                       for k in ("top1", "top5", "solved_within_hints", "keystroke_saving")}}
    results.update(named)
    print(f"model: {name}" + (f"  ablation: {a.ablate}" if a.ablate != "none" else "")
          + (f"  vocabulary: own names + {a.vocab}" if a.vocab is not None else "")
          + (f"  samples: {a.samples} at temperature {a.temperature:g}" if (a.samples, a.temperature) != (24, 1.0) else ""))
    print(table(results))
    cost = {}
    if usage:
        cost = {"requests": len(usage), "completion_tokens_per_request": sum(u[0] for u in usage) / len(usage),
                "seconds_per_request": sum(u[1] for u in usage) / len(usage), "samples_per_request": a.samples}
        print(f"per request ({a.samples} samples, {a.workers} in parallel): "
              f"{cost['completion_tokens_per_request']:.0f} output tokens, {cost['seconds_per_request']:.2f} s")
    print("RESULT " + json.dumps({"model": name, "seed": a.seed, "ablate": a.ablate, "vocab": a.vocab, "samples": a.samples,
                                  "temperature": a.temperature, "sets": results, "cost": cost}))


if __name__ == "__main__":
    main()
