"""Build the training set and the eval sets from public dialogue corpora. No model is called.

    python competition/aac_abbrev/build_sets.py train --rows 120000          # data/train.jsonl (v1: SODA only)
    python competition/aac_abbrev/build_sets.py train --rows 150000 --multiwoz --out train_v2.jsonl
    python competition/aac_abbrev/build_sets.py train --rows 120000 --multiwoz --replay data/replay.jsonl \
        data/replay_tools.jsonl --out train_v4.jsonl                         # the v4 recipe
    python competition/aac_abbrev/build_sets.py train --rows 200000 --multiwoz --abcd --drop-near 80 \
        --vocab-share 0.5 --replay data/replay.jsonl data/replay_tools.jsonl --out train_v5.jsonl   # the v5 recipe
    python competition/aac_abbrev/build_sets.py train --rows 120000 --multiwoz --replay data/replay.jsonl \
        --out train_v3.jsonl                                                 # the stock-template recipe
    python competition/aac_abbrev/build_sets.py eval --seed 1                # data/eval_s1_{soda,taskmaster}.jsonl
    python competition/aac_abbrev/build_sets.py eval --seed 4 --n 500        # fresh items: any unused seed

Sources
    SODA (allenai/soda, CC BY 4.0): train split for training, test split for the `soda` eval set.
    Taskmaster-2 (google-research-datasets/Taskmaster, CC BY 4.0): human-written user turns, eval only.
        Nothing from it is trained on, so it measures transfer to another source and to human wording.
    MultiWOZ 2.2 (budzianowski/multiwoz, MIT): human-written dialogues, train split, training only (--multiwoz).
    ABCD (asappresearch/abcd, MIT): human-written customer-service chats, train split, training only (--abcd).

--drop-near S removes every training sentence whose rapidfuzz ratio to a committed eval sentence is S or more
(the measure of overlap_check.py), so the committed eval seeds have no close neighbour in training.
--vocab-share P gives that share of the rows whose sentence holds a name a `Vocabulary:` line with those names
among 2 to 10 others, and the same line with other names only to a twentieth of the remaining rows.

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
import re
import urllib.request
from pathlib import Path

from abbrev import keys_for, messages, names_in, norm, plain, read_targets, sentences, typing_cost, words, write_targets

HERE = Path(__file__).parent
DATA = HERE / "data"
CACHE = Path(os.environ.get("AAC_ABBREV_CACHE", HERE / ".cache"))  # downloads; point it outside the repository
SODA_TEST = "https://huggingface.co/datasets/naazimsnh02/aac-abbrev-typing/resolve/main/sources/soda_test_dialogues.jsonl.gz"
TASKMASTER = "https://raw.githubusercontent.com/google-research-datasets/Taskmaster/master/TM-2-2020/data/{d}.json"
TASKMASTER_DOMAINS = ["restaurant-search", "movies", "food-ordering", "hotels", "music", "sports", "flights"]
MULTIWOZ = "https://raw.githubusercontent.com/budzianowski/multiwoz/master/data/MultiWOZ_2.2/train/dialogues_{i:03d}.json"
ABCD = "https://raw.githubusercontent.com/asappresearch/abcd/master/data/abcd_v1.1.json.gz"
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


def abcd():
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / "abcd_v1.1.json.gz"
    if not path.exists():
        urllib.request.urlretrieve(ABCD, path)  # noqa: S310 - fixed https address
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for conv in json.load(f)["train"]:
            said = [(speaker, text) for speaker, text in conv["original"] if speaker in ("agent", "customer")]
            yield [text for _, text in said], [speaker for speaker, _ in said]


def _far_from_eval(pool: list[tuple[str, str, str]], cutoff: int) -> list[tuple[str, str, str]]:
    """The units whose sentence is less than `cutoff` similar to every committed eval sentence."""
    import numpy as np  # noqa: PLC0415 - only this option needs them
    from rapidfuzz import fuzz, process  # noqa: PLC0415

    flat = lambda s: " ".join(re.sub(r"[^a-z0-9 ]", "", s.lower()).split())  # noqa: E731 - overlap_check.plain
    held = sorted({flat(json.loads(line)["target"]) for p in DATA.glob("eval_s*.jsonl") for line in p.open(encoding="utf-8")})
    mine = [flat(t) for _, _, t in pool]
    nearest = np.zeros(len(mine), dtype=np.uint8)
    for i in range(0, len(held), 200):
        nearest = np.maximum(nearest, process.cdist(held[i:i + 200], mine, scorer=fuzz.ratio, workers=-1,
                                                    score_cutoff=cutoff, dtype=np.uint8).max(axis=0))
    return [u for u, s in zip(pool, nearest) if s < cutoff]


def _eval_sentences() -> set[str]:
    return {norm(json.loads(line)["target"]) for p in DATA.glob("eval_s*.jsonl") for line in p.open(encoding="utf-8")}


def _blocks(task: list[dict], replay: list[dict], block: int, rng: random.Random) -> list[dict]:
    replay = sorted(replay, key=lambda r: len(json.dumps(r)))
    groups = [task[i:i + block] for i in range(0, len(task) - block + 1, block)]
    groups += [replay[i:i + block] for i in range(0, len(replay) - block + 1, block)]
    rng.shuffle(groups)
    return [row for g in groups for row in g]


def build_train(rows: int, seed: int, hint_share: float, with_multiwoz: bool, out: str,
                replay: list[str] | None = None, block: int = 16, with_abcd: bool = False, drop_near: int = 0,
                vocab_share: float = 0.0) -> None:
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
    if with_abcd:
        extra = []
        for turns, speakers in abcd():
            for partner, said, target in units(turns, 2, 12, speakers):
                key = norm(target)
                if key not in seen and key not in held_out:
                    seen.add(key)
                    extra.append((partner, said, target))
        print(f"abcd: {len(extra)} sentences")
        pool += extra
        rng.shuffle(pool)
    if drop_near:
        before = len(pool)
        pool = _far_from_eval(pool, drop_near)
        print(f"dropped {before - len(pool)} sentences at similarity {drop_near} or more to an eval sentence")
    DATA.mkdir(exist_ok=True)
    known_names = sorted({w for _, _, t in pool for w in names_in(t)}) if vocab_share else []
    task = []
    for partner, said, target in pool:
        n = len(words(target))
        spelled: set[int] = set()
        if rng.random() < hint_share:  # the user spelled one or two words out
            spelled = set(rng.sample(range(n), k=min(n - 1, rng.choice([1, 1, 2]))))
        vocab = ""
        if vocab_share:
            own = names_in(target)
            if rng.random() < (vocab_share if own else 0.05):
                listed = own + [w for w in rng.sample(known_names, k=rng.randint(2, 10)) if w not in own]
                rng.shuffle(listed)
                vocab = ", ".join(listed)
        task.append({"messages": messages(partner, said, keys_for(target, spelled), target, vocab)})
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
    # the union over every build, so later eval seeds avoid all of them
    write_targets(set(read_targets()) | {norm(t) for _, _, t in pool})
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
    banned = set(read_targets())
    if not banned:
        print("warning: data/train_targets.txt.gz is missing, so eval sentences are not checked against training")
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
    ap.add_argument("--abcd", action="store_true", help="add ABCD human-written sentences to training")
    ap.add_argument("--drop-near", type=int, default=0, help="drop training sentences this similar to an eval sentence")
    ap.add_argument("--vocab-share", type=float, default=0.0, help="share of name-bearing rows given a vocabulary line")
    ap.add_argument("--out", default="train.jsonl")
    ap.add_argument("--replay", nargs="+", default=None,
                    help="files of replay rows from make_replay.py; switches to the harmony format")
    ap.add_argument("--dest", default=None, help="folder for an eval build; data/ when left out")
    ap.add_argument("--block", type=int, default=16, help="rows per block with --replay; use the training batch size")
    a = ap.parse_args()
    if a.what == "train":
        build_train(a.rows, 42 if a.seed is None else a.seed, a.hint_share, a.multiwoz, a.out, a.replay, a.block, a.abcd,
                    a.drop_near, a.vocab_share)
    else:
        build_eval(1 if a.seed is None else a.seed, a.n, Path(a.dest) if a.dest else DATA)
