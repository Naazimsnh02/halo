"""Read Tamil number words back to values, and canonicalize a spoken sentence for comparison.

`canonical(text)` replaces every spoken number span with ⟨value|suffix⟩, so two readings that differ
only in a legitimate spelling of a number (நாற்பத்தெட்டு / நாற்பத்து எட்டு, லட்சம் / இலட்சம்) compare
equal, while a wrong value, a lost case suffix or a changed word does not.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

from numwords import lexicon, max_form_len, ZWJ, ZWNJ

TOKEN = re.compile(r"[஀-௿‌‍]+|[A-Za-z]+|\d+|\S")
DROPPED_PUNCT = {",", ";", ":"}

MAX_SPAN_WORDS = 4
DATE_MARKER = re.compile(r"\|aam⟩ தேதி")  # இருபத்தாறாம் தேதி == இருபத்தாறு
YEAR_MARKER = re.compile(r"\|aam⟩ ஆண்டு")  # …நான்காம் ஆண்டு == …நான்கு ஆண்டு; ஆண்டு itself stays
# Same word, other spelling or spacing: read alike aloud.
WORD_VARIANTS = [("சதவிகித", "சதவீத"), ("கிலோ மீட்டர்", "கிலோமீட்டர்"), ("மில்லி மீட்டர்", "மில்லிமீட்டர்"),
                 ("செல்ஷியஸ்", "செல்சியஸ்"), ("பூஜ்யம்", "பூஜ்ஜியம்"),
                 ("த்திற்கு", "த்துக்கு")]  # two spellings of one dative: சதவீதத்திற்கும் / சதவீதத்துக்கும்
MONTH_WORD = re.compile(r"(ஜனவரி|பிப்ரவரி|மார்ச்|ஏப்ரல்|மே|ஜூன்|ஜூலை|ஆகஸ்ட்|செப்டம்பர்|அக்டோபர்|நவம்பர்|டிசம்பர்) மாதம்")


@dataclass
class NumberSpan:
    start: int  # token index, inclusive
    end: int  # token index, exclusive
    value: Decimal
    suffix: str | None

    def render(self) -> str:
        v = format(self.value.normalize(), "f")
        return f"⟨{v}|{self.suffix}⟩" if self.suffix else f"⟨{v}⟩"


def tokenize(text: str) -> list[str]:
    return TOKEN.findall(text.replace(ZWNJ, "").replace(ZWJ, ""))


def _is_tamil(tok: str) -> bool:
    return "஀" <= tok[0] <= "௿"


def _lookup(tokens: list[str], i: int):
    """Longest lexicon match of tokens[i:i+k] (Tamil words only): (k, entry) or None."""
    lex, best, joined = lexicon(), None, ""
    for k in range(MAX_SPAN_WORDS):
        j = i + k
        if j >= len(tokens) or not _is_tamil(tokens[j]):
            break
        joined += tokens[j]
        if len(joined) > max_form_len():
            break
        if joined in lex:
            best = (k + 1, lex[joined])
    return best


def find_numbers(tokens: list[str]) -> list[NumberSpan]:
    """Spoken number spans in order. Phone-style digit runs come back as one span per digit."""
    spans: list[NumberSpan] = []
    i = 0
    while i < len(tokens):
        hit = _lookup(tokens, i)
        if not hit or hit[1][0] == "point":
            i += 1
            continue
        start, total, acc, suffix = i, Decimal(0), Decimal(0), None
        while hit:
            n, (kind, value, comb, tag) = hit
            if kind == "num":
                acc += value
            elif kind == "mult":
                total += (acc or 1) * value
                acc = Decimal(0)
            else:
                break
            i += n
            if tag:
                suffix = tag
                break
            nxt = _lookup(tokens, i)
            if nxt and nxt[1][0] == "point" and kind == "num" and not comb:
                digits, j, dtag = "", i + 1, None
                while (d := _lookup(tokens, j)) and d[1][0] == "num" and d[1][1] < 10 and not d[1][2]:
                    digits += str(d[1][1])
                    j += d[0]
                    if d[1][3]:
                        dtag = d[1][3]
                        break
                if digits:
                    acc += Decimal("0." + digits)
                    i, suffix = j, dtag
                    nxt = _lookup(tokens, i) if not dtag else None
                    if nxt and nxt[1][0] != "mult":
                        nxt = None
                else:
                    nxt = None
                hit = nxt
                continue
            if nxt and (nxt[1][0] == "mult" or (comb and nxt[1][0] == "num")):
                hit = nxt
            else:
                hit = None
        spans.append(NumberSpan(start, i, total + acc, suffix))
    return spans


def read_values(text: str) -> list[tuple[Decimal, str | None]]:
    return [(s.value, s.suffix) for s in find_numbers(tokenize(_unhyphen(text)))]


def _singular(text: str) -> str:
    """டாலர்களுக்கு -> டாலருக்கு, ரூபாய்கள் -> ரூபாய், டாலர்களில் -> டாலரில்."""
    text = re.sub(r"(டாலர்|ரூபாய்)கள்(?![\u0b80-\u0bff])", r"\1", text)
    return re.sub(r"(டால)ர்கள(?=[ுிாை])", r"\1ர", re.sub(r"(ரூபா)ய்கள(?=[ுிாை])", r"\1ய", text))


def _unhyphen(text: str) -> str:
    """எட்டு-க்கு -> எட்டுக்கு: a hyphen between a word and its case suffix is not spoken."""
    return re.sub(r"(?<=[\u0b80-\u0bff])-(?=[\u0b80-\u0bff])", "", text)


def _respell(text: str) -> str:
    for old, new in WORD_VARIANTS:
        text = text.replace(old, new)
    return text


def canonical(text: str) -> str:
    tokens = tokenize(_singular(_unhyphen(_respell(text.strip()))))
    while tokens and tokens[-1] in {".", "।"}:  # a missing final full stop is not read aloud
        tokens.pop()
    out, prev = [], 0
    for s in find_numbers(tokens):
        out.extend(tokens[prev:s.start])
        out.append(s.render())
        prev = s.end
    out.extend(tokens[prev:])
    joined = " ".join(t for t in out if t not in DROPPED_PUNCT)
    # A date reads the same with or without its markers: இருபத்தாறாம் தேதி / இருபத்தாறு, …ஏழாம் ஆண்டு / …ஏழு, நவம்பர் மாதம் / நவம்பர்.
    joined = YEAR_MARKER.sub("⟩ ஆண்டு", DATE_MARKER.sub("⟩", joined))
    return MONTH_WORD.sub(r"\1", joined)


def figures(text: str) -> list[tuple[Decimal, str | None]]:
    """Spoken figures with adjacent spans merged where one plainly continues the other:
    ஒரு கோடி நாற்பது லட்சம் -> 14000000, இரண்டாயிரம் ஏழு -> 2007; phone digits (9, 8) stay apart."""
    tokens = tokenize(_singular(_unhyphen(_respell(text))))
    merged: list[NumberSpan] = []
    for s in find_numbers(tokens):
        prev = merged[-1] if merged else None
        if (prev and prev.end == s.start and prev.suffix is None and prev.value > s.value > 0
                and prev.value % 10 ** len(str(int(s.value))) == 0 and s.value == int(s.value)):
            merged[-1] = NumberSpan(prev.start, s.end, prev.value + s.value, s.suffix)
        else:
            merged.append(s)
    return [(s.value, None if s.suffix in ("aam",) else s.suffix) for s in merged]
