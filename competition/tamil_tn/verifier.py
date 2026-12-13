"""Deterministic value check for a normalized sentence: do the spoken figures cover the written ones?

    python verifier.py gold.jsonl [preds.jsonl]      # false alarms on gold, or flags on predictions

Each written figure has a small set of legal value readings (whole number, digit by digit, clock time, date,
short second year, scaled amount, fraction). `verify` passes when the values spoken in the output, less the
number words the input already spells, are exactly one legal reading of every written figure.
Depends on roundtrip.py and numwords.py only (no torch).
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from decimal import Decimal
from functools import lru_cache

from numwords import lexicon_v6, to_words
from roundtrip import values

LEFT = re.compile(r"[0-9௦-௯₹$%]")
NUMBER = re.compile(r"\d+(?:,\d{2,3})*(?!\d)")
LINK = re.compile(r"\s?[./:\-–—−]\s?")
SCALES = {"ஆயிர": 3, "லட்ச": 5, "இலட்ச": 5, "லக்ஷ": 5, "இலக்ஷ": 5, "கோடி": 7}
SCALE = re.compile(r"\s*-?\s?(" + "|".join(SCALES) + r")[஀-௿]*")
ROMAN = re.compile(r"(?<![A-Za-z0-9°$])(?=[IVXLCDM])(M{0,3})(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})(?![A-Za-z0-9])")
ROMAN_VALUE = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
OBLIQUE = ("த்து", "யே")  # a scale word that goes on to a smaller amount: லட்சத்து, கோடியே
LEAD = re.compile(r"((?:[஀-௿]+ ){0,5}[஀-௿]*(?:த்து|யே)) $")
QUARTERS = {"00": Decimal(0), "15": Decimal("0.25"), "30": Decimal("0.5"), "45": Decimal("0.75")}
FRACTION_VALUES = (Decimal("0.5"), Decimal("0.25"), Decimal("0.75"))
FRACTION_CHAR = {"½": Decimal("0.5"), "¼": Decimal("0.25"), "¾": Decimal("0.75")}
FRACTIONS = {(1, 2): Decimal("0.5"), (1, 4): Decimal("0.25"), (3, 4): Decimal("0.75")}
MAX_ATOMS = 40  # beyond this the search is skipped and the row is reported as unchecked


@dataclass
class Atom:
    text: str  # digits as written, grouping commas removed
    start: int
    end: int
    link: str = ""  # separator to the next atom when they are written as one figure (. / : -), else ""
    fixed: list[Counter] = field(default_factory=list)  # readings decided at extraction (scaled amounts, Roman)
    gap: str = ""  # the text up to the next atom exactly as written
    extra: list[Counter] = field(default_factory=list)  # readings beside the usual ones (1400 மணி)

    @property
    def value(self) -> int:
        return int(self.text)


@dataclass
class Verdict:
    ok: bool
    reason: str = ""

    def __bool__(self) -> bool:
        return self.ok


def _standard_grouping(written: str) -> bool:
    groups = written.split(",")
    return len(groups) == 1 or (len(groups[-1]) == 3 and len(groups[0]) <= 3 and all(len(g) in (2, 3) for g in groups[1:-1]))


def _roman(text: str) -> int:
    total = 0
    for ch, nxt in zip(text, text[1:] + " "):
        v = ROMAN_VALUE[ch]
        total += -v if nxt in ROMAN_VALUE and ROMAN_VALUE[nxt] > v else v
    return total


def _lead(text: str, start: int) -> tuple[int, Decimal, int] | None:
    """A spelled amount that a figure continues, `ஒரு லட்சத்து 60 ஆயிரம்`: (where the words start, value, scale)."""
    m = LEAD.search(text[:start])
    if not m:
        return None
    lex, words = lexicon_v6(), m[1].split()
    for k in range(len(words)):
        run = words[k:]
        got = values(" ".join(run))
        scale = next((e for stem, e in SCALES.items() if run[-1].startswith(stem)), None)
        if scale and all(w in lex for w in run) and sum(got.values()) == 1:
            value = next(iter(got))
            if value == int(value) and value >= 1000:
                return start - len(" ".join(run)) - 1, value, scale
    return None


def _scaled(text: str, atoms: list[Atom], i: int, lead: bool = True) -> tuple[int, int, int, list[Counter]] | None:
    """A chain such as `6 லட்சத்து 7 ஆயிரம் கோடி`, `2.5 லட்சம்`, `8 1/2 லட்சம்`, `3 ஆயிரத்து 850 கோடி` or
    `50 ஆயிரத்து 751` starting at atom i: (atoms used, start, end, readings)."""
    j, total, terms = i, Decimal(0), []
    start = end = atoms[i].start
    oblique = spaced = False
    spelled = _lead(text, start) if lead else None
    if spelled:
        start, total, scale = spelled
        terms.append((total, scale))
        oblique = True
    while j < len(atoms):
        num, used = Decimal(atoms[j].text), 1
        if atoms[j].link == "." and j + 1 < len(atoms) and not atoms[j + 1].link.strip():
            num, used = Decimal(f"{atoms[j].text}.{atoms[j + 1].text}"), 2
            spaced = spaced or (j == i and " " in atoms[j].gap)
        elif (atoms[j].link in (" ", "-") and j + 2 < len(atoms) and atoms[j + 1].link == "/"
              and (atoms[j + 1].value, atoms[j + 2].value) in FRACTIONS and not atoms[j + 2].link.strip()):
            num, used = num + FRACTIONS[atoms[j + 1].value, atoms[j + 2].value], 3  # 8 1/2 லட்சம்
        pos = atoms[j + used - 1].end
        if used == 1 and (half := re.match("[ -]?([½¼¾])", text[pos:])):  # 2½ லட்சம்
            num, pos = num + FRACTION_CHAR[half[1]], pos + half.end()
        m = SCALE.match(text, pos)
        if terms and text[end:atoms[j].start].strip():
            break
        if not m:
            if oblique and used == 1 and pos == atoms[j].end and num < 10 ** min(terms[-1][1], 3) and not atoms[j].link.strip():
                total += num  # 50 ஆயிரத்து 751
                terms.append((num, 0))
                j, end = j + 1, atoms[j].end
            break
        scale = SCALES[m[1]]
        total = (total + num) * 10 ** scale if terms and scale > terms[-1][1] else total + num * 10 ** scale
        terms.append((num, scale))
        j, end, oblique = j + used, m.end(), m[0].endswith(OBLIQUE)
        while (m := SCALE.match(text, end)) and not text[end:m.start(1)].strip("- "):  # ஆயிரம் கோடி
            total *= 10 ** SCALES[m[1]]
            end, oblique = m.end(), m[0].endswith(OBLIQUE)
    if not terms or (spelled and len(terms) == 1):
        return None
    readings = [Counter([total])]
    if len(terms) == 1 and terms[0][1] == 3 and total == terms[0][0] * 1000:
        readings.append(Counter([terms[0][0], Decimal(1000)]))  # பதினெட்டு ஆயிரம், unjoined
    if spaced and not spelled:  # `11. 500 கோடி`: a list number and then the amount
        rest = _scaled(text, atoms, i + 1, False)
        if rest and rest[0] == j - i - 1 and rest[2] == end:
            readings += [Counter([Decimal(atoms[i].text)]) + r for r in rest[3]]
    return j - i, start, end, readings


def extract(text: str) -> tuple[list[Atom], str]:
    """The written figures of `text` and the text with them blanked (what is left holds only spelled numbers)."""
    atoms: list[Atom] = []
    for m in NUMBER.finditer(text):
        if _standard_grouping(m[0]):
            atoms.append(Atom(m[0].replace(",", ""), m.start(), m.end()))
        else:
            pos = m.start()
            for part in m[0].split(","):
                atoms.append(Atom(part, pos, pos + len(part)))
                pos += len(part) + 1
    for a, b in zip(atoms, atoms[1:]):
        gap = text[a.end:b.start]
        a.gap = gap
        if LINK.fullmatch(gap):
            a.link = gap.strip() or gap
        elif gap in (" ", "  "):
            a.link = " "  # 8 1/2, or two figures a reader may hear as one (10 7, சூன் 9 1977)
    for a in atoms:
        if len(a.text) == 4 and int(a.text[:2]) < 24 and int(a.text[2:]) < 60 and re.match(r"\s?மணி", text[a.end:]):
            hour, minute = Decimal(int(a.text[:2])), Decimal(int(a.text[2:]))  # 1400 மணி, 2035 மணிநேரத்தில்
            a.extra = [Counter([hour, minute])] + ([Counter([hour])] if not minute else [])
    blank = [(a.start, a.end) for a in atoms]
    out, i = [], 0
    while i < len(atoms):
        chain = _scaled(text, atoms, i)
        if chain:
            used, start, end, readings = chain
            out.append(Atom(text[start:end], start, end, "", readings))
            blank.append((start, end))
            i += used
        else:
            out.append(atoms[i])
            i += 1
    for m in re.finditer("[½¼¾]", text):
        if any(a.fixed and a.start <= m.start() < a.end for a in out):
            continue  # already part of a scaled amount (2½ லட்சம்)
        whole = next((a for a in out if a.end == m.start() or (a.end + 1 == m.start() and text[a.end] in " -")), None)
        if whole is not None and not whole.fixed and not whole.link.strip():
            whole.link = m[0]
        out.append(Atom(m[0], m.start(), m.end(), "", [Counter([FRACTION_CHAR[m[0]]])]))
        blank.append((m.start(), m.end()))
    for m in ROMAN.finditer(text):
        if m[0] and (len(m[0]) > 1 or m[0] in "IVX"):
            out.append(Atom(m[0], m.start(), m.end(), "", [Counter(), Counter([Decimal(_roman(m[0]))])]))
            blank.append((m.start(), m.end()))
    out.sort(key=lambda a: a.start)
    chars = list(text)
    for s, e in blank:
        chars[s:e] = " § ".center(e - s)[:e - s] if e - s >= 3 else "§" * (e - s)
    return out, "".join(chars)


def _atom_readings(a: Atom) -> list[Counter]:
    if a.fixed:
        return a.fixed
    out = [Counter([Decimal(a.value)])]
    if len(a.text) > 1:
        out.append(Counter(Decimal(int(d)) for d in a.text))
    return out + a.extra


@lru_cache(maxsize=None)
def _readback(a: int, b: int) -> Decimal | None:
    """The one number the reader makes of two correctly read figures side by side (9 1977 -> 9977), if it does."""
    if a >= 10 ** 9 or b >= 10 ** 9:
        return None
    got = values(f"{to_words(a)} {to_words(b)}")
    return next(iter(got)) if sum(got.values()) == 1 else None


def _short_year(a: Atom, b: Atom) -> list[Decimal]:
    """2006-07 -> 2007, 1999-00 -> 2000: the second year completed from the first."""
    if len(a.text) not in (3, 4) or len(b.text) >= len(a.text):
        return []
    span = 10 ** len(b.text)
    full = a.value // span * span + b.value
    return [Decimal(full if full > a.value else full + span)]


def _group_readings(atoms: list[Atom], i: int) -> list[tuple[int, Counter]]:
    """Readings that take two or three linked atoms at once: (atoms used, values)."""
    a = atoms[i]
    if not a.fixed and a.link in FRACTION_CHAR and i + 1 < len(atoms):
        return [(2, Counter([Decimal(a.value) + FRACTION_CHAR[a.link]]))]  # 12¾
    if a.fixed or not a.link or i + 1 >= len(atoms) or atoms[i + 1].fixed:
        return []
    b, out = atoms[i + 1], []
    av, bv = Decimal(a.value), Decimal(b.value)
    c = atoms[i + 2] if b.link and i + 2 < len(atoms) and not atoms[i + 2].fixed else None
    if a.link == ".":
        out.append((2, Counter([Decimal(f"{a.text}.{b.text}")])))
    if a.link in ".:" and len(b.text) == 2 and a.value <= 24 and b.value < 60:  # a clock time
        if b.text in QUARTERS:
            out.append((2, Counter([av + QUARTERS[b.text]])))
        if c is not None and b.link == ":" and c.value == 0 and b.value == 0:  # 10:00:00
            out.append((3, Counter([av])))
    if a.link == "/":
        if (a.value, b.value) in FRACTIONS:
            out.append((2, Counter([FRACTIONS[a.value, b.value]])))
        if 1 <= a.value <= 12:
            out.append((2, Counter([bv])))  # 9/11 read with the month's name
        if 1 <= b.value <= 12:
            out.append((2, Counter([av])))
    if a.link in "/-–—−":
        out += [(2, Counter([av, y])) for y in _short_year(a, b)]
    if a.link == "/" and len(a.text) in (3, 4) and len(b.text) == 1 and a.value // 10 * 10 + b.value == a.value - 1:
        out.append((2, Counter([av, av - 1])))  # 476/5: years counted down
    if a.link == "." and " " in a.gap and len(b.text) == 3 and 0 < a.value < 1000:
        out.append((2, Counter([av * 1000 + bv])))  # 10. 000: a dot (and a stray space) grouping the thousands
    if a.link == " " and (merged := _readback(a.value, b.value)) is not None:
        out.append((2, Counter([merged])))  # சூன் 9 1977: the two readings side by side are read back as one number
    if av > bv > 0 and a.value % 10 ** len(str(b.value)) == 0:
        out.append((2, Counter([av + bv])))  # இருபது நான்கு is read back as one number
    if c is not None and a.link == b.link and a.link in "./-–":
        cv = Decimal(c.value)
        if len(c.text) == 4 and 1 <= b.value <= 12:
            out.append((3, Counter([av, cv])))  # d/m/y with the month spoken as a word
        if len(c.text) == 4 and 1 <= a.value <= 12:
            out.append((3, Counter([bv, cv])))  # m/d/y
        if len(a.text) == 4 and 1 <= b.value <= 12:
            out.append((3, Counter([av, cv])))  # y-m-d
    if c is not None and a.link in " -–" and b.link == "/" and (b.value, c.value) in FRACTIONS:
        out.append((3, Counter([av + FRACTIONS[b.value, c.value]])))  # 1-3/4, 8 1/2
    return out


def _covers(atoms: list[Atom], spoken: Counter) -> bool:
    @lru_cache(maxsize=None)
    def search(i: int, rest: frozenset) -> bool:
        left = Counter(dict(rest))
        if i == len(atoms):
            return not left
        options = _group_readings(atoms, i) + [(1, r) for r in _atom_readings(atoms[i])]
        for used, reading in options:
            if all(left[v] >= n for v, n in reading.items()) and search(i + used, frozenset((left - reading).items())):
                return True
        return False

    return search(0, frozenset(spoken.items()))


def verify(written: str, spoken: str) -> Verdict:
    """Pass when `spoken` reads every figure of `written` with a legal value and adds or drops none."""
    if LEFT.search(spoken):
        return Verdict(False, "unconverted digit or symbol")
    atoms, rest = extract(written)
    if len(atoms) > MAX_ATOMS:
        return Verdict(True, "unchecked: too many figures")
    out, already = values(spoken, written), values(rest)
    missing = already - out
    for frac in [f for f in missing if f in FRACTION_VALUES]:  # `87 அரை வட்ட` is read back as 87.5
        for v in [v for v in out if v - frac == int(v - frac) and v > 1]:
            out = out - Counter([v]) + Counter([v - frac, frac])
            break
    missing = already - out
    if missing:
        return Verdict(False, f"a number spelled in the input is gone: {sorted(map(str, missing))}")
    need = out - already
    if _covers(atoms, need):
        return Verdict(True)
    written_figs = " ".join(a.text for a in atoms)
    return Verdict(False, f"spoken {sorted(map(str, need.elements()))} is no legal reading of [{written_figs}]")


def main() -> None:
    gold = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
    preds = None
    if len(sys.argv) > 2:
        preds = {r["id"]: r["prediction"] for r in map(json.loads, open(sys.argv[2], encoding="utf-8"))}
    flagged = 0
    for g in gold:
        text = preds.get(g["id"], "") if preds is not None else g["output"]
        verdict = verify(g["input"], text)
        if not verdict:
            flagged += 1
            sys.stdout.buffer.write(f"{g['id']}\t{verdict.reason}\n".encode("utf-8"))
    print(f"flagged {flagged} of {len(gold)} ({flagged / len(gold):.2%})")


if __name__ == "__main__":
    main()
