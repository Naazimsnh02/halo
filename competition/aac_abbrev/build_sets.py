"""Build the training set and the eval sets from public dialogue corpora. No model is called.

    python competition/aac_abbrev/build_sets.py train --rows 120000          # data/train.jsonl (v1: SODA only)
    python competition/aac_abbrev/build_sets.py train --rows 150000 --multiwoz --out train_v2.jsonl
    python competition/aac_abbrev/build_sets.py train --rows 120000 --multiwoz --replay data/replay.jsonl \
        data/replay_tools.jsonl --out train_v4.jsonl                         # the submitted recipe
    python competition/aac_abbrev/build_sets.py train --rows 120000 --multiwoz --replay data/replay.jsonl \
        --out train_v3.jsonl                                                 # the stock-template recipe
    python competition/aac_abbrev/build_sets.py eval --seed 1                # data/eval_s1_{soda,taskmaster}.jsonl
    python competition/aac_abbrev/build_sets.py eval --seed 4 --n 500        # fresh items: any unused seed

Sources
    SODA (allenai/soda, CC BY 4.0): train split for training, test split for the `soda` eval set.
    Taskmaster-2 (google-research-datasets/Taskmaster, CC BY 4.0): human-written user turns, eval only.
        Nothing from it is trained on, so it measures transfer to another source and to human wording.
    MultiWOZ 2.2 (budzianowski/multiwoz, MIT): human-written dialogues, train split, training only (--multiwoz).

With --replay the rows are written for gpt-oss's stock harmony template: every task row carries an empty
`thinking` and `effort: low` (answer at once), and the replay rows (make_replay.py) keep the base model's own
reasoning. Rows are laid out in blocks of --block, each block all task rows or all replay rows of similar
length, and the config reads the file in order, so a batch never pads short task rows to a long replay row.

A unit is one sentence of one turn. Its context is the other speaker's previous turn (`partner`) and whatever
the speaker already said in the same turn (`said`). Eval sentences whose normalised text occurs anywhere in
the training targets are dropped, and a training build drops every sentence of the committed eval sets, so no
eval sentence is seen in training whichever was built first.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import random
import urllib.request
from pathlib import Path

from abbrev import keys_for, messages, norm, plain, sentences, typing_cost, words

HERE = Path(__file__).parent
DATA = HERE / "data"
CACHE = Path(os.environ.get("AAC_ABBREV_CACHE", HERE / ".cache"))  # downloads; point it outside the repository
SODA_TEST = "https://huggingface.co/datasets/naazimsnh02/aac-abbrev-typing/resolve/main/sources/soda_test_dialogues.jsonl.gz"
TASKMASTER = "https://raw.githubusercontent.com/google-research-datasets/Taskmaster/master/TM-2-2020/data/{d}.json"
TASKMASTER_DOMAINS = ["restaurant-search", "movies", "food-ordering", "hotels", "music", "sports", "flights"]
MULTIWOZ = "https://raw.githubusercontent.com/budzianowski/multiwoz/master/data/MultiWOZ_2.2/train/dialogues_{i:03d}.json"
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
    if split == "test":  # a plain copy of the test split's dialogues, so an eval build needs no parquet reader
        CACHE.mkdir(parents=True, exist_ok=True)
        path = CACHE / "soda_test_dialogues.jsonl.gz"
        if not path.exists():
            urllib.request.urlretrieve(SODA_TEST, path)  # noqa: S310 - fixed https address
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                yield tuple(json.loads(line))
        return
    import pyarrow.parquet as pq  # noqa: PLC0415
    from huggingface_hub import hf_hub_download  # noqa: PLC0415

    path = hf_hub_download("allenai/soda", f"{split}.parquet", repo_type="dataset")
    for batch in pq.ParquetFile(path).iter_batches(columns=["dialogue", "speakers"], batch_size=4096):
        for turns, speakers in zip(batch.column(0).to_pylist(), batch.column(1).to_pylist()):
            yield turns, speakers


def taskmaster():
    CACHE.mkdir(parents=True, exist_ok=True)
    for d in TASKMASTER_DOMAINS:
        path = CACHE / f"tm2_{d}.json"
        if not path.exists():
            urllib.request.urlretrieve(TASKMASTER.format(d=d), path)  # noqa: S310 - fixed https address
        for conv in json.loads(path.read_text(encoding="utf-8")):
            utt = conv["utterances"]
            yield [u["text"] for u in utt], [u["speaker"] for u in utt]


def multiwoz():
    CACHE.mkdir(parents=True, exist_ok=True)
    for i in range(1, 18):
        path = CACHE / f"multiwoz22_train_{i:03d}.json"
        if not path.exists():
            urllib.request.urlretrieve(MULTIWOZ.format(i=i), path)  # noqa: S310 - fixed https address
        for conv in json.loads(path.read_text(encoding="utf-8")):
            yield [t["utterance"] for t in conv["turns"]], [t["speaker"] for t in conv["turns"]]


def _eval_sentences() -> set[str]:
    return {norm(json.loads(line)["target"]) for p in DATA.glob("eval_s*.jsonl") for line in p.open(encoding="utf-8")}


def _blocks(task: list[dict], replay: list[dict], block: int, rng: random.Random) -> list[dict]:
    replay = sorted(replay, key=lambda r: len(json.dumps(r)))
    groups = [task[i:i + block] for i in range(0, len(task) - block + 1, block)]
    groups += [replay[i:i + block] for i in range(0, len(replay) - block + 1, block)]
    rng.shuffle(groups)
    return [row for g in groups for row in g]


def build_train(rows: int, seed: int, hint_share: float, with_multiwoz: bool, out: str,
                replay: list[str] | None = None, block: int = 16) -> None:
    rng = random.Random(seed)
    held_out = _eval_sentences()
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
    pool = [u for u in pool[:rows] if norm(u[2]) not in held_out]
    if with_multiwoz:
        extra = []
        for turns, speakers in multiwoz():
            for partner, said, target in units(turns, 2, 12, speakers):
                key = norm(target)
                if key not in seen and key not in held_out:
                    seen.add(key)
                    extra.append((partner, said, target))
        print(f"multiwoz: {len(extra)} sentences")
        pool += extra
        rng.shuffle(pool)
    DATA.mkdir(exist_ok=True)
    task = []
    for partner, said, target in pool:
        n = len(words(target))
        spelled: set[int] = set()
        if rng.random() < hint_share:  # the user spelled one or two words out
            spelled = set(rng.sample(range(n), k=min(n - 1, rng.choice([1, 1, 2]))))
        task.append({"messages": messages(partner, said, keys_for(target, spelled), target)})
    if replay:
        for row in task:
            row["messages"][-1]["thinking"] = ""
            row["effort"] = "low"
        kept = [{k: r[k] for k in ("messages", "tools", "effort") if k in r}
                for path in replay for r in map(json.loads, open(path, encoding="utf-8"))]
        print(f"replay: {len(kept)} rows")
        task = _blocks(task, kept, block, rng)
    with (DATA / out).open("w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(row) + "\n" for row in task)
    targets = DATA / "train_targets.txt"  # the union over every build, so later eval seeds avoid all of them
    known = set(targets.read_text(encoding="utf-8").split("\n")) if targets.exists() else set()
    with targets.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sorted((known | {norm(t) for _, _, t in pool}) - {""})) + "\n")
    print(f"{out}: {len(task)} rows")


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


def build_eval(seed: int, n: int, dest: Path = DATA) -> None:
    targets = DATA / "train_targets.txt"
    banned = set(targets.read_text(encoding="utf-8").split("\n")) if targets.exists() else set()
    if not banned:
        print("warning: data/train_targets.txt is missing, so eval sentences are not checked against training")
    for tag, source, only in [("soda", soda("test"), None), ("taskmaster", taskmaster(), "USER")]:
        items = _pick(source, n, seed, tag, banned, only)
        dest.mkdir(parents=True, exist_ok=True)
        path = dest / f"eval_s{seed}_{tag}.jsonl"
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
    ap.add_argument("--multiwoz", action="store_true", help="add MultiWOZ 2.2 human-written sentences to training")
    ap.add_argument("--out", default="train.jsonl")
    ap.add_argument("--replay", nargs="+", default=None,
                    help="files of replay rows from make_replay.py; switches to the harmony format")
    ap.add_argument("--dest", default=None, help="folder for an eval build; data/ when left out")
    ap.add_argument("--block", type=int, default=16, help="rows per block with --replay; use the training batch size")
    a = ap.parse_args()
    if a.what == "train":
        build_train(a.rows, 42 if a.seed is None else a.seed, a.hint_share, a.multiwoz, a.out, a.replay, a.block)
    else:
        build_eval(1 if a.seed is None else a.seed, a.n, Path(a.dest) if a.dest else DATA)
