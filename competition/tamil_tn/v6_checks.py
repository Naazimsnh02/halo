"""v6 data checks: label determinism, dev-set coverage, train/eval overlap, real-set leakage, family samples.

    python v6_checks.py audit      # 2,000 generated rows: every output token explained by the input + conventions
    python v6_checks.py coverage   # data/coverage_v6.md: dev-set patterns (wild, wild3, wild4) and their train counts
    python v6_checks.py overlap    # train/eval input overlap and dev-set sentences in train
    python v6_checks.py samples    # data/samples_v6.md: 5 generated rows per v6 family
    python v6_checks.py names      # name against range: decidable from the carrier in train.jsonl and contrast pairs
"""

from __future__ import annotations

import collections
import json
import random
import re
import sys

import build_sets
import generator as g
import numwords
import roundtrip

roundtrip.lexicon = numwords.lexicon_v6
TEMPLATES = sys.argv[2] if len(sys.argv) > 2 else "data/templates.jsonl"
FRESH_SETS = ("data/fresh_dev.jsonl", "data/fresh_test.jsonl")
DEV_SETS = ["data/wild.jsonl", "data/wild3.jsonl", "data/wild4.jsonl"]  # development data only
TOKEN = re.compile(r"[\u0b80-\u0bff\u200c\u200d]+|[A-Za-z]+|\d+|\S")

# A word the reading adds, and the written trigger that licenses it (C3-C11 in style_guide.CONVENTIONS).
TRIGGERS = [
    (("ரூபாய்", "ரூபா"), r"₹|ரூ\.?|Rs|ரூபா"), (("பைசா",), r"\d\.\d\d"),
    (("டாலர்", "டொலர்"), r"\$|டாலர|டொலர"), (("அமெரிக்க",), r"US|யுஎஸ்|அமெரிக்க"), (("யூரோ",), r"€|யூரோ"),
    (("பவுண்ட்", "பவுண"), r"£|பவுண"), (("யென்",), r"¥|யென்"), (("ஆஸ்திரேலிய",), r"A\$"), (("கனடா",), r"C\$|கனடா"),
    (("சிங்கப்பூர்",), r"S\$|சிங்கப்பூர்"), (("ஹாங்காங்",), r"HK\$"), (("நியூசிலாந்து",), r"NZ\$"),
    (("சதவீத",), r"%|சதவீத"), (("தேதி",), r"\d[/.-]\d|தேதி"), (("பிளஸ்",), r"\+|±"), (("மைனஸ்",), r"[-−±]\s?\d"),
    (("டிகிரி",), r"°|℃|℉|டிகிரி"), (("செல்சியஸ்",), r"°\s?C|°\s?செ|℃|செல்சியஸ்"), (("ஃபாரன்ஹீட்",), r"°\s?F|℉"),
    (("முதல்",), r"\d\s?[-–/]\s?\d|\d\s?[-–]\s?[\u0b80-\u0bff]+ \d|முதல்|\d:\d+-\d"), (("பை",), r"\d\s?[x×X]\s?\d|பை"),
    (("ரன்களுக்கு", "ஓட்டங்களுக்கு"), r"\d[/-]\d"), (("விக்கெட்",), r"\d[/-]\d|விக்கெட்"),
    (("செப்டம்பர்",), r"9/11|செப்டம்பர்|\d[/.-]0?9[/.-]\d"), (("மற்றும்",), r"மற்றும்"),
]
UNIT_WORDS = {w for u, (_, _, words, _) in g.UNIT_TABLE.items() for w in (*u.split(), *[x for w in words for x in w.split()])}
UNIT_ABBR = {u: [re.escape(a) for a in abbr] for u, (_, abbr, _, _) in g.UNIT_TABLE.items()}


def tokens(text: str) -> list[str]:
    return TOKEN.findall(text)


def is_number_word(tok: str, nxt: str | None) -> bool:
    lex = numwords.lexicon_v6()
    if tok.startswith(("அரை", "கால", "முக்கால")):
        return True
    if (m := re.match(r"(.+?)(?:ரை|ே)", tok)) and roundtrip._bare_number(m[1] + "ு"):
        return True  # எட்டரையாக, மூன்றே
    if re.search(r"[கசதப]்$", tok) and len(tok) > 3 and is_number_word(tok[:-2], None):
        return True  # நான்காகக் கொண்ட: the doubled consonant before a hard sound
    parts = roundtrip._split_token(tok, nxt)
    return any(p in lex or p in roundtrip.FRACTION_MARK for p in parts) or tok in ("பூஜ்ஜியம்",) or \
        bool(roundtrip.PLURAL.match(tok) and roundtrip._bare_number(roundtrip.PLURAL.match(tok)[1]))


