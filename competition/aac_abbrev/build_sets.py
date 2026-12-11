"""Build the training set and the eval sets from public dialogue corpora. No model is called.

    python competition/aac_abbrev/build_sets.py train --rows 120000          # data/train.jsonl
    python competition/aac_abbrev/build_sets.py eval --seed 1                # data/eval_s1_{soda,taskmaster}.jsonl
    python competition/aac_abbrev/build_sets.py eval --seed 4 --n 500        # fresh items: any unused seed

Sources
    SODA (allenai/soda, CC BY 4.0): train split for training, test split for the `soda` eval set.
    Taskmaster-2 (google-research-datasets/Taskmaster, CC BY 4.0): human-written user turns, eval only.
        Nothing from it is trained on, so it measures transfer to another source and to human wording.

A unit is one sentence of one turn. Its context is the other speaker's previous turn (`partner`) and whatever
the speaker already said in the same turn (`said`). Eval sentences whose normalised text occurs anywhere in
the training targets are dropped, so no eval sentence was seen in training.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import urllib.request
from pathlib import Path

from abbrev import keys_for, messages, norm, plain, sentences, typing_cost, words

HERE = Path(__file__).parent
DATA = HERE / "data"
CACHE = HERE / ".cache"
TASKMASTER = "https://raw.githubusercontent.com/google-research-datasets/Taskmaster/master/TM-2-2020/data/{d}.json"
TASKMASTER_DOMAINS = ["restaurant-search", "movies", "food-ordering", "hotels", "music", "sports", "flights"]
MAX_PARTNER_WORDS = 60


def _clip(text: str) -> str:
    w = " ".join(text.split()).split(" ")
    return " ".join(w[-MAX_PARTNER_WORDS:])


def units(turns: list[str], lo: int, hi: int, speakers: list[str] | None = None, only: str | None = None):
    """Every usable sentence of a dialogue as (partner, said, target)."""
    for t in range(1, len(turns)):
        if only and speakers and speakers[t] != only:
            continue
        if speakers and speakers[t] == speakers[t - 1]:
            continue
        sents = sentences(turns[t])
        for j, s in enumerate(sents):
            if plain(s) and lo <= len(words(s)) <= hi:
                yield _clip(turns[t - 1]), " ".join(sents[:j]), s


def soda(split: str):
    import pyarrow.parquet as pq  # noqa: PLC0415
    from huggingface_hub import hf_hub_download  # noqa: PLC0415

    path = hf_hub_download("allenai/soda", f"{split}.parquet", repo_type="dataset")
    for batch in pq.ParquetFile(path).iter_batches(columns=["dialogue", "speakers"], batch_size=4096):
        for turns, speakers in zip(batch.column(0).to_pylist(), batch.column(1).to_pylist()):
            yield turns, speakers


def taskmaster():
    CACHE.mkdir(exist_ok=True)
    for d in TASKMASTER_DOMAINS:
        path = CACHE / f"tm2_{d}.json"
        if not path.exists():
            urllib.request.urlretrieve(TASKMASTER.format(d=d), path)  # noqa: S310 - fixed https address
        for conv in json.loads(path.read_text(encoding="utf-8")):
            utt = conv["utterances"]
            yield [u["text"] for u in utt], [u["speaker"] for u in utt]


def build_train(rows: int, seed: int, hint_share: float) -> None:
    rng = random.Random(seed)
    pool, seen = [], set()
    for turns, speakers in soda("train"):
        cand = list(units(turns, 2, 12, speakers))
        rng.shuffle(cand)
        for partner, said, target in cand[:2]:  # at most two sentences per dialogue
            key = norm(target)
            if key not in seen:
                seen.add(key)
                pool.append((partner, said, target))
    rng.shuffle(pool)
    pool = pool[:rows]
    DATA.mkdir(exist_ok=True)
    with (DATA / "train.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for partner, said, target in pool:
            n = len(words(target))
            spelled: set[int] = set()
            if rng.random() < hint_share:  # the user spelled one or two words out
                spelled = set(rng.sample(range(n), k=min(n - 1, rng.choice([1, 1, 2]))))
            f.write(json.dumps({"messages": messages(partner, said, keys_for(target, spelled), target)}) + "\n")
    with (DATA / "train_targets.txt").open("w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sorted(norm(t) for _, _, t in pool)) + "\n")
    print(f"train: {len(pool)} rows ({len(seen)} unique sentences available)")


def _pick(source, n: int, seed: int, tag: str, banned: set[str], only: str | None = None) -> list[dict]:
    """A seeded sample of n units, one per dialogue, none whose sentence is a training target."""
    scored = []
    for i, (turns, speakers) in enumerate(source):
        h = hashlib.sha256(f"{tag}:{seed}:{i}".encode()).digest()
        cand = [u for u in units(turns, 4, 10, speakers, only) if norm(u[2]) not in banned]
        if cand:
            scored.append((h, cand[h[0] % len(cand)]))
    scored.sort(key=lambda x: x[0])
    out, seen = [], set()
    for _, (partner, said, target) in scored:
        if norm(target) in seen:
            continue
        seen.add(norm(target))
        out.append({"id": f"{tag}-s{seed}-{len(out)}", "source": tag, "partner": partner, "said": said,
                    "keys": keys_for(target), "target": target, "full_typing_keys": typing_cost(target)})
        if len(out) == n:
            break
    return out


def build_eval(seed: int, n: int) -> None:
    targets = DATA / "train_targets.txt"
    banned = set(targets.read_text(encoding="utf-8").split("\n")) if targets.exists() else set()
    if not banned:
        print("warning: data/train_targets.txt is missing, so eval sentences are not checked against training")
    for tag, source, only in [("soda", soda("test"), None), ("taskmaster", taskmaster(), "USER")]:
        items = _pick(source, n, seed, tag, banned, only)
        path = DATA / f"eval_s{seed}_{tag}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as f:
            f.writelines(json.dumps(it) + "\n" for it in items)
        print(f"{path.name}: {len(items)} items")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["train", "eval"])
    ap.add_argument("--rows", type=int, default=120000)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--hint-share", type=float, default=0.3)
    a = ap.parse_args()
    if a.what == "train":
        build_train(a.rows, 42 if a.seed is None else a.seed, a.hint_share)
    else:
        build_eval(1 if a.seed is None else a.seed, a.n)
