"""The no-model baseline: a word bigram model over the training sentences, searched with a beam.

It answers the question a rule-based system would be asked: given only word statistics, which sentence has
these initials? It reads the keys alone and ignores the conversation, like a classic word-prediction keyboard.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from pathlib import Path

BEAM = 100
PER_KEY = 40  # the most frequent words tried for one letter, besides the previous word's known successors


def build(targets: Path):
    uni: Counter[str] = Counter()
    bi: dict[str, Counter[str]] = defaultdict(Counter)
    for line in targets.read_text(encoding="utf-8").split("\n"):
        w = line.split()
        prev = "<s>"
        for x in w:
            uni[x] += 1
            bi[prev][x] += 1
            prev = x
    total = sum(uni.values())
    bi_total = {prev: sum(c.values()) for prev, c in bi.items()}
    succ_by_letter = {prev: defaultdict(list) for prev in bi}
    for prev, c in bi.items():
        for x, _ in c.most_common():
            if len(succ_by_letter[prev][x[0]]) < 60:
                succ_by_letter[prev][x[0]].append(x)
    by_letter: dict[str, list[str]] = defaultdict(list)
    for x, _ in uni.most_common():
        if len(by_letter[x[0]]) < PER_KEY:
            by_letter[x[0]].append(x)

    def logp(prev: str, x: str) -> float:  # interpolated bigram
        seen = bi.get(prev)
        p_bi = seen[x] / bi_total[prev] if seen else 0.0
        return math.log(0.7 * p_bi + 0.3 * (uni[x] + 1) / (total + len(uni)))

    def one(keys: str) -> list[str]:
        beams: list[tuple[float, list[str]]] = [(0.0, [])]
        for g in keys.split():
            nxt = []
            for score, sent in beams:
                prev = sent[-1] if sent else "<s>"
                if len(g) > 1:
                    options = [g]
                else:
                    succ = succ_by_letter.get(prev, {}).get(g, [])
                    options = list(dict.fromkeys(succ + by_letter.get(g, [])[:40]))
                nxt += [(score + logp(prev, x), sent + [x]) for x in options]
            beams = sorted(nxt, key=lambda b: -b[0])[:BEAM]
        return [" ".join(s) for _, s in beams[:5]]

    return lambda batch: [one(keys) for _, _, keys in batch]