def same_word(tok: str, base: str) -> bool:
    """tok is base, or base with a case ending (டாலருக்கு for டாலர், மில்லியனாக for மில்லியன்)."""
    stem = base[:-1] if base.endswith("்") else base
    return len(stem) >= 2 and (tok.startswith(stem) or base.startswith(tok[:-1] if tok.endswith("்") else tok))


def triggered(tok: str, written: str) -> bool:
    for words, pattern in TRIGGERS:
        if any(same_word(tok, w) for w in words) and re.search(pattern, written):
            return True
    if any(tok.startswith(m) for m in g.MONTHS):
        return bool(re.search(r"\d{1,2}[/.-]\d{1,2}[/.-]\d", written))
    for unit, abbrs in UNIT_ABBR.items():
        if any(same_word(tok, w) for w in unit.split()) and abbrs and re.search("|".join(abbrs), written):
            return True
    return False


def unexplained(written: str, spoken: str) -> list[str]:
    """Output tokens neither copied from the input, a number word, nor added by a convention the input triggers."""
    src = collections.Counter(tokens(written))
    out = tokens(spoken)
    bad = []
    for i, tok in enumerate(out):
        stem_ok = any(len(s) >= 3 and same_word(tok, s) or len(tok) >= 3 and same_word(s, tok)
                      for s in src if not s.isdigit())
        if tok in src or stem_ok or is_number_word(tok, out[i + 1] if i + 1 < len(out) else None):
            continue
        if tok in (",", "-", ".", "/") or triggered(tok, written):
            continue
        bad.append(tok)
    return bad


def audit(n: int = 2000) -> None:
    pools, _, _ = build_sets.load_pools(TEMPLATES, random.Random(7))
    rng = random.Random(77)
    mix = [c for c in build_sets.TRAIN_MIX if c not in build_sets.NOT_A_CLASS and pools.get(c)]
    bad, examples, by_input = collections.Counter(), [], collections.defaultdict(set)
    month_noise = 0
    rows = []
    for i in range(n):
        cls = mix[i % len(mix)]
        rows.append(g.generate(rng, cls, pools))
    for _ in range(n // 20):
        rows += g.make_contrast(rng, pools)
    for it in rows:
        by_input[it.written].add(it.spoken)
        miss = unexplained(it.written, it.spoken)
        if re.search(r"\d{1,2}[/.-]\d{1,2}[/.-]\d{4}", it.written):
            month_noise += any(v in it.spoken for vs in g.MONTH_SPELLINGS.values() for v in vs)
        if miss:
            bad[it.cls] += 1
            if len(examples) < 25:
                examples.append((it.cls, it.written, it.spoken, miss))
    conflicts = sum(len(v) > 1 for v in by_input.values())
    for e in examples:
        print(e)
    print(f"rows {len(rows)}; rows with an unexplained token {sum(bad.values())} {dict(bad)}; "
          f"same input -> different output {conflicts}; variant month in a numeric date {month_noise}")


# ------------------------------------------------------------------------------------------------- coverage
SUFFIX_FORMS = sorted({f.strip(" -") for forms in g.WRITTEN_SUFFIX.values() for f in forms} |
                      {"ஆம்", "ம்", "வது", "ஆவது", "களில்", "களின்", "கள்", "களிலும்", "த்தை", "த்துக்கு", "த்திற்கு",
                       "த்தால்", "மாக", "த்தில்", "மான", "த்திற்கும்", "ஆம்"}, key=len, reverse=True)
CURRENCY = [("US$", r"US\s?\$"), ("யுஎஸ்$", r"யுஎஸ்\s?\$"), ("A$", r"A\$"), ("C$", r"(?<![A-Z])C\$"), ("S$", r"(?<![A-Z])S\$"),
            ("HK$", r"HK\$"), ("NZ$", r"NZ\$"), ("$", r"(?<![A-Z])\$\s?\d"), ("₹", r"₹"), ("ரூ.", r"ரூ\.\s?\d"),
            ("Rs", r"Rs\.?\s?\d"), ("€", r"€"), ("£", r"£"), ("¥", r"¥"), ("ரூபாய் N", r"ரூபாய்\s\d"),
            ("N ரூபாய்", r"\d\sரூபா"), ("N டாலர்/டொலர்", r"\d\s(?:அமெரிக்க\s)?(?:டாலர|டொலர)"), ("N யூரோ", r"\d\sயூரோ"),
            ("N பவுண்", r"\d\sபவுண"), ("% word", r"\d\s?(?:விழுக்காடு|சதவீத|சதவிகித)")]
FIG = re.compile(r"\d+(?:[.,:/–\-]\d+)*")


def features(text: str) -> collections.Counter:
    f = collections.Counter()
    for m in re.finditer(r"(\d)(\s?-?\s?)([\u0b80-\u0bff]+)", text):  # a word on a figure: suffix or next word
        gap, word = m.group(2), m.group(3)
        suf = next((s for s in SUFFIX_FORMS if word.startswith(s)), None)
        if suf and (gap == "" or gap.strip() == "-" or word == suf):
            f[f"suffix {('glued' if gap == '' else 'hyphen' if '-' in gap else 'apart')} {suf}"] += 1
    for unit, (_, abbr, words, _) in g.UNIT_TABLE.items():
        for form in (*abbr, *words):
            pat = r"\d\s?" + re.escape(form) + (r"(?![A-Za-z])" if form.isascii() else r"")
            if re.search(pat, text):
                f[f"unit {form}"] += 1
    for name, pat in CURRENCY:
        if re.search(pat, text):
            f[f"currency {name}"] += 1
    for m in FIG.finditer(text):
        shape = re.sub(r"\d+", "N", m.group(0))
        if shape != "N":
            f[f"separator {shape}"] += 1
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9.\-]*", text):
        tok = m.group(0)
        kind = ("code" if re.search(r"\d", tok) else "dotted" if "." in tok.strip(".") else "hyphen" if "-" in tok
                else "word")
        glued = text[m.end():m.end() + 1]
        f[f"latin {kind}{' +tamil' if glued and '\u0b80' <= glued <= '\u0bff' else ''}"] += 1
    return f


