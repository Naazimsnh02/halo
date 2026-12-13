"""Self-check of generated gold: every row reads back to the values its maker says it speaks.

A row is bad when its gold keeps a digit or a currency/percent/degree sign, or when the number words the v6 reader
finds in the gold differ from the row's `nums` plus the number words its carrier already holds.

    python selfcheck.py --n 100000 --templates data/templates.jsonl
"""

from __future__ import annotations

import argparse
import collections
import random
import re
from decimal import Decimal

import build_sets
import generator as g
import numwords
import roundtrip
import verifier

roundtrip.lexicon = numwords.lexicon_v6  # the v6 reader with every suffix the generator writes
LEFTOVER = re.compile(r"[0-9௦-௯₹$€£¥%°½¼¾]")


FRACTION_ENDINGS = sorted(["யிலிருந்து", "யாகவும்", "யுடன்", "க்கான", "க்கும்", "க்குள்", "க்கு", "யில்", "யின்", "யாக",
                           "யை", "யும்", "யால்", "ுக்கான", "ுக்கும்", "ுக்கு", "ிலிருந்து", "ில்", "ின்", "ாக", "ாகவும்", "ால்", "ை",
                           "ுடன்"],
                          key=len, reverse=True)


def _fraction_like(word: str) -> bool:
    return word in roundtrip.FRACTION_WORD or (word.endswith("ரை") and roundtrip._bare_number(word[:-2] + "ு"))


def presplit(tok: str) -> str:
    """Forms the v6 reader does not take apart: a fraction with a case ending (இரண்டரைக்கான, காலுக்கு) and the
    doubled hard consonant before the next word (ஐந்தாகக் கொண்ட, ஒன்றைப் பதிவு)."""
    lex = numwords.lexicon_v6()
    if len(tok) > 3 and tok[-1] == "்" and tok[-2] in "கசதப":
        inner = presplit(tok[:-2])
        if inner in lex or inner != tok[:-2]:
            return inner
    for ending in FRACTION_ENDINGS:
        if tok.endswith(ending):
            base = tok[:-len(ending)]
            for cand in (base, base + "்"):
                if _fraction_like(cand):
                    return cand
    return tok


def spoken_values(text: str) -> collections.Counter:
    text = re.sub(r"எண் (?=[\u0b80-\u0bff])", "எண் | ", text)  # the reader joins எண் பத்து into எண்பத்து (90)
    tokens = roundtrip.tokenize(roundtrip._singular(roundtrip._unhyphen_v2(roundtrip._respell(text))))
    tokens = [presplit(t) for t in tokens]
    return collections.Counter(format(s.value.normalize(), "f") for s in roundtrip.find_numbers_v2(tokens))


def carrier_values(row: dict) -> collections.Counter:
    """Number words the written side already holds (ஒரு நாளைக்கு, முதல் பகுதி), read the same way."""
    text = re.sub(r"\d[\d,.]*\s*(?:ஆயிர|இலட்ச|லட்ச|கோடி)\S*", " ", row["input"])  # a scale word written on a figure
    return spoken_values(re.sub(r"[0-9½¼¾]", " ", text))


# Classes whose figures read attributively before a noun (ஒரு, -ொரு); dates, years, times and digit strings do not.
ATTRIBUTIVE_CLASSES = {"cardinal", "rupee", "dollar", "currency", "percent", "unit", "range", "fraction", "slash",
                       "cricket", "hyphen", "latin", "score", "multi"}


NOT_A_COUNT_NOUN = ("ஆண்டு", "மற்றும்", "வசன", "பை")
PARTICIPLE = ("ான", "ிய", "ந்த", "த்த", "ட்ட", "ற்ற", "ும்")
YEAR_CLASSES = {"range", "slash", "latin"}
YEAR_NOUNS = ("தொடக்க", "கால", "இறுதி", "நிதியாண்டு", "நிதியாண்டி", "கல்வியாண்டு", "கல்வியாண்டி", "பருவ", "மத்தி",
              "நடுப்பகுதி", "வணிக ஆண்டு")  # classes whose figures may be years, which are never attributive


def _number_word(tok: str) -> bool:
    return (presplit(tok) in numwords.lexicon_v6() or roundtrip._split_token(tok, None) != [tok]
            or tok in roundtrip.FRACTION_WORD)


