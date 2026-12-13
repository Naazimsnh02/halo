"""Read Tamil number words back to values, and canonicalize a spoken sentence for comparison.

`canonical(text)` replaces every spoken number span with ⟨value|suffix⟩, so two readings that differ
only in a legitimate spelling of a number (நாற்பத்தெட்டு / நாற்பத்து எட்டு, லட்சம் / இலட்சம்) compare
equal, while a wrong value, a lost case suffix or a changed word does not.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal

from numwords import lexicon, lexicon_v6, max_form_len, ZWJ, ZWNJ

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


def _lookup(tokens: list[str], i: int, lex: dict | None = None):
    """Longest lexicon match of tokens[i:i+k] (Tamil words only): (k, entry) or None."""
    limit = max_form_len() if lex is None else _V6_MAX_FORM_LEN
    lex, best, joined = lex or lexicon(), None, ""
    for k in range(MAX_SPAN_WORDS):
        j = i + k
        if j >= len(tokens) or not _is_tamil(tokens[j]):
            break
        joined += tokens[j]
        if len(joined) > limit:
            break
        if joined in lex:
            best = (k + 1, lex[joined])
    return best


def find_numbers(tokens: list[str], lex: dict | None = None) -> list[NumberSpan]:
    """Spoken number spans in order. Phone-style digit runs come back as one span per digit."""
    spans: list[NumberSpan] = []
    i = 0
    while i < len(tokens):
        hit = _lookup(tokens, i, lex)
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
            nxt = _lookup(tokens, i, lex)
            if nxt and nxt[1][0] == "point" and kind == "num" and not comb:
                digits, j, dtag = "", i + 1, None
                while (d := _lookup(tokens, j, lex)) and d[1][0] == "num" and d[1][1] < 10 and not d[1][2]:
                    digits += str(d[1][1])
                    j += d[0]
                    if d[1][3]:
                        dtag = d[1][3]
                        break
                if digits:
                    acc += Decimal("0." + digits)
                    i, suffix = j, dtag
                    nxt = _lookup(tokens, i, lex) if not dtag else None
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


# ---------------------------------------------------------------------------------------------
# v6 reader: used by the `values` metric and verifier.py only. `canonical` and `figures` above are frozen,
# so match and faithful keep their published numbers.
# ---------------------------------------------------------------------------------------------

_V6_MAX_FORM_LEN = 64  # longer than any form of lexicon_v6; the old reader keeps max_form_len()
FRACTION_MARK = {"½": Decimal("0.5"), "¼": Decimal("0.25"), "¾": Decimal("0.75")}
FRACTION_WORD = {"அரை": "½", "கால்": "¼", "முக்கால்": "¾"}
# A particle merged onto a number word: (written ending, endings that restore the bare number, the particle apart).
PARTICLE_ENDINGS = [
    ("ின்படி", ("ு", "்"), "இன்படி"), ("ாவதாக", ("ாவது",), "ஆக"),  # பத்தொன்பதின்படி, நான்காவதாக
    ("ிலிருந்து", ("ில்", "ு"), "இருந்து"), ("லிருந்து", ("ு", "்"), "இருந்து"),
    ("ுக்கான", ("ுக்கு", "ு"), "ஆன"), ("ிற்கான", ("ிற்கு", "ு", "ில்"), "ஆன"), ("ற்கான", ("ு",), "ஆன"),
    ("க்கான", ("க்கு", ""), "ஆன"), ("க்குள்", ("க்கு", ""), "உள்"), ("க்குப்", ("க்கு", ""), ""), ("ிற்கும்", ("ிற்கு", "ு"), "உம்"), ("ிற்கு", ("ு",), "கு"),
    ("யாகும்", ("",), "ஆகும்"), ("வாகும்", ("",), "ஆகும்"), ("ாகும்", ("ு", "்"), "ஆகும்"),
    ("ாகிய", ("ு", "்"), "ஆகிய"), ("ானது", ("ு", "்"), "ஆனது"), ("ாகவும்", ("ு", "்"), "ஆகவும்"),
    ("ாகவே", ("ு", "்"), "ஆகவே"), ("ான", ("ு", "்"), "ஆன"), ("ுடன்", ("ு", "்"), "உடன்"),
    ("ின்", ("ு", "்", "ில்"), "இன்"), ("ும்", ("ு", "்"), "உம்"), ("ால்", ("ு", "்"), "ஆல்"),
    ("ற்றாம்", ("றாம்",), ""),  # அறுநூற்றாம் for அறுநூறாம்: the value is still read
]
# Case endings on a fraction word or a half: அரையை, காலுக்கு, முக்காலாக, ஆறரையிலிருந்து, பத்தரைக்கு.
FRACTION_ENDINGS = sorted(["யிலிருந்து", "யாகவும்", "யுடன்", "க்கான", "க்கும்", "க்குள்", "க்கு", "யில்", "யின்", "யாக", "யை",
                           "யும்", "யால்", "ுக்கான", "ுக்கும்", "ுக்கு", "ிலிருந்து", "ில்", "ின்", "ாக", "ாகவும்", "ால்", "ை",
                           "ுடன்"], key=len, reverse=True)
PLURAL = re.compile(r"^(.+?)(?:க்)?கள(?:்|ை|ின்|ில்|ிலும்|ுக்கு|ுக்கும்|ால்|ிலிருந்து|ைப்|ைக்|ைச்|ைத்)$")


def _unhyphen_v2(text: str) -> str:
    """A hyphen before -க்கு / -க்கும் joins the number; any other hyphen or dash between words is a space."""
    text = re.sub(r"(?<=[\u0b80-\u0bff])-(?=க்கு(?:ம்)?(?![\u0b80-\u0bff]))", "", text)
    return re.sub(r"[-–—−](?=[\u0b80-\u0bffA-Za-z])|(?<=[\u0b80-\u0bffA-Za-z])[-–—−]", " ", text)


def _bare_number(form: str) -> bool:
    entry = lexicon_v6().get(form)
    return entry is not None and entry[0] in ("num", "mult")


def _split_token(tok: str, nxt: str | None) -> list[str]:
    """A number word carrying a fraction or particle, as tokens the lexicon reads; [tok] when it is neither."""
    lex = lexicon_v6()
    if tok in FRACTION_WORD:
        return [FRACTION_WORD[tok]]
    if tok in lex or not _is_tamil(tok):
        return [tok]
    if tok.endswith("ரை") and _bare_number(tok[:-2] + "ு"):  # பத்தரை
        return [tok[:-2] + "ு", "½"]
    for word, mark in FRACTION_WORD.items():  # ஏழேகால்
        if tok.endswith("ே" + word) and _bare_number(tok[:-len(word) - 1] + "ு"):
            return [tok[:-len(word) - 1] + "ு", mark]
    if tok.endswith("ே") and _bare_number(tok[:-1] + "ு") and nxt is not None:
        if nxt in lex:
            return [tok[:-1] + "ு", "|"]  # ஒன்றே எட்டில் மூன்று: the whole part stays apart from the fraction's numbers
        if _split_token(nxt, None)[0] in FRACTION_MARK:
            return [tok[:-1] + "ு"]  # ஏழே கால், எட்டே முக்காலாக
    for ending in FRACTION_ENDINGS:
        if tok.endswith(ending):
            for base in (tok[:-len(ending)], tok[:-len(ending)] + "்"):
                if base in FRACTION_WORD:
                    return [FRACTION_WORD[base]]
                if base.endswith("ரை") and _bare_number(base[:-2] + "ு"):
                    return [base[:-2] + "ு", "½"]
    for ending, restores, particle in PARTICLE_ENDINGS:
        if tok.endswith(ending):
            stem = tok[:-len(ending)]
            for r in restores:
                if stem + r in lex and lex[stem + r][0] in ("num", "mult"):
                    return [stem + r, particle] if particle else [stem + r]
    if (m := PLURAL.match(tok)) and _bare_number(m[1]):
        return [m[1], "கள்"]
    if len(tok) > 3 and tok[-1] == "்" and tok[-2] in "கசதப":  # the consonant doubled before the next word: ஐந்தாகக், ஒன்றைப்
        inner = _split_token(tok[:-2], nxt)
        if inner != [tok[:-2]] or tok[:-2] in lex:
            return inner
    return [tok]


WORD_BEFORE_FIGURE = re.compile(r"([\u0b80-\u0bff]+)\s+(?=\d)")


def words_before_figures(source: str) -> frozenset[str]:
    """Words the written text puts directly before a figure (வண்டி எண் 10): they are not part of the number."""
    lex = lexicon_v6()
    return frozenset(w for w in WORD_BEFORE_FIGURE.findall(source) if w not in lex)


def _fence(tokens: list[str], words: frozenset[str]) -> list[str]:
    """Stop the lexicon lookup joining one of `words` onto the next token: எண் பத்து is not எண்பத்து (80)."""
    lex, out = lexicon_v6(), []
    for i, tok in enumerate(tokens):
        out.append(tok)
        if tok in words and (hit := _lookup(tokens, i, lex)) and hit[0] > 1:
            out.append("|")
    return out


def find_numbers_v2(tokens: list[str], fence: frozenset[str] = frozenset()) -> list[NumberSpan]:
    """find_numbers, also reading அரை/கால்/முக்கால் and numbers that carry a particle (நான்காகும், ஐந்திலிருந்து)."""
    expanded: list[str] = []
    for i, tok in enumerate(tokens):
        expanded.extend(_split_token(tok, tokens[i + 1] if i + 1 < len(tokens) else None))
    expanded = _fence(expanded, fence) if fence else expanded
    spans = find_numbers(expanded, lexicon_v6())
    by_end = {s.end: s for s in spans}
    for i, tok in enumerate(expanded):
        if tok not in FRACTION_MARK:
            continue
        prev = by_end.pop(i, None)
        if prev is not None and prev.suffix is None and prev.value == int(prev.value):
            prev.value += FRACTION_MARK[tok]
            prev.end = i + 1
        else:
            prev = NumberSpan(i, i + 1, FRACTION_MARK[tok], None)
            spans.append(prev)
        by_end[prev.end] = prev
    spans.sort(key=lambda s: s.start)
    return _rejoin_decimal_lakhs(spans, expanded)


def _rejoin_decimal_lakhs(spans: list[NumberSpan], tokens: list[str]) -> list[NumberSpan]:
    """ஏழு புள்ளி நான்கு ஏழு லட்சம்: the lexicon reads the last digit with லட்சம் (ஏழுலட்சம்) and splits the
    amount into 7.4 and 700000; put the digit back behind the point. The same with லட்சம் கோடி (10**12), and a
    half or quarter before a bare scale word is multiplied by it (எட்டரை லட்சம், ஒன்றரை கோடி)."""
    out: list[NumberSpan] = []
    for s in spans:
        prev = out[-1] if out else None
        unit = 10 ** 12 if s.value >= 10 ** 12 else 100000
        lakhs = s.value / unit
        if prev and prev.suffix is None and s.end - s.start <= (3 if unit > 100000 else 2) and lakhs == int(lakhs) and 1 <= lakhs <= 9:
            digit = str(int(lakhs))
            if (prev.end == s.start and s.end - s.start == 1 and tokens[prev.end - 1] in FRACTION_MARK
                    and s.value in (1000, 100000, 10 ** 7) and not tokens[s.start].startswith("ஒரு")):
                out[-1] = NumberSpan(prev.start, s.end, prev.value * s.value, s.suffix)
                continue
            if prev.end == s.start and prev.value.as_tuple().exponent < 0 and tokens[prev.end - 1] not in FRACTION_MARK:
                out[-1] = NumberSpan(prev.start, s.end, Decimal(f"{prev.value}{digit}") * unit, s.suffix)
                continue
            if prev.end + 1 == s.start and tokens[prev.end] == "புள்ளி" and prev.value.as_tuple().exponent >= 0:
                out[-1] = NumberSpan(prev.start, s.end, Decimal(f"{int(prev.value)}.{digit}") * unit, s.suffix)
                continue
        elif (prev and prev.suffix is None and prev.end == s.start and s.end - s.start == 1 and s.value in (1000, 10 ** 7)
              and tokens[prev.end - 1] in FRACTION_MARK and not tokens[s.start].startswith("ஒரு")):
            out[-1] = NumberSpan(prev.start, s.end, prev.value * s.value, s.suffix)  # ஒன்றரை கோடி, இரண்டரை ஆயிரம்
            continue
        out.append(s)
    return out


def figures_v2(text: str, source: str | None = None) -> list[tuple[Decimal, str | None]]:
    """figures with the v6 reader: hyphenated codes, half-hour times and number + particle forms are all read."""
    tokens = tokenize(_singular(_unhyphen_v2(_respell(text))))
    merged: list[NumberSpan] = []
    for s in find_numbers_v2(tokens, words_before_figures(source) if source else frozenset()):
        prev = merged[-1] if merged else None
        if (prev and prev.end == s.start and prev.suffix is None and prev.value > s.value > 0
                and prev.value == int(prev.value) and s.value == int(s.value)
                and prev.value % 10 ** len(str(int(s.value))) == 0):
            merged[-1] = NumberSpan(prev.start, s.end, prev.value + s.value, s.suffix)
        else:
            merged.append(s)
    return [(s.value, None if s.suffix in ("aam",) else s.suffix) for s in merged]


def values(text: str, source: str | None = None) -> Counter:
    """The spoken values as a multiset, suffixes ignored. `source` is the written text the reading was made from:
    a word it puts before a figure is kept apart from the number words (எண் 10 -> எண் பத்து is 10, not 80)."""
    return Counter(v for v, _ in figures_v2(text, source))


# Spellings the v6 canonical form reads as one (ruling D4); the old `canonical` does not.
SPELLING_V6 = (("யிற்கு", "ய்க்கு"),      # ரூபாயிற்கு = ரூபாய்க்கு
               ("ிற்கு", "ுக்கு"),        # சதவீதத்திற்கு = சதவீதத்துக்கு, ஓமிற்கும் = ஓமுக்கும், இரண்டிற்கு = இரண்டுக்கு
               ("ிற்கான", "ுக்கான"),      # இரண்டிற்கான = இரண்டுக்கான
               ("ஃபாரன்ஹீட்", "பாரன்ஹீட்"))


def canonical_v6(text: str) -> str:
    """`canonical` with the D4 spelling equivalences applied first."""
    for variant, standard in SPELLING_V6:
        text = text.replace(variant, standard)
    return canonical(text)
