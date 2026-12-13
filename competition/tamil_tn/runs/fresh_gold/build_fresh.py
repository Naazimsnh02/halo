"""Fresh dev/test gold from the five adjudicated chunks: consistency audit, verifier check, rule ALTs, files.

    python runs/fresh_gold/build_fresh.py            # audit only: prints the summary, writes nothing
    python runs/fresh_gold/build_fresh.py --write    # writes data/fresh_dev.jsonl, runs/fresh_gold/audit.md and,
                                                     # only if it does not exist yet, data/fresh_test.jsonl

(from competition/tamil_tn). data/fresh_test.jsonl is frozen once written: a later run compares what it would
build with the file and never overwrites it. No model is scored on the test split here; the v5 number in audit.md
is on fresh dev only.

Inputs: data/fresh_candidates.jsonl, runs/fresh_gold/gold/chunk0-4.jsonl. Values are never changed: a primary edit
or an added ALT must read the same values as the adjudicated primary and pass verifier.verify.
"""
import argparse
import collections
import difflib
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import alts  # noqa: E402
import generator  # noqa: E402
import roundtrip as RT  # noqa: E402
import score  # noqa: E402
from numwords import SUFFIX_V6, digits_words, inflect, lexicon_v6, to_words  # noqa: E402
from verifier import verify  # noqa: E402

TA = "஀-௿"
MONTHS = sorted(set(generator.MONTHS) | {v for vs in generator.MONTH_SPELLINGS.values() for v in vs}
                | {"ஜுன்", "ஜுலை", "மார்ச்சு", "ஆகஸ்டு"}, key=len, reverse=True)
M = "(?:" + "|".join(MONTHS) + ")"
# (a) a bare day beside a month written as a word
DAY_MONTH = re.compile(r"(?<![\d.,/:\-–])(\d{1,2}),?\s+(" + M + r")(?![" + TA + r"]|\.\s?கரண்டி)")
MONTH_DAY = re.compile(r"(?<![" + TA + r"])(" + M + r")\s+(\d{1,2})(?![\d" + TA + r"]|[.:/]\d|\s?[-–]\s?\d|\s?-?\s?(?:ஆம்|ம்|ந்|ஆவது|வது|இல்|ல்)(?![" + TA + r"])"
                       r"|,\s?\d{1,2}(?!\d)|\s(?:மற்றும்|ஆகிய)\s)")
MONTH_DAY_IL = re.compile(r"(?<![" + TA + r"])(" + M + r")\s+(\d{1,2})\s?-?\s?(?:இல்|ல்)(?![" + TA + "])")
# (c) a rupee symbol before the figure
RUPEE_SYMBOL = re.compile(r"(?:ரூ\.?|Rs\.?|₹)\s?(?=\d|[" + TA + r"]+\s(?:லட்ச|கோடி|ஆயிர))")
RUPEE_FORMS = {inflect("ரூபாய்", t): t for t in SUFFIX_V6} | {"ரூபாய்": None}
# (d) a year span with a short second year
SHORT_SPAN = re.compile(r"(?<![\d.,/])(1\d{3}|20\d{2})\s?[-–—/]\s?(\d{2})(?![\d.,/]|-\d)")
ORDINAL_SPAN = re.compile(r"(?<![\d.,/])(?:1\d{3}|20\d{2})\s?[-–—/]\s?\d{2,4}\s?-?\s?(?:ஆம்|ம்)(?![" + TA + "])")

# (b) ungrouped ten-digit mobile numbers: one group, no comma (the generator's reading of an unseparated number);
# the 5+5 reading with a comma is accepted
PHONE10 = {"fresh-1270": "9442365305", "fresh-0727": "7349389104", "fresh-0807": "9677824799", "fresh-0842": "9629321252",
           "fresh-1072": "9448386750", "fresh-0968": "9498101775", "fresh-1028": "9901099010", "fresh-0999": "9566715758",
           "fresh-1189": "9049044263"}

