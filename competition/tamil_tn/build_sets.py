"""Build the eval set and the training set from hand and LLM-drafted templates.

    python build_sets.py --templates data/templates.jsonl --train-n 16000

Eval (data/eval.jsonl, every row tagged with its `split`):
- infamily: training domains, but templates held back from training (10%), fresh seeds
- domain: agriculture and court news, domains no training template comes from
- class: cricket scores on the hand carriers (cricket is trained from LLM carriers, C11)
- hand: the hand-written templates (every class, two-figure sentences, sentences with nothing to change)
- contrast: pairs whose figure strings match and whose readings differ by the carrier (held-back carriers)
- paragraph: 2-4 eval sentences joined into one input
`--eval-seed` redraws every eval item from the same eval-only templates (fresh items for a rerun).
Training (data/train.jsonl, messages only) draws from the remaining LLM templates with its own seed; about 15%
of its rows join 2-5 sentences (some with nothing to change) so the model sees paragraphs. A contrast draw adds
both rows of its pair. No training row, nor any sentence of a training paragraph, repeats an eval input.
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re

import generator as g

# Draw weights. "class:variant" draws a variant of a class (generator.generate's `var`); noise, paren and spaced
# draw a class from their own list. v6-c added the families from the v6-a fresh-dev triage
# (runs/pseudo/v6a_miss_triage.md) and shrank the older classes to keep 16,000 rows.
TRAIN_MIX = {"cardinal": 4.5, "rupee": 4.5, "dollar": 2.5, "currency": 2, "percent": 3.2, "date": 3.6, "phone": 2.5,
             "ordinal": 2.5, "year": 3.2, "unit": 5.8, "time": 3.2, "range": 3.2, "fraction": 2, "score": 2.6,
             "cricket": 2, "slash": 3.8, "hyphen": 2, "trainno": 1.5, "alnum": 2, "latin": 3.2, "latincode": 3,
             "nochange": 1.3, "wiki": 2, "wiki_latin": 2, "contrast": 5,
             # v6-c
             "noise": 7.8, "paren": 4.9, "roman": 2.1, "year:roman": 0.7, "formula:expr": 2.4, "formula:quantity": 1.6,
             "date:nth": 2.7, "date:iso": 1.8, "date:list": 0.9, "spaced": 2.0, "pin": 1, "phone:hotline": 0.7,
             "trainno:wide": 0.5, "year:vaakkil": 0.7, "unit:pressure": 0.6, "rupee:partial": 1.4,
             "year:decade3": 0.45, "slash:allday": 0.3, "range:recipe": 0.7, "range:pair": 0.7}
NOISE_CLASSES = ["cardinal", "rupee", "dollar", "currency", "percent", "date", "phone", "ordinal", "year", "unit", "time",
                 "range", "fraction", "score", "cricket", "slash", "hyphen", "latin", "latincode", "nochange", "roman"]
PAREN_CLASSES = ["cardinal", "rupee", "dollar", "dollar", "currency", "percent", "date", "year", "year", "unit", "unit",
                 "range", "fraction", "score", "cricket", "cricket", "slash", "time", "ordinal", "roman"]
SPACED_CLASSES = ["unit", "unit", "rupee", "dollar", "currency", "percent", "percent"]
MAX_REAL_REPEATS = 3  # draws of one Wikipedia or web sentence in the training set
NOT_A_CLASS = ("wiki", "wiki_latin", "contrast", "noise", "paren", "spaced")  # draws that are not a template class
WIKI_IDENTITY = "data/wiki_identity.jsonl"  # real sentences with no figure: copied unchanged
UNIT_DOMAINS = {  # a unit only in news where it is plausible (a temperature in stock-market news reads oddly)
    "டிகிரி செல்சியஸ்": {"weather", "health", "agriculture", "sports"},
    "மில்லிமீட்டர்": {"weather", "agriculture"},
}
EVAL_SIZES = {"infamily": 600, "domain": 300, "class": 100, "hand": 200, "contrast": 100, "paragraph": 100}


def load_pools(path: str, rng: random.Random):
    train, infamily, domain = (collections.defaultdict(list) for _ in range(3))
    for line in open(path, encoding="utf-8"):
        t = json.loads(line)
        if t["unit"] in UNIT_DOMAINS and t["domain"] not in UNIT_DOMAINS[t["unit"]]:
            continue
        entry = g.normalize_template(t["template"], t["tag"], t["class"])
        if t["class"] == "hyphen" and t["unit"] == "name" and not g.is_name_carrier(*entry):
            continue  # no cue that a-b is a name: the reading would be undecidable against a range
        if t["class"] == "alnum" and re.search(r"(?<![\u0b80-\u0bff])ஐ-?\{X\}", entry[0]):
            continue  # ஐ before a number joins it when spoken: ஐ நூறு is heard as ஐநூறு
        if t["unit"]:
            g.unit_hint[entry[0]] = t["unit"]
        if t["split"] == "eval":
            domain[t["class"]].append(entry)
        elif rng.random() < 0.1:
            infamily[t["class"]].append(entry)
        else:
            train[t["class"]].append(entry)
    return train, infamily, domain


def build_rows(rng: random.Random, cls: str, pools, wiki: dict[str, list[str]], idx: int, seed: int,
               used: collections.Counter | None = None) -> list[dict]:
    """One draw: a single row, or both rows of a contrast pair. `used` caps how often one real sentence repeats."""
    if cls in ("wiki", "wiki_latin"):
        text = rng.choice(wiki[cls])
        for _ in range(20):
            if used is None or used[text] < MAX_REAL_REPEATS:
                break
            text = rng.choice(wiki[cls])
        if used is not None:
            used[text] += 1
        return [g.to_row(g.Item("nochange", text, text), idx, seed)]
    if cls == "contrast":
        return [g.to_row(item, idx, seed) for item in g.make_contrast(rng, pools)]
    return [g.to_row(draw(rng, cls, pools), idx, seed)]


def draw(rng: random.Random, key: str, pools) -> g.Item:
    """One item for a TRAIN_MIX key: a class, a class:variant, or noise / paren / spaced over their class lists."""
    if key in ("noise", "paren"):
        cls = rng.choice(NOISE_CLASSES if key == "noise" else PAREN_CLASSES)
        return g.generate(rng, cls, pools, key)
    if key == "spaced":
        for _ in range(40):
            item = g.generate(rng, rng.choice(SPACED_CLASSES), pools, "spaced")
            if re.search(r"\d\. \d", item.written):
                return item
        return item
    cls, _, var = key.partition(":")
    return g.generate(rng, cls, pools, var or None)


def load_wiki(path: str) -> dict[str, list[str]]:
    """Unchanged real sentences: Wikipedia and sentences with Latin words (C3) kept apart so the mix can weigh them."""
    wiki = {"wiki": [], "wiki_latin": []}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        wiki["wiki_latin" if r.get("kind") == "latin" else "wiki"].append(r["text"])
    return {k: list(dict.fromkeys(v)) for k, v in wiki.items()}


def rows_from(rng, pools, classes, n, split, seed):
    out = []
    for i in range(n):
        cls = classes[i % len(classes)]
        row = g.to_row(draw(rng, cls, pools) if pools is not None else g.generate(rng, cls, pools), i, seed)
        out.append({**row, "split": split})
    return out


def join_rows(parts: list[dict], idx: int, seed: int, split: str | None = None) -> dict:
    """One paragraph from several rows; an accepted reading of one sentence stays accepted within it."""
    item = g.Item("paragraph", " ".join(p["input"] for p in parts), " ".join(p["output"] for p in parts),
                  [v for p in parts for v in p["values"]])
    for i, p in enumerate(parts):
        for alt in p["accept"]:
            item.accept.append(" ".join(alt if j == i else q["output"] for j, q in enumerate(parts)))
    row = g.to_row(item, idx, seed)
    return {**row, "split": split} if split else row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--templates", default="data/templates.jsonl")
    ap.add_argument("--train-n", type=int, default=16000)
    ap.add_argument("--eval-out", default="data/eval.jsonl")
    ap.add_argument("--train-out", default="data/train.jsonl")
    ap.add_argument("--eval-seed", type=int, default=1000, help="change it to draw fresh eval items")
    ap.add_argument("--eval-only", action="store_true")
    args = ap.parse_args()
    es = args.eval_seed

    train_pool, infamily_pool, domain_pool = load_pools(args.templates, random.Random(7))
    classes = list(dict.fromkeys(k.partition(":")[0] for k in TRAIN_MIX if k not in NOT_A_CLASS))
    keys = [k for k in TRAIN_MIX if k not in NOT_A_CLASS]  # eval draws every class and variant, like training
    single = [k for k in keys if k != "nochange"]
    evals = (
        rows_from(random.Random(es + 1), infamily_pool, [k for k in single if infamily_pool[k.partition(":")[0]]] + ["nochange"],
                  EVAL_SIZES["infamily"], "infamily", es + 1)
        + rows_from(random.Random(es + 2), domain_pool, [k for k in keys if domain_pool[k.partition(":")[0]]],
                    EVAL_SIZES["domain"], "domain", es + 2)
        + rows_from(random.Random(es + 3), None, g.HELD_OUT_CLASSES, EVAL_SIZES["class"], "class", es + 3)
        + rows_from(random.Random(es + 4), None, [c for c in g.TEMPLATES if c not in g.HELD_OUT_CLASSES],
                    EVAL_SIZES["hand"], "hand", es + 4)
    )
    held = {c: infamily_pool.get(c, []) + domain_pool.get(c, []) for c in set(infamily_pool) | set(domain_pool)}
    crng = random.Random(es + 6)
    pairs = []
    while len(pairs) < EVAL_SIZES["contrast"]:
        pairs += [{**g.to_row(item, len(pairs) + k, es + 6), "split": "contrast"}
                  for k, item in enumerate(g.make_contrast(crng, held))]
    evals += pairs
    prng = random.Random(es + 5)
    evals += [join_rows(prng.sample(evals[:EVAL_SIZES["infamily"] + EVAL_SIZES["domain"]], prng.randint(2, 4)), i, es + 5, "paragraph")
              for i in range(EVAL_SIZES["paragraph"])]
    with open(args.eval_out, "w", encoding="utf-8") as f:
        for r in evals:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("eval", collections.Counter(r["split"] for r in evals))
    print("eval classes", collections.Counter(r["class"] for r in evals))
    if args.eval_only:
        return
    eval_inputs = {r["input"] for r in evals if r["split"] != "paragraph"}

    rng = random.Random(42)
    weights = [TRAIN_MIX[c] for c in TRAIN_MIX]
    wiki = load_wiki(WIKI_IDENTITY)
    used = collections.Counter()
    drawn = collections.Counter()  # sentences per TRAIN_MIX key, paragraph parts included
    train, idx = [], 0
    while len(train) < args.train_n:
        cls = rng.choices(list(TRAIN_MIX), weights)[0]
        rows = build_rows(rng, cls, train_pool, wiki, idx, 42, used)
        drawn[cls] += len(rows)
        if cls != "contrast" and rng.random() < 0.15:  # a paragraph: 2-5 sentences, some unchanged
            extra = []
            for _ in range(rng.randint(1, 4)):
                c = rng.choices([k for k in TRAIN_MIX if k != "contrast"], [TRAIN_MIX[k] for k in TRAIN_MIX if k != "contrast"])[0]
                extra += build_rows(rng, c, train_pool, wiki, idx, 42, used)
                drawn[c] += 1
            if not any(p["input"] in eval_inputs for p in [*rows, *extra]):
                rows = [join_rows([*rows, *extra], idx, 42)]
        idx += 1
        if not any(r["input"] in eval_inputs for r in rows):
            train.extend(rows)
    train = train[:args.train_n]

    with open(args.train_out, "w", encoding="utf-8") as f:
        for r in train:
            f.write(json.dumps({"messages": r["messages"]}, ensure_ascii=False) + "\n")
    print("train", len(train), "templates:", {c: len(v) for c, v in train_pool.items()})
    print("train sentences drawn per mix key:", dict(drawn.most_common()))


if __name__ == "__main__":
    main()
