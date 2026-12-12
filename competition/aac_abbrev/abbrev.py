"""Shared rules of the abbreviated-typing task: how a sentence becomes keys, and what counts as a match.

The user types the first letter of each word of the sentence they want to say. A word they choose to spell
out stays whole. Keys are shown to the model separated by spaces, one key group per word:

    "It went fine, but I need a rest."  ->  "i w f b i n a r"
    with "fine" spelled out             ->  "i w fine b i n a r"

No model, no randomness and no dependency lives in this file, so the organizers can build fresh items from any
sentences with `keys_for` and score with `same_sentence`.
"""
from __future__ import annotations

import gzip
import re
from pathlib import Path

SYSTEM = (
    "You expand abbreviated typing for a person who types with an eye-gaze keyboard. Each key group stands for "
    "one word of the sentence they want to say: a single letter is the word's first letter, and a longer group "
    "is the whole word. Reply with the sentence only."
)

_SPLIT = re.compile(r"(?<=[.!?])\s+")
_ALLOWED = re.compile(r"[A-Za-z' ,.!?-]+")

TARGETS = Path(__file__).parent / "data" / "train_targets.txt.gz"



def words(sentence: str) -> list[str]:
    """Lower-cased words. An apostrophe stays inside its word (don't = one word); a hyphen separates words."""
    s = sentence.lower().replace("’", "'")
    s = re.sub(r"[^a-z' ]+", " ", s)
    return [w.strip("'") for w in s.split() if w.strip("'")]


def norm(sentence: str) -> str:
    return " ".join(words(sentence))


def keys_for(sentence: str, spelled: frozenset[int] | set[int] = frozenset()) -> str:
    """The keys the user types; word positions in `spelled` are typed in full."""
    return " ".join(w if i in spelled else w[0] for i, w in enumerate(words(sentence)))


def fits(candidate: str, keys: str) -> bool:
    """Whether a candidate sentence is a possible reading of the keys."""
    cand, groups = words(candidate), keys.split()
    return len(cand) == len(groups) and all(c == g if len(g) > 1 else c[0] == g for c, g in zip(cand, groups))


def same_sentence(candidate: str, target: str) -> bool:
    return norm(candidate) == norm(target)


def sentences(turn: str) -> list[str]:
    return [s.strip() for s in _SPLIT.split(" ".join(turn.split())) if s.strip()]


def plain(sentence: str) -> bool:
    """A sentence the task covers: letters and basic punctuation only (no digits, symbols or names in brackets)."""
    return bool(_ALLOWED.fullmatch(sentence))


def names_in(sentence: str) -> list[str]:
    """Words a keyboard could hold as personal vocabulary: capitalised inside the sentence, or all capitals."""
    out: list[str] = []
    for i, token in enumerate(sentence.replace("’", "'").split()):
        w = token.strip(",.!?-'").removesuffix("'s")
        if len(w) > 1 and w[0].isupper() and not w.startswith("I'") and (i > 0 or w.isupper()) and w not in out:
            out.append(w)
    return out


def user_prompt(partner: str, said: str, keys: str, vocab: str = "") -> str:
    lines = [f"Partner: {partner}"]
    if said:
        lines.append(f"Already said: {said}")
    if vocab:
        lines.append(f"Vocabulary: {vocab}")
    lines.append(f"Keys: {keys}")
    return "\n".join(lines)


def messages(partner: str, said: str, keys: str, target: str | None = None, vocab: str = "") -> list[dict]:
    out = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user_prompt(partner, said, keys, vocab)}]
    if target is not None:
        out.append({"role": "assistant", "content": target})
    return out


def typing_cost(target: str) -> int:
    """Key presses to type the sentence in full: every letter and apostrophe plus the spaces between words."""
    w = words(target)
    return sum(len(x) for x in w) + len(w) - 1


def read_targets() -> list[str]:
    """Every normalised sentence a training file has held, or an empty list when the file is missing."""
    if not TARGETS.exists():
        return []
    with gzip.open(TARGETS, "rt", encoding="utf-8") as f:
        return [line for line in f.read().split("\n") if line]


def write_targets(sentences: set[str]) -> None:
    with TARGETS.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as f:
        f.write(("\n".join(sorted(sentences - {""})) + "\n").encode("utf-8"))
