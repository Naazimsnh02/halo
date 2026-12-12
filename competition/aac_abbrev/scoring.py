"""Score a system on abbreviated-typing items, including the simulated typing session.

A system is a function `propose(batch) -> list of candidate lists`, where a batch is a list of
(partner, said, keys, vocabulary) and every candidate list is ranked best first. The session each item goes through:

    round 0   the user types one letter per word; the system shows five sentences
    hit       the user picks the sentence: one more key press
    miss      the user spells out the first word the top sentence got wrong (or the first one still
              abbreviated, when nothing was shown) and the system proposes again, at most twice
    give up   after the third miss the user types the whole sentence

Key presses: one per letter typed, one more per spelled-out word (it has to be closed), one to pick a
sentence. A full-typing fallback is charged on top of everything typed before it. Keystroke saving is
1 - presses / presses_to_type_the_sentence_in_full, averaged over items.
"""
from __future__ import annotations

from collections import Counter
from typing import Callable

from abbrev import fits, keys_for, norm, typing_cost, words

Batch = list[tuple[str, str, str, str]]
SHOWN = 5
HINT_ROUNDS = 2


def rank(samples: list[str], keys: str, key_filter: bool = True) -> list[str]:
    """Distinct samples that fit the keys, most frequent first (ties keep the order they were drawn in)."""
    counts: Counter[str] = Counter()
    for s in samples:
        if s and (fits(s, keys) or not key_filter):
            counts[norm(s)] += 1
    return [s for s, _ in counts.most_common()]


def _presses(keys: str) -> int:
    groups = keys.split()
    return sum(len(g) for g in groups) + sum(len(g) > 1 for g in groups)


def run(items: list[dict], propose: Callable[[Batch], list[list[str]]],
        hint_rounds: int = HINT_ROUNDS) -> tuple[dict, list[dict]]:
    state = [{"spelled": set(), "done": None, "rounds": []} for _ in items]
    for rnd in range(hint_rounds + 1):
        todo = [i for i, s in enumerate(state) if s["done"] is None]
        if not todo:
            break
        keys = {i: keys_for(items[i]["target"], state[i]["spelled"]) for i in todo}
        cands = propose([(items[i]["partner"], items[i]["said"], keys[i], items[i].get("vocab", "")) for i in todo])
        for i, cand in zip(todo, cands):
            target, st = norm(items[i]["target"]), state[i]
            shown = cand[:SHOWN]
            st["rounds"].append({"keys": keys[i], "shown": shown})
            if target in shown:
                st["done"] = _presses(keys[i]) + 1
            elif rnd == hint_rounds:
                st["done"] = _presses(keys[i]) + typing_cost(target)
            else:
                tw, top = words(target), (shown[0].split() if shown else [])
                wrong = [j for j, w in enumerate(tw) if j not in st["spelled"] and (j >= len(top) or top[j] != w)]
                st["spelled"].add(wrong[0] if wrong else next(j for j in range(len(tw)) if j not in st["spelled"]))
    rows, n = [], len(items)
    for it, st in zip(items, state):
        first = st["rounds"][0]["shown"]
        target = norm(it["target"])
        rows.append({"id": it["id"], "target": target, "top1": bool(first) and first[0] == target,
                     "top5": target in first, "solved_round": next((r for r, x in enumerate(st["rounds"])
                                                                    if target in x["shown"]), None),
                     "presses": st["done"], "saving": 1 - st["done"] / typing_cost(target), "rounds": st["rounds"]})
    summary = {
        "n": n,
        "top1": sum(r["top1"] for r in rows) / n,
        "top5": sum(r["top5"] for r in rows) / n,
        "solved_within_hints": sum(r["solved_round"] is not None for r in rows) / n,
        "keystroke_saving": sum(r["saving"] for r in rows) / n,
    }
    return summary, rows


def table(results: dict[str, dict]) -> str:
    head = f"{'set':28} {'n':>5} {'top1':>7} {'top5':>7} {'solved<=2 hints':>16} {'keystroke saving':>17}"
    lines = [head]
    for name, s in results.items():
        lines.append(f"{name:28} {s['n']:5d} {s['top1']:7.1%} {s['top5']:7.1%} {s['solved_within_hints']:16.1%} "
                     f"{s['keystroke_saving']:17.1%}")
    return "\n".join(lines)