def coverage() -> None:
    dev = collections.Counter()
    for path in DEV_SETS:
        for line in open(path, encoding="utf-8"):
            dev.update(features(json.loads(line)["input"]))
    train = collections.Counter()
    for line in open("data/train.jsonl", encoding="utf-8"):
        train.update(features(json.loads(line)["messages"][1]["content"]))
    unseen = [k for k in dev if not train[k]]
    lines = ["# v6 coverage: dev-set patterns and their count in data/train.jsonl", "",
             "Dev sets: " + ", ".join(DEV_SETS) + " (development data; no held-out set was opened).", "",
             f"Patterns in the dev sets: {len(dev)}; unseen in train: {len(unseen)}.", "",
             "| pattern | dev count | train count |", "|---|---:|---:|"]
    for k in sorted(dev, key=lambda k: (k.split()[0], -dev[k])):
        lines.append(f"| `{k}` | {dev[k]} | {train[k]}{' **unseen**' if not train[k] else ''} |")
    open("data/coverage_v6.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"dev patterns {len(dev)}, unseen {len(unseen)}: {unseen}")


def overlap() -> None:
    train = [json.loads(line)["messages"][1]["content"] for line in open("data/train.jsonl", encoding="utf-8")]
    evals = [json.loads(line) for line in open("data/eval.jsonl", encoding="utf-8")]
    eval_inputs = {r["input"] for r in evals}
    eval_sents = {s for r in evals for s in re.split(r"(?<=[.!?])\s+", r["input"]) if len(s) > 20}
    train_sents = {s for t in train for s in re.split(r"(?<=[.!?])\s+", t) if len(s) > 20}
    dev_sents = {s for path in DEV_SETS for line in open(path, encoding="utf-8")
                 for s in re.split(r"(?<=[.!?])\s+", json.loads(line)["input"]) if len(s) > 20}
    # The fresh real sets (held out): counted only, never printed or read for anything else.
    fresh = {path: {s for line in open(path, encoding="utf-8")
                    for s in re.split(r"(?<=[.!?])\s+", json.loads(line)["input"]) if len(s) > 20}
             for path in FRESH_SETS}
    fresh_inputs = {json.loads(line)["input"] for path in FRESH_SETS for line in open(path, encoding="utf-8")}
    print(f"train rows {len(train)}, eval rows {len(evals)}; exact input overlap {sum(t in eval_inputs for t in train)}; "
          f"sentence overlap {len(train_sents & eval_sents)}; dev-set sentences in train {len(train_sents & dev_sents)}; "
          + "; ".join(f"{path} sentences in train {len(train_sents & ss)}, in eval {len(eval_sents & ss)}"
                      for path, ss in fresh.items())
          + f"; fresh inputs equal to a train input {sum(t in fresh_inputs for t in train)}")


SPAN = re.compile(r"\d+[-–]\d+")
PAIR = re.compile(r"(?<![A-Za-z0-9/.:,-])(\d{1,2})-(\d{1,2})(?![A-Za-z0-9/.:]|[,-]\d)")


def names() -> None:
    """Name against range (C9) must be decidable from the carrier: in every training row with a short a-b, the
    hyphen-kept reading appears exactly when a naming cue (generator.NAME_CUE) follows the figure."""
    pools, _, _ = build_sets.load_pools(TEMPLATES, random.Random(7))
    kept = pools.get("hyphen", [])
    name_t = [t for t, tag in kept if g.unit_hint.get(t) == "name"]
    bad_t = [t for t in name_t if not g.NAME_CUE.search(t)]
    counts = collections.Counter()
    for line in open("data/train.jsonl", encoding="utf-8"):
        m = json.loads(line)["messages"]
        ins, outs = re.split(r"(?<=[.!?]) ", m[1]["content"]), re.split(r"(?<=[.!?]) ", m[2]["content"])
        if len(ins) != len(outs):  # a decimal or an abbreviation split one side only: judge the whole row
            ins, outs = [m[1]["content"]], [m[2]["content"]]
        for sent_in, sent_out in zip(ins, outs):
            for f in PAIR.finditer(sent_in):
                cue = bool(g.NAME_CUE.search(sent_in[:f.start()] + "{X}" + sent_in[f.end():]))
                a, b = (numwords.to_words(int(x)) for x in f.groups())
                name_read = f"{a}-" in sent_out and re.search(re.escape(a) + r"-[\u0b80-\u0bff]", sent_out)
                counts[("cue" if cue else "no cue", "name reading" if name_read else "other reading")] += 1
    wrong = counts[("cue", "other reading")] + counts[("no cue", "name reading")]
    rng = random.Random(5)
    pair_bad = pairs = score_pairs = score_bad = 0
    for _ in range(3000):
        try:
            items = g.make_contrast(rng, pools)
        except ValueError:
            continue
        kinds = {items[0].cls, items[1].cls}
        if kinds == {"score", "range"}:  # score against range: the score carrier has a result word, the range none
            sc, rg = (items[0], items[1]) if items[0].cls == "score" else (items[1], items[0])
            fs, fr = SPAN.search(sc.written), SPAN.search(rg.written)
            ts = sc.written[:fs.start()] + "{X}" + sc.written[fs.end():]
            tr = rg.written[:fr.start()] + "{X}" + rg.written[fr.end():]
            score_pairs += 1
            score_bad += not g.SCORE_CUE.search(ts) or bool(g.SCORE_CUE.search(tr))
        if items[0].cls == "hyphen" and items[1].cls == "range":
            pairs += 1
            fig = PAIR.search(items[0].written)
            t0 = items[0].written[:fig.start()] + "{X}" + items[0].written[fig.end():]
            fig1 = PAIR.search(items[1].written)
            t1 = items[1].written[:fig1.start()] + "{X}" + items[1].written[fig1.end():]
            pair_bad += not g.NAME_CUE.search(t0) or bool(g.NAME_CUE.search(t1))
    print(f"name templates in the training pool {len(name_t)} (without a cue {len(bad_t)}); short a-b figures in "
          f"train.jsonl {dict(counts)}; undecidable {wrong}; name/range contrast pairs drawn {pairs}, undecidable {pair_bad}; "
          f"score/range contrast pairs drawn {score_pairs}, undecidable {score_bad}")


V6_FAMILIES = ["latin", "latincode", "currency", "slash", "hyphen", "cricket", "contrast", "score", "time", "unit",
               "range", "wiki_latin"]


def samples() -> None:
    pools, _, _ = build_sets.load_pools(TEMPLATES, random.Random(7))
    wiki = build_sets.load_wiki(build_sets.WIKI_IDENTITY)
    rng = random.Random(2026)
    out = ["# v6 samples: five generated rows per new or changed family", ""]
    for fam in V6_FAMILIES:
        out += [f"## {fam}", ""]
        rows = []
        while len(rows) < 5:
            rows += build_sets.build_rows(rng, fam, pools, wiki, len(rows), 2026)
        for r in rows[:6 if fam == "contrast" else 5]:
            out += [f"- in: {r['input']}", f"  - out: {r['output']}"]
            if r["accept"]:
                out.append(f"  - also accepted: {r['accept'][0]}")
        out.append("")
    open("data/samples_v6.md", "w", encoding="utf-8").write("\n".join(out))
    print("wrote data/samples_v6.md")


if __name__ == "__main__":
    {"audit": audit, "coverage": coverage, "overlap": overlap, "samples": samples, "names": names}[sys.argv[1]]()