def plain_one_before_noun(row: dict) -> str | None:
    """`…ஒன்று <noun>` where the house style says `…ஒரு <noun>`: a count standing before a noun. Not a count: a
    decimal digit (புள்ளி ஒன்று), a year, a date (செப்டம்பர் பதினொன்று), the second of two numbers read side by side
    (an address, a pad, a train pair, a score's ஒன்றுக்கு ஒன்று), a route label (-நாற்பத்தொன்று), ரூபாய் 31."""
    if row["class"] not in ATTRIBUTIVE_CLASSES:
        return None
    toks = row["output"].split()
    for i, tok in enumerate(toks[:-1]):
        if not (tok == "ஒன்று" or tok.endswith("ொன்று")) or tok not in numwords.lexicon_v6():
            continue
        nxt = toks[i + 1].strip(",.;:!?()")
        if not nxt or not "\u0b80" <= nxt[0] <= "\u0bff" or nxt.startswith(g.FUNCTION_WORDS + NOT_A_COUNT_NOUN):
            continue
        if _number_word(nxt) or nxt.endswith(PARTICIPLE):
            continue
        start = i
        while start > 0 and not toks[start - 1].endswith(",") and _number_word(toks[start - 1]):
            start -= 1
        words, before = toks[start:i + 1], toks[start - 1] if start > 0 else ""
        if "புள்ளி" in words or before == "புள்ளி" or before.startswith(tuple(g.MONTHS) + ("ரூபாய்", "டாலர்")):
            continue
        if len(words) > 1 and (words[-2].endswith("க்கு") or sum(spoken_values(" ".join(words)).values()) > 1):
            continue  # a score (ஒன்றுக்கு ஒன்று) or two numbers side by side (an address, a pad, digits)
        if before == "முதல்" and (row["class"] == "slash" or ":" in row["input"]):
            continue  # a season's short year (80/81 -> எண்பது முதல் எண்பத்தொன்று) or a verse span: labels, not counts
        if row["class"] == "slash" and before.endswith(","):
            continue  # the last term of a ratio read as a list (17:15:11)
        if row["class"] in YEAR_CLASSES and nxt.startswith(YEAR_NOUNS):
            continue  # 951 தொடக்கத்தில், 1810-11 காலத்தில்: a year, not a count
        if before.startswith(("-", "–")) or words[0].startswith(("-", "–")) or (row["class"] in YEAR_CLASSES and words[0].startswith(("ஆயிரத்து", "இரண்டாயிரத்து"))):
            continue
        return f"plain ஒன்று before {nxt}"
    return None


def check(row: dict) -> str | None:
    gold = row["output"]
    if LEFTOVER.search(gold) and not row["class"] in ("nochange",):
        return "leftover"
    if (err := plain_one_before_noun(row)):
        return err
    want = collections.Counter(format(Decimal(v).normalize(), "f") for v in row["nums"]) + carrier_values(row)
    got = spoken_values(gold)
    return None if got == want else f"values got={dict(got)} want={dict(want)}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, default=100000)
    ap.add_argument("--templates", default="data/templates.jsonl")
    ap.add_argument("--seed", type=int, default=123)
    ap.add_argument("--show", type=int, default=30)
    ap.add_argument("--hand", action="store_true", help="draw the hand templates instead of the LLM ones")
    args = ap.parse_args()
    pools, _, _ = build_sets.load_pools(args.templates, random.Random(7))
    if args.hand:
        pools = g.TEMPLATES
    rng = random.Random(args.seed)
    if args.hand:
        keys = [c for c in pools if c in g.FIGURE_CLASSES and c != "multi"]
    else:  # every training draw kind: classes, class:variant, noise, paren, spaced
        keys = [k for k in build_sets.TRAIN_MIX if k not in ("wiki", "wiki_latin", "contrast")]
    bad, vfail = collections.Counter(), collections.Counter()
    shown = vshown = 0
    for i in range(args.n):
        cls = keys[i % len(keys)]
        row = g.to_row(build_sets.draw(rng, cls, pools), i, args.seed)
        if not verifier.verify(row["input"], row["output"]).ok:  # the scorer's verifier, an extra gate
            vfail[cls] += 1
            if vshown < args.show:
                vshown += 1
                print(f"[verifier {cls}] {row['input']}\n   => {row['output']}")
        err = check(row)
        if err:
            bad[cls] += 1
            if shown < args.show:
                shown += 1
                print(f"[{cls}] {row['input']}\n   => {row['output']}\n   {err}")
    for i in range(args.n // 20):
        for item in g.make_contrast(rng, pools):
            err = check(g.to_row(item, i, args.seed))
            if err:
                bad["contrast"] += 1
                if shown < args.show:
                    shown += 1
                    print(f"[contrast] {item.written}\n   => {item.spoken}\n   {err}")
    print(f"rows {args.n} + contrast pairs {args.n // 20}; bad {sum(bad.values())} {dict(bad)}")
    print(f"verifier flags {sum(vfail.values())} {dict(vfail)}")


if __name__ == "__main__":
    main()