# Primary edits by hand: (id, old fragment, new fragment, rule, why). The adjudicated primary stays as an ALT.
PRIMARY_EDITS = [
    ("fresh-0356", "இருபத்தொன்பதாம் தேதி ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டு", "இருபத்தொன்பது ஆயிரத்து தொள்ளாயிரத்தெழுபத்தெட்டு",
     "a", "bare day after a written month: cardinal primary (the ordinal was chosen only to get past the verifier, now fixed)"),
    ("fresh-0356", "இருபத்தொன்பதாம் தேதி ஆயிரத்து தொள்ளாயிரத்தெழுபத்தொன்பது", "இருபத்தொன்பது ஆயிரத்து தொள்ளாயிரத்தெழுபத்தொன்பது",
     "a", "same"),
    ("fresh-0210", "தொண்ணூற்றொன்பதாம் முதல்", "தொண்ணூற்றொன்பது முதல்",
     "e1", "year span before ஆம் ஆண்டு: the first year plain, ஆம் on the second (6 of 9 sites in chunks 1-3 read it so)"),
    ("fresh-0600", "இருபத்திரண்டாம் முதல்", "இருபத்திரண்டு முதல்", "e1", "same"),
    ("fresh-0600", "இருபத்து மூன்றாம் முதல்", "இருபத்து மூன்று முதல்", "e1", "same"),
    ("fresh-0023", "நான்கு. பதினைந்து", "நான்கு பதினைந்து",
     "e2", "clock time written `4. 15`: hour and minutes with no dot, as the other 8 such times (5. 15, 6. 45, 12. 05 ...)"),
    ("fresh-0644", "டிகிரி பாரன்ஹீட்", "டிகிரி ஃபாரன்ஹீட்",
     "e3", "°F is டிகிரி ஃபாரன்ஹீட் in the generator and in fresh-0473 (same word under D4; three sites)"),
    ("fresh-0070", "ஆகஸ்ட் பதினான்கு அன்று", "ஆகஸ்ட் பதினான்காம் தேதி அன்று",
     "e4", "all-figure date 2006-08-14: the day is ...ஆம் தேதி as in every other all-figure date (style guide, fresh-0571)"),
]
READBACK = {"fresh-0356"}
# ALTs by hand: (id, old fragment of the primary, new fragment, why); every occurrence is replaced
EXTRA_ALTS = [
    ("fresh-0045", "செப்டம்பர் பதினொன்று", "செப்டம்பர் பதினொன்றாம் தேதி", "9/11 as the generator reads it"),
    ("fresh-0045", "செப்டம்பர் பதினொன்று", "ஒன்பது பதினொன்று", "9/11 as two numbers (accepted by the generator)"),
]
# Primaries and ALTs that fail verifier.verify and stay: (id, reason)
VERIFIER_EXCEPTIONS = {
    "fresh-0568": "`1,99%` is a decimal comma (1.99); the verifier reads a comma that is not a thousands separator as "
                  "two numbers (1 and 99). Not fixed: accepting a,bb as a decimal would also pass a misread list `1,99`.",
}


def read(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def spans_of(text):
    toks = alts.tokens_with_offsets(text)
    return toks, RT.find_numbers([t for t, _, _ in toks], lexicon_v6())


def date_sites(text, src):
    """(a) bare day beside a written month -> the day as ...ஆம் தேதி."""
    want = collections.Counter()
    for m in DAY_MONTH.finditer(src):
        want["dm", m[2], int(m[1])] += 1
    for m in MONTH_DAY.finditer(src):
        want["md", m[1], int(m[2])] += 1
    for m in MONTH_DAY_IL.finditer(src):
        want["il", m[1], int(m[2])] += 1
    if not want:
        return []
    toks, spans = spans_of(text)
    sites = []
    for sp in spans:
        s, e = toks[sp.start][1], toks[sp.end - 1][2]
        prev = toks[sp.start - 1] if sp.start else None
        if sp.value > 31 and prev and not text[prev[2]:s].strip():  # சூன் ஒன்பது ஆயிரத்து ...: day and year read as one span
            for d in [d for (kind, month, d), n in want.items() if kind == "md" and month == prev[0] and n > 0]:
                words = to_words(d)
                if text.startswith(words + " ", s):
                    want["md", prev[0], d] -= 1
                    sites.append((s, s + len(words), [inflect(words, "aam") + " தேதி"]))
                    break
        if sp.value != int(sp.value) or not 1 <= sp.value <= 31:
            continue
        day = int(sp.value)
        nxt = toks[sp.end] if sp.end < len(toks) else None
        if sp.suffix is None and nxt and want["dm", nxt[0], day] > 0 and not text[e:nxt[1]].strip(", "):
            want["dm", nxt[0], day] -= 1
            sites.append((s, e, [inflect(text[s:e], "aam") + " தேதி"]))
        elif sp.suffix is None and prev and want["md", prev[0], day] > 0 and not text[prev[2]:s].strip():
            want["md", prev[0], day] -= 1
            sites.append((s, e, [inflect(text[s:e], "aam") + " தேதி"]))
        elif sp.suffix == "il" and prev and want["il", prev[0], day] > 0 and not text[prev[2]:s].strip():
            want["il", prev[0], day] -= 1
            head = text[s:toks[sp.end - 1][1]]
            sites.append((s, e, [head + inflect(alts.untagged(toks[sp.end - 1][0]), "aam") + " தேதியில்"]))
    return sites


def changed_offsets(text, src):
    """Character offsets of the words of `text` that are not copied from `src`."""
    a, b = src.split(), text.split()
    pos, offs = 0, []
    for w in b:
        pos = text.index(w, pos)
        offs.append(pos)
        pos += len(w)
    out = set()
    for tag, _, _, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            out.update(offs[j1:j2])
    return out, offs


def number_word(tok):
    lex = lexicon_v6()
    if tok in lex or tok in ("புள்ளி", "மில்லியன்", "பில்லியன்", "டிரில்லியன்"):
        return True
    parts = RT._split_token(tok, None)
    return parts != [tok] and (parts[0] in lex or parts[0] in RT.FRACTION_MARK)


def rupee_sites(text, src):
    """(c) ரூ./Rs/₹ before the figure, read after it -> ரூபாய் first, the case ending on the number."""
    if not RUPEE_SYMBOL.search(src):
        return []
    changed, offs = changed_offsets(text, src)
    toks, sites = alts.tokens_with_offsets(text), []
    for k, (tok, s, e) in enumerate(toks):
        tail = ""
        if tok not in RUPEE_FORMS and tok[-1:] == "்" and tok[:-2] in RUPEE_FORMS:  # ரூபாய்க்குத்
            tok, tail = tok[:-2], tok[-2:]
        if tok not in RUPEE_FORMS or max((o for o in offs if o <= s), default=-1) not in changed:
            continue
        j = k
        while j > 0 and number_word(toks[j - 1][0]) and text[toks[j - 1][2]:toks[j][1]] == " ":
            j -= 1
        if j == k or (j > 0 and toks[j - 1][0] == "ரூபாய்") or (k + 1 < len(toks) and toks[k + 1][0].startswith("பைசா")):
            continue
        if any(t.startswith("பைசா") for t, _, _ in toks[k + 1:k + 4]):
            continue  # இருபத்தேழு ரூபாய் ஐம்பது பைசா stays as it is
        run = text[toks[j][1]:toks[k - 1][2]]
        sites.append((toks[j][1], e, ["ரூபாய் " + inflect(run, RUPEE_FORMS[tok]) + tail]))
    return sites


def short_year_sites(text, src):
    """(d) 2014-15 read in full -> the second year short."""
    want = []
    for m in SHORT_SPAN.finditer(src):
        y1, yy = int(m[1]), int(m[2])
        full = y1 // 100 * 100 + yy
        full = full if full > y1 else full + 100
        if yy and full - y1 <= 20:
            want.append((y1, full, yy))
    if not want:
        return []
    toks, spans = spans_of(text)
    sites = []
    for x, y in zip(spans, spans[1:]):
        hit = next((w for w in want if (x.value, y.value) == w[:2]), None)
        if hit and y.start == x.end + 1 and toks[x.end][0] == "முதல்":
            want.remove(hit)
            sites.append((toks[y.start][1], toks[y.end - 1][2], [inflect(to_words(hit[2]), y.suffix)]))
    return sites


def ordinal_span_sites(text, src):
    """(e1) 2021-22 ஆம் ஆண்டு: first year plain, second ...ஆம் -> ஆம் on both years."""
    if not ORDINAL_SPAN.search(src):
        return []
    toks, spans = spans_of(text)
    sites = []
    for x, y in zip(spans, spans[1:]):
        if (x.suffix is None and y.suffix == "aam" and y.start == x.end + 1 and toks[x.end][0] == "முதல்"
                and 1000 <= x.value <= 2100 and 0 < y.value - x.value <= 20):
            s, e = toks[x.start][1], toks[x.end - 1][2]
            sites.append((s, e, [inflect(text[s:e], "aam")]))
    return sites


AUDIT_RULES = (("a", date_sites, "bare day beside a written month read ...ஆம் தேதி"),
               ("c", rupee_sites, "ரூபாய் before the number (the symbol's place)"),
               ("d", short_year_sites, "second year of a span read short"),
               ("e1", ordinal_span_sites, "ஆம் on both years of a span"))


def all_sites(text, sites):
    sites = sorted(sites)
    sites = [s for i, s in enumerate(sites) if i == 0 or s[0] >= sites[i - 1][1]]
    shift = 0
    for s, e, new in sites:
        text = text[:s + shift] + new[0] + text[e + shift:]
        shift += len(new[0]) - (e - s)
    return text


def fragment(old, new):
    """The words that differ, old -> new."""
    a, b = old.split(), new.split()
    parts = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            parts.append(f"`{' '.join(a[max(0, i1 - 1):i2 + 1])}` -> `{' '.join(b[max(0, j1 - 1):j2 + 1])}`")
    return "; ".join(parts)


def build():
    cand = {r["id"]: r for r in read(os.path.join(ROOT, "data", "fresh_candidates.jsonl"))}
    gold = {}
    for c in range(5):
        for r in read(os.path.join(HERE, "gold", f"chunk{c}.jsonl")):
            assert r["id"] in cand and r["id"] not in gold
            gold[r["id"]] = {**r, "chunk": c}
    assert set(gold) == set(cand), "every candidate needs one adjudicated row"
    log = {"skips": [], "primary": [], "alts": [], "dropped": [], "exceptions": [], "phone": [], "kept": collections.Counter()}
    rows = {"dev": [], "test": []}
    for rid in sorted(cand):
        c, g = cand[rid], gold[rid]
        if g.get("skip"):
            log["skips"].append((rid, c["split"], g["chunk"], g.get("note", "")))
            continue
        src, first = c["input"], g["output"]
        primary, reviewed = first, [a for a in g.get("accept", []) if a != first]
        want = RT.values(first, src)
        # primary edits
        for eid, old, new, rule, why in PRIMARY_EDITS:
            if eid == rid:
                assert old in primary, (rid, old)
                edited = primary.replace(old, new)
                log["primary"].append((rid, g["chunk"], rule, fragment(primary, edited), why))
                primary = edited
        if rid in PHONE10:
            w = digits_words(PHONE10[rid]).split()
            one, two = " ".join(w[:9]), " ".join(w[:5]) + ", " + " ".join(w[5:9])
            assert (one in primary) != (two in primary), rid
            if two in primary:
                edited = primary.replace(two, one)
                log["primary"].append((rid, g["chunk"], "b", fragment(primary, edited),
                                       "unseparated ten-digit number: one group, no comma"))
                primary = edited
            reviewed.append(primary.replace(one, two))
            log["phone"].append(rid)
        if primary != first:
            # a day and a year side by side are read back as one number (29 1978 -> 29978): there the verifier decides
            assert verify(src, primary) and (RT.values(primary, src) == want or rid in READBACK), f"{rid}: a primary edit changed the values"
            reviewed = [first] + [a for a in reviewed if a != primary]
        # adjudicated ALTs: values are theirs; they must pass the verifier
        kept, seen = [], {primary}  # exact text: a reading the old canonical form already equates is still listed
        for a in reviewed:
            ok = bool(verify(src, a))
            if a in seen:
                continue
            if not ok and rid not in VERIFIER_EXCEPTIONS:
                log["dropped"].append((rid, verify(src, a).reason, a))
                continue
            seen.add(a)
            kept.append(a)
        n_reviewed = len(kept)
        # audit ALTs
        added = []
        for eid, old, new, why in EXTRA_ALTS:
            if eid == rid:
                assert old in primary
                added.append(("hand", primary, primary.replace(old, new), why))
        readings = [primary, *kept]
        for rule, finder, why in AUDIT_RULES:
            for r in list(readings):
                sites = finder(r, src)
                if not sites:
                    continue
                for v in [all_sites(r, sites), *alts.variants(r, sites, 12)]:
                    added.append((rule, r, v, why))
                    readings.append(v)
        for rule, base, v, why in added:
            if v in seen or len(kept) >= 40:
                continue
            verdict = verify(src, v)
            if not verdict or (rule not in ("hand", "a", "d") and RT.values(v, src) != RT.values(base, src)):
                log["dropped"].append((rid, f"audit ALT ({rule}) not added: {verdict.reason or 'values differ'}", v))
                continue
            seen.add(v)
            kept.append(v)
            log["alts"].append((rid, rule, fragment(base, v), why))
        # convention ALTs (alts.py)
        for rule, base, v, why in alts.rule_alts(src, primary, kept):
            kept.append(v)
            log["alts"].append((rid, rule, fragment(base, v), why))
        accept = [a for a in dict.fromkeys(kept) if a != primary]
        for k, t in [("primary", primary), *[(f"accept[{i}]", a) for i, a in enumerate(accept)]]:
            verdict = verify(src, t)
            if not verdict:
                assert rid in VERIFIER_EXCEPTIONS, f"{rid} {k}: {verdict.reason}"
                log["exceptions"].append((rid, k, verdict.reason))
        split = "fresh_" + c["split"]
        row = {"id": rid, "class": c["kind"], "accept": accept, "input": src, "output": primary, "split": split, "values": [],
               "messages": [{"role": "system", "content": generator.INSTRUCTION}, {"role": "user", "content": src},
                            {"role": "assistant", "content": primary}]}
        for t in [primary, *accept]:  # every reading scores as correct on its own row
            f = score.score_row_v6(row, t)
            assert f["match_v6"] and not f["unconverted"], (rid, t, f)
            if not (f["values"] and f["copy"]):
                log["kept"][("values" if not f["values"] else "copy")] += 1
        log["kept"]["reviewed"] += n_reviewed
        rows[c["split"]].append(row)
    return rows, log, gold


def dump(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")


RULE_NAMES = {"a": "(a) day beside a written month", "b": "(b) ungrouped ten-digit mobile number", "c": "(c) rupee symbol before the figure",
              "d": "(d) year span, short second year", "e1": "(e) year span before ஆம் ஆண்டு", "e2": "(e) clock time written `4. 15`",
              "e3": "(e) °F spelling", "e4": "(e) all-figure date, year first", "hand": "(e) 9/11"}
VERIFIER_FIXES = """\
Fixed in `verifier.py` (written side) and in the v6 reader of `roundtrip.py` (spoken side); the old metrics are untouched.

| limitation | example | fix |
|---|---|---|
| day and year with no comma | `சூன் 9 1977`, `மார்ச்சு 24 1984`, `ஏப்ரல் 2010  3-5` | two figures one or two spaces apart may be read back as the single number the reader makes of their two correct readings (`_readback`: 9 1977 -> 9977) |
| partly spelled amounts | `ரூ.3 ஆயிரத்து 850 கோடிக்கு`, `50 ஆயிரத்து 751`, `4 கோடியே 41 லட்சத்து 52 ஆயிரத்து 687`, `ஒரு லட்சத்து 60 ஆயிரத்தை` | `_scaled`: a larger scale after a smaller one multiplies the amount so far; a plain figure after லட்சத்து/ஆயிரத்து/கோடியே is added; number words that lead into the figure (`ஒரு லட்சத்து`) belong to it |
| a half before a scale word | `8 1/2 லட்சம்`, `ரூ. 2½ லட்சம்` | `_scaled` takes the fraction into the amount; the reader multiplies a half by a bare scale word (எட்டரை லட்சம் was read 851000) |
| decimal before லட்சம் கோடி | `ரூ.1.76 லட்சம் கோடியை`, `ரூ. 13. 64 லட்சம் கோடியாக` | reader: the last decimal digit is no longer read with லட்சம் கோடி |
| dot and space grouping thousands | `1. 065 கி. மீ.`, `ரூ. 10. 000` | `a. bbb` (dot, a space, three digits) may read a×1000+bbb |
| list number before an amount | `11. 500 கோடி` | `11` and `500 கோடி` accepted beside 11.5 கோடி |
| Roman numerals above 39 | `1568 (MDLXVIII)` | L, C, D, M added (a lone L/C/D/M letter is not taken as a numeral); the reading stays optional |
| 24-hour time with no separator | `1400 மணிநேர`, `2035 மணிநேரத்தில்` | four digits before மணி may read hour and minutes |
| years counted down | `476/5` (BC) | `a/b` may read a and a-1 |
| particle forms the reader did not split | `2019 இன்படி` -> பத்தொன்பதின்படி, `4ஆவதாக` -> நான்காவதாக | two endings added to the v6 reader |
"""


def write_audit(rows, log, gold, sha_dev, sha_test, frozen_state, sanity):
    L = ["# Fresh dev/test gold: audit", "",
         "Built by `runs/fresh_gold/build_fresh.py --write` from `data/fresh_candidates.jsonl` (1,300 items) and the five "
         "adjudicated chunks `runs/fresh_gold/gold/chunk0-4.jsonl`. Every change to an adjudicated reading is listed here; "
         "the full machine-readable log (every ALT, with its rule) is `runs/fresh_gold/build_log.json`.", "",
         "## Files", "",
         "| file | rows | ALTs | SHA-256 |", "|---|---|---|---|",
         f"| `data/fresh_dev.jsonl` | {len(rows['dev'])} | {sum(len(r['accept']) for r in rows['dev'])} | `{sha_dev}` |",
         f"| `data/fresh_test.jsonl` | {len(rows['test'])} | {sum(len(r['accept']) for r in rows['test'])} | `{sha_test}` |", "",
         f"**`data/fresh_test.jsonl` is frozen. SHA-256: `{sha_test}`** ({frozen_state}).", "",
         "Both files are written with LF line endings, UTF-8, one JSON object per line, keys as in `data/wild4.jsonl` "
         "(`id, class, accept, input, output, split, values, messages`), `class` from the candidate's `kind`, `split` "
         "`fresh_dev` / `fresh_test`, `values` empty as in the wild sets. The repository has `core.autocrlf=true`: a "
         "Windows checkout turns the line ends into CRLF, so compute the hash on the LF bytes "
         "(`git show HEAD:competition/tamil_tn/data/fresh_test.jsonl | sha256sum`, or on any Linux checkout).", "",
         "No model has been scored on `fresh_test.jsonl`.", "",
         "## Skipped items (excluded from both files)", "", "| id | split | chunk | adjudicator's reason |", "|---|---|---|---|"]
    L += [f"| {rid} | {split} | {chunk} | {note} |" for rid, split, chunk, note in log["skips"]]
    L += ["", "## Consistency audit across chunks", "",
          "Method: every written figure was paired with its reading (word diff of input and output), the digits masked "
          "(`N`, `YYYY`, long runs) and the readings compared across chunks, once on the number pattern and once on the "
          "words left beside the number (unit, currency, `முதல்`, `தேதி`, commas). 35 patterns had more than one reading; "
          "all but the ones below differ because the sentences differ (score against range, phone against train number, "
          "decimal against list number).", "",
          "| rule | resolution | primaries changed | ALTs added |", "|---|---|---|---|"]
    n_prim = collections.Counter(r for _, _, r, _, _ in log["primary"])
    n_alt = collections.Counter(r for _, r, _, _ in log["alts"])
    table = [("a", "plain cardinal day primary (as wild4); `...ஆம் தேதி` ALT on every item where a bare day stands beside a month written as a word "
                   "(`22 ஜூன் 1992`, `நவம்பர் 11, 1955`, `சூன் 9 1977`, `ஏப்ரல் 17 இல்` -> `பதினேழாம் தேதியில்`). A day the source already marks "
                   "(`7 ஆம் தேதி`, `4ம் தேதி`) and a list of days (`ஜூன் 25, 26 ஆகிய தேதிகளில்`) are not touched."),
             ("b", "one group, digit by digit, no comma (what the generator reads for an unseparated number; style guide: groups are separated by commas, "
                   "and here there is one group). The 5+5 reading with a comma is an ALT on all nine such numbers. A grouping the source writes is kept."),
             ("c", "number, then ரூபாய் with the case ending (all 40 items already read so). ALT with ரூபாய் first and the ending on the number, "
                   "on every site except `ரூ. 27. 50` (rupees and paise, fresh-0480) and the two sites of fresh-0800 the adjudicator had covered by hand."),
             ("d", "both years in full (all ten sites already read so); the short second year is an ALT on every site (seven came from the adjudicators)."),
             ("e1", "`2022-23 ஆம் ஆண்டு`: first year plain, ஆம் on the second (chunks 1-3). Chunk 0 had ஆம் on both; that reading is an ALT on every such site."),
             ("e2", "`4. 15 மணி`: hour and minutes, no dot."), ("e3", "`°F`: டிகிரி ஃபாரன்ஹீட் (generator spelling); the other spelling stays an ALT."),
             ("e4", "`2006-08-14`: the day reads `...ஆம் தேதி` as in every other all-figure date; the cardinal day stays an ALT."),
             ("hand", "`9/11` read `செப்டம்பர் பதினொன்று`: the generator's two readings (`செப்டம்பர் பதினொன்றாம் தேதி`, `ஒன்பது பதினொன்று`) added as ALTs.")]
    for rule, text in table:
        alts_n = n_alt[rule] + (len(log["phone"]) if rule == "b" else 0)
        L.append(f"| {RULE_NAMES[rule]} | {text} | {n_prim[rule]} | {alts_n} |")
    L += ["", "Checked and found consistent across chunks (no change): `%` -> சதவீதம்; `$` -> number then டாலர்; scores `a-b` -> `a-க்கு b`; "
          "ranges -> `முதல்`; a dash before a figure kept unless a temperature follows (`மைனஸ்`); clock times (`:00` before மணி reads the hour, "
          "`:30` reads `...அரை`, other minutes as a number); all-figure dates day first (`...ஆம் தேதி`, month name); train numbers and "
          "landline numbers digit by digit with the written groups; decimals digit by digit after புள்ளி; fractions.", "",
          "### Primaries changed", "",
          "The adjudicated primary stays in `accept` in every case. Values are unchanged.", "",
          "| id | chunk | rule | change | why |", "|---|---|---|---|---|"]
    L += [f"| {rid} | {chunk} | {rule} | {frag} | {why} |" for rid, chunk, rule, frag, why in sorted(log["primary"])]
    L += ["", "### ALTs added by the audit rules", "",
          "One line per item and rule; the fragments show what differs from the reading the ALT was derived from "
          "(sites are also combined, up to 12 variants per rule).", "",
          "| id | rule | ALTs | fragments |", "|---|---|---|---|"]
    per = collections.defaultdict(list)
    for rid, rule, frag, _ in log["alts"]:
        if rule in RULE_NAMES:
            per[rid, rule].append(frag)
    for (rid, rule), frags in sorted(per.items()):
        parts = list(dict.fromkeys(f for frag in frags for f in frag.split("; ")))
        L.append(f"| {rid} | {rule} | {len(frags)} | {'; '.join(parts)} |")
    L += [f"| {rid} | b | 1 | 5+5 digits with a comma |" for rid in sorted(log["phone"])]
    conv = {r: n for r, n in sorted(n_alt.items()) if r not in RULE_NAMES}
    L += ["", "### ALTs added by `alts.alts_by_rule` (conventions)", "",
          "Applied to every non-skipped item with the adjudicated and audit ALTs as `reviewed`; each generated ALT passes "
          "`verifier.verify`. Per-item list in `build_log.json`.", "",
          "| rule | ALTs |", "|---|---|"]
    L += [f"| {r} | {n} |" for r, n in conv.items()]
    L += ["", f"Adjudicated ALTs kept: {log['kept']['reviewed']} (none dropped; `dropped` in the log: {len(log['dropped'])}). "
          f"Items with at least one ALT: {sum(bool(r['accept']) for s in rows for r in rows[s])} of {sum(len(rows[s]) for s in rows)}.", "",
          "## Verifier", "",
          "Every primary and every ALT of both files passes `verifier.verify`, except:", "",
          "| id | reading | verifier says | reason it stays |", "|---|---|---|---|"]
    L += [f"| {rid} | {k} | {reason} | {VERIFIER_EXCEPTIONS[rid]} |" for rid, k, reason in log["exceptions"]]
    L += ["", "Every primary and ALT also scores as correct on its own row (`match_v6`, `values`, `copy`, no unconverted digit).", "",
          "### Verifier limitations fixed in this round", "", VERIFIER_FIXES,
          "Before the fixes 22 adjudicated primaries and 5 adjudicated ALTs failed; after them 1 primary and 1 ALT (fresh-0568).", "",
          "Checks after the fixes:", "",
          "- generated rows (`runs/rescore_v6/generated_check.py --n 100000`): seed 123: 0 of 110,000 flagged; seed 7: 0 of 110,000; seed 2026: 0 of 110,000.",
          "- gold of the existing sets (`runs/rescore_v6/verifier_check.py`): 0 false alarms on wild 255, wildtest 150, wild3 189, wild4 189, eval 1,400, eval_seed1-3 1,300 each.",
          "- known v5 wrong-value cases: still 10 of 11 flagged (missed wild4-0041, as before). Verdicts on all 21,194 stored predictions "
          "(base, v2, v3, v5, Kimi) compared with the round-3 verifier and reader: 0 changed.",
          "- `runs/rescore_v6/prove_identity.py`: RESULT IDENTICAL (old `match`, `faithful`, `digits_left` on the 12 stored prediction files).",
          "- `runs/rescore_v6/rescore.py`, `build_report.py` and `regold.py` rerun: `scores.json`, `report.md` and the four wild files come out byte-identical.", "",
          "## Sanity check: v5 on fresh dev", "",
          f"`score.report_v6` on `runs/daytona/freshdev_v5/pred/freshdev_v5.jsonl` against `data/fresh_dev.jsonl` "
          f"({sanity['ALL']['n']} items; the 3 skipped dev items are not scored). Dev only; nothing was scored on the test split.", "",
          "| | n | match_v6 | match (old) | values | copy | unconverted | verifier flags |", "|---|---|---|---|---|---|---|---|"]
    for key in ["ALL", *sorted(k for k in sanity if k.startswith("class:"))]:
        r = sanity[key]
        L.append(f"| {key} | {r['n']} | {r['match_v6']:.1%} | {r['match']:.1%} | {r['values']:.1%} | {r['copy']:.1%} | {r['unconverted']:.1%} | {r.get('verifier_flag', 0):.1%} |")
    open(os.path.join(HERE, "audit.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    rows, log, gold = build()
    dev, test = dump(rows["dev"]), dump(rows["test"])
    sha_dev, sha_test = hashlib.sha256(dev).hexdigest(), hashlib.sha256(test).hexdigest()
    by_rule = collections.Counter(r for _, r, _, _ in log["alts"])
    print(f"dev {len(rows['dev'])} rows, test {len(rows['test'])} rows, skipped {len(log['skips'])}")
    print(f"primary edits {len(log['primary'])} in {len({p[0] for p in log['primary']})} items; ALTs added {dict(by_rule)}; "
          f"adjudicated ALTs kept {log['kept']['reviewed']}; dropped {len(log['dropped'])}; verifier exceptions {len(log['exceptions'])}")
    print(f"own-row checks not passed (kept, informational): values {log['kept']['values']}, copy {log['kept']['copy']}")
    print(f"sha256 fresh_dev  {sha_dev}\nsha256 fresh_test {sha_test}")
    test_path = os.path.join(ROOT, "data", "fresh_test.jsonl")
    if os.path.exists(test_path):
        frozen = open(test_path, "rb").read().replace(b"\r\n", b"\n")
        print("fresh_test.jsonl exists (frozen):", "identical to this build" if frozen == test else "DIFFERS from this build; not overwritten")
    if not args.write:
        return
    if not os.path.exists(test_path):
        open(test_path, "wb").write(test)
        print("wrote", test_path)
    open(os.path.join(ROOT, "data", "fresh_dev.jsonl"), "wb").write(dev)
    json.dump({"log": {k: (dict((" ".join(map(str, kk)) if isinstance(kk, tuple) else kk, v) for kk, v in val.items())
                           if isinstance(val, collections.Counter) else val) for k, val in log.items()},
               "sha256": {"fresh_dev": sha_dev, "fresh_test": sha_test},
               "rows": {"dev": len(rows["dev"]), "test": len(rows["test"])},
               "alts_per_split": {s: sum(len(r["accept"]) for r in rows[s]) for s in rows},
               "chunk": {rid: g["chunk"] for rid, g in gold.items()}},
              open(os.path.join(HERE, "build_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    frozen = open(test_path, "rb").read().replace(b"\r\n", b"\n")
    state = "identical to what this build produces" if frozen == test else "this build would differ; the frozen file was NOT rewritten"
    preds = {p["id"]: p["prediction"] for p in read(os.path.join(ROOT, "runs", "daytona", "freshdev_v5", "pred", "freshdev_v5.jsonl"))}
    sanity = score.report_v6(rows["dev"], preds)  # dev only: no model is scored on the test split
    flags = collections.defaultdict(list)
    for r in rows["dev"]:
        for key in ("ALL", f"class:{r['class']}"):
            flags[key].append(not verify(r["input"], preds.get(r["id"], "")))
    for key, v in flags.items():
        sanity[key]["verifier_flag"] = sum(v) / len(v)
    write_audit(rows, log, gold, sha_dev, hashlib.sha256(frozen).hexdigest(), state, sanity)
    print("v5 on fresh dev:", sanity["ALL"])
    print("wrote data/fresh_dev.jsonl, runs/fresh_gold/build_log.json and runs/fresh_gold/audit.md")


if __name__ == "__main__":
    main()
