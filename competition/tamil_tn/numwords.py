"""Tamil number words for speech: gold readings, inflection, and the lexicon the parser reads back.

Conventions (chosen by the project author, a Tamil reader):
- Inside a group below 1000, joined (sandhi) forms where the next part starts with a vowel:
  நாற்பத்தெட்டு, நூற்றைம்பது, தொள்ளாயிரத்தொன்று; consonant-initial parts stay apart: இருபத்து மூன்று.
- A count of thousands joins ஆயிரம் (இருபத்தைந்தாயிரம்); group boundaries stay apart:
  ஆயிரத்து ஒன்று, ஒரு லட்சத்து இருபத்தைந்தாயிரம், ஒரு கோடியே இருபது லட்சம்.
- லட்சம் (not இலட்சம்) and கோடி; ஐநூறு, முன்னூறு, நானூறு.
Other common spellings are accepted as variants by the parser (see `lexicon()`), so a reading is
never marked wrong for a legitimate style choice.

Pure Python, no dependencies: it runs unchanged in the public Halo image.
"""

from __future__ import annotations

from decimal import Decimal
from functools import lru_cache

PULLI = "்"  # ்
U_SIGN = "ு"  # ு
ZWNJ, ZWJ = "‌", "‍"

VOWEL_SIGN = {
    "அ": "", "ஆ": "ா", "இ": "ி", "ஈ": "ீ", "உ": "ு", "ஊ": "ூ",
    "எ": "ெ", "ஏ": "ே", "ஐ": "ை", "ஒ": "ொ", "ஓ": "ோ", "ஔ": "ௌ",
}
VOWEL_SIGNS = set(VOWEL_SIGN.values()) - {""}
GLIDE_Y_SIGNS = {"ி", "ீ", "ை", "ே", "ெ"}

UNITS = ["பூஜ்ஜியம்", "ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "ஆறு", "ஏழு", "எட்டு", "ஒன்பது"]
TEENS = ["பத்து", "பதினொன்று", "பன்னிரண்டு", "பதின்மூன்று", "பதினான்கு", "பதினைந்து",
         "பதினாறு", "பதினேழு", "பதினெட்டு", "பத்தொன்பது"]
TENS = {2: "இருபது", 3: "முப்பது", 4: "நாற்பது", 5: "ஐம்பது", 6: "அறுபது",
        7: "எழுபது", 8: "எண்பது", 9: "தொண்ணூறு"}
HUNDREDS = {1: "நூறு", 2: "இருநூறு", 3: "முன்னூறு", 4: "நானூறு", 5: "ஐநூறு",
            6: "அறுநூறு", 7: "எழுநூறு", 8: "எண்ணூறு", 9: "தொள்ளாயிரம்"}
LAKH, CRORE, THOUSAND = "லட்சம்", "கோடி", "ஆயிரம்"
POINT = "புள்ளி"

# Variant spellings accepted when reading a model's output back (never produced as gold).
UNIT_VARIANTS = {0: ["சுழியம்", "பூஜ்யம்", "பூஜ்ஜியம்"], 4: ["நாலு"], 5: ["அஞ்சு"]}
HUNDRED_VARIANTS = {3: ["முந்நூறு"], 4: ["நாநூறு"], 5: ["ஐந்நூறு"]}
LAKH_VARIANTS = ["லட்சம்", "இலட்சம்", "லக்ஷம்", "இலக்ஷம்", "லட்ச"]  # லட்ச ரூபாய் (adjectival)
TEEN_VARIANTS = {13: ["பதிமூன்று"]}

SUFFIX = {"kku": "க்கு", "kkum": "க்கும்", "il": "இல்", "ilum": "இலும்", "ai": "ஐ", "aaga": "ஆக", "aam": "ஆம்", "aavathu": "ஆவது"}
# Every case marker and clitic the generator writes on a figure. `lexicon()` reads only SUFFIX, so the frozen
# v1-v5 metrics keep their numbers; `lexicon_v6()` reads all of these.
SUFFIX_V6 = {**SUFFIX, "kkul": "க்குள்", "kkaana": "க்கான", "ilirunthu": "இலிருந்து", "in": "இன்", "aiyum": "ஐயும்",
             "udan": "உடன்", "aal": "ஆல்", "aagavum": "ஆகவும்", "aana": "ஆன", "um": "உம்", "thaan": "தான்",
             "kkal": "க்கள்", "kkalai": "க்களை", "kkalil": "க்களில்"}  # plural on a code number: ஹெச் இரண்டுக்களை
OBLIQUE_TAGS = {"kku", "kkum", "il", "ilum", "ai",  # these take the oblique stem: ஆயிரத்து-க்கு, நூற்று-க்கு
                "kkul", "kkaana", "ilirunthu", "in", "aiyum", "udan", "aal"}
# Words whose oblique stem the rules below do not derive: விழுக்காடு -> விழுக்காட்டுக்கு.
OBLIQUE_STEM = {"விழுக்காடு": "விழுக்காட்டு", "நூற்றாண்டு": "நூற்றாண்டு"}
# Loanwords ending in ம் that inflect like any consonant-final word: கிராமுக்கு, not கிராத்துக்கு.
PLAIN_M = ("கிராம்", "ஓம்", "ஆம்பியர்")
HARD = "கசடதபற"


def _is_consonant(ch: str) -> bool:
    return "க" <= ch <= "ஹ"


def _doubles(last: str) -> bool:
    """A loanword whose final consonant doubles before a vowel: செட்டில், வாட்டுக்கு (a hard consonant after a
    vowel), டன்னுக்கு (a one-syllable word with a short vowel)."""
    if len(last) < 3 or not _is_consonant(last[-2]):
        return False
    if last[-2] in HARD:
        return last[-3] != PULLI
    short = len(last) == 3 or (len(last) == 4 and last[1] in "ிுெொ")
    return short and _is_consonant(last[0]) and last[-2] in "ணனமலளர"


def sandhi(a: str, b: str) -> str:
    """Join a + b where b starts with a vowel letter: இருபத்து+ஐந்து -> இருபத்தைந்து, கோடி+இல் -> கோடியில்."""
    if not b or b[0] not in VOWEL_SIGN:
        return a + b
    sign, rest = VOWEL_SIGN[b[0]], b[1:]
    if a.endswith(U_SIGN) and len(a) >= 2 and _is_consonant(a[-2]):
        return a[:-1] + sign + rest
    if a.endswith(PULLI):
        if _doubles(a):  # சென்டிகிரேட்+ஆக -> சென்டிகிரேட்டாக, டன்+உக்கு -> டன்னுக்கு
            a = a + a[-2] + PULLI
        return a[:-1] + sign + rest
    if a and a[-1] in GLIDE_Y_SIGNS:
        return a + "ய" + sign + rest
    if a and (a[-1] in VOWEL_SIGNS or _is_consonant(a[-1])):
        return a + "வ" + sign + rest
    return a + b


def joins_with_vowel(word: str) -> bool:
    return bool(word) and word[0] in VOWEL_SIGN


def combining(word: str) -> str:
    """Form of a number word that continues into a smaller one: இருபது->இருபத்து, நூறு->நூற்று, ஆயிரம்->ஆயிரத்து."""
    if word.endswith("பது"):
        return word[:-1] + PULLI + "து"  # பது -> பத்து
    if word.endswith("ூறு"):
        return word[:-2] + "ற்று"
    if word.endswith("ம்"):
        return word[:-2] + "த்து"
    if word.endswith("கோடி"):
        return word + "யே"
    return word


def inflect(word: str, tag: str | None) -> str:
    """Attach a case suffix to the last word: ஆயிரம்+kku -> ஆயிரத்துக்கு, டாலர்+kku -> டாலருக்கு."""
    if not tag:
        return word
    suf = SUFFIX_V6[tag]
    head, _, last = word.rpartition(" ")
    if last in OBLIQUE_STEM and tag in OBLIQUE_TAGS:
        obl = OBLIQUE_STEM[last]
        out = obl + suf if suf.startswith("க்") else sandhi(obl, suf)
    elif last.endswith(PULLI) and _doubles(last):  # sandhi doubles it: விக்கெட்டுக்கு, டன்னுக்கு
        out = sandhi(last, "உ" + suf) if suf.startswith("க்") else sandhi(last, suf)
    elif last.endswith(PLAIN_M):
        out = sandhi(last, "உ" + suf) if suf.startswith("க்") else sandhi(last, suf)
    elif last.endswith("ம்") and tag in OBLIQUE_TAGS:
        obl = last[:-2] + "த்து"
        out = obl + suf if suf.startswith("க்") else sandhi(obl, suf)
    elif last.endswith("ூறு") and tag in OBLIQUE_TAGS:
        obl = last[:-2] + "ற்று"
        out = obl + suf if suf.startswith("க்") else sandhi(obl, suf)
    elif last.endswith(PULLI) and suf.startswith("க்"):
        out = last + suf if last.endswith("ய்") else sandhi(last, "உ" + suf)
    elif suf.startswith("க்") and last[-1] in "ாூோ":
        out = last + "வு" + suf  # பைசா -> பைசாவுக்கு
    elif suf.startswith("க்"):
        out = last + suf
    else:
        out = sandhi(last, suf)
    return f"{head} {out}" if head else out


def _join(a: str, b: str) -> str:
    """Joined reading of a combining part followed by b: sandhi if b starts with a vowel, else a space."""
    return sandhi(a, b) if joins_with_vowel(b) else f"{a} {b}"


def attributive(words: str) -> str:
    """Form of a reading that ends in one, placed before a noun: ஒன்று->ஒரு, இருபத்தொன்று->இருபத்தொரு."""
    if words.endswith("ஒன்று"):
        return words[:-5] + "ஒரு"
    if words.endswith("ொன்று"):
        return words[:-5] + "ொரு"
    return words


def _before_thousand(words: str) -> str:
    """இருபத்தொன்று+ஆயிரம் -> இருபத்தோராயிரம், பதினொன்று+ஆயிரம் -> பதினோராயிரம்."""
    return words[:-5] + "ோர்" if words.endswith("ொன்று") else words


def words_lt100(n: int) -> str:
    if n < 10:
        return UNITS[n]
    if n < 20:
        return TEENS[n - 10]
    t, u = divmod(n, 10)
    return TENS[t] if u == 0 else _join(combining(TENS[t]), UNITS[u])


def words_lt1000(n: int) -> str:
    h, r = divmod(n, 100)
    if h == 0:
        return words_lt100(r)
    return HUNDREDS[h] if r == 0 else _join(combining(HUNDREDS[h]), words_lt100(r))


def _thousands(n: int) -> str:
    return THOUSAND if n == 1 else sandhi(_before_thousand(words_lt100(n)), THOUSAND)


def _lakhs(n: int) -> str:
    return f"{attributive(words_lt100(n))} {LAKH}"


def to_words(n: int) -> str:
    """Gold spoken reading of a non-negative integer, Indian grouping (ஆயிரம், லட்சம், கோடி)."""
    if n < 0:
        raise ValueError("negative numbers are not read here")
    if n == 0:
        return UNITS[0]
    crore, rest = divmod(n, 10**7)
    lakh, rest = divmod(rest, 10**5)
    thou, rest = divmod(rest, 1000)
    parts: list[str] = []
    if crore:
        parts.append(f"{attributive(to_words(crore))} {CRORE}")
    if lakh:
        parts.append(_lakhs(lakh))
    if thou:
        parts.append(_thousands(thou))
    if rest:
        parts.append(words_lt1000(rest))
    # every part but the last takes its combining form (கோடியே, லட்சத்து, ஆயிரத்து)
    out = [p if i == len(parts) - 1 else combining(p) for i, p in enumerate(parts)]
    return " ".join(out)


def decimal_words(value: Decimal | str) -> str:
    """33.45 -> முப்பத்து மூன்று புள்ளி நான்கு ஐந்து (fraction digit by digit)."""
    s = str(value)
    if "." not in s:
        return to_words(int(s))
    i, f = s.split(".")
    return f"{to_words(int(i or 0))} {POINT} " + " ".join(UNITS[int(d)] for d in f)


def digits_words(digits: str) -> str:
    return " ".join(UNITS[int(d)] for d in digits)


# ---------------------------------------------------------------------------------------------
# Lexicon for reading numbers back: surface form (spaces removed) -> morpheme
# kind: "num" (a value), "mult" (லட்சம்/கோடி multiplying what precedes), "point" (புள்ளி)
# ---------------------------------------------------------------------------------------------

def _forms_lt100(n: int) -> set[str]:
    if n == 1:
        return {UNITS[1], "ஒரு", "ஓர்"}
    if n < 10:
        return {UNITS[n], *UNIT_VARIANTS.get(n, [])}
    if n < 20:
        return {TEENS[n - 10], attributive(TEENS[n - 10]), *TEEN_VARIANTS.get(n, [])}
    t, u = divmod(n, 10)
    if u == 0:
        return {TENS[t]}
    comb = combining(TENS[t])
    out = set()
    for uf in _forms_lt100(u):
        out.add(comb + uf)
        out.add(comb[:-1] + "ி" + uf)  # இருபத்தி ஒன்று (colloquial)
        if joins_with_vowel(uf):
            out.add(sandhi(comb, uf))
            out.add(sandhi(comb[:-1] + "ி", uf))  # இருபத்தியாறு
    return out


def _hundred_forms(h: int) -> set[str]:
    return {HUNDREDS[h], *HUNDRED_VARIANTS.get(h, [])}


def _forms_lt1000(n: int) -> set[str]:
    h, r = divmod(n, 100)
    if h == 0:
        return _forms_lt100(r)
    if r == 0:
        return _hundred_forms(h)
    out = set()
    for hf in _hundred_forms(h):
        comb = combining(hf)
        for c in {comb, comb[:-1] + "ி"}:  # நூற்று / நூற்றி
            for rf in _forms_lt100(r):
                out.add(c + rf)
                if joins_with_vowel(rf):
                    out.add(sandhi(c, rf))
    return out


def _thousand_forms(n: int) -> set[str]:
    if n == 1:
        return {THOUSAND, "ஓராயிரம்", "ஒருஆயிரம்", "ஓர்ஆயிரம்"}
    out = set()
    for f in _forms_lt100(n):
        out.add(f + THOUSAND)
        out.add(sandhi(f, THOUSAND))
        out.add(sandhi(_before_thousand(f), THOUSAND))
    if n % 10 == 0 and n < 100:  # பதினாயிரம், எழுபதினாயிரம் (older tens-of-thousands forms)
        out.add((TEENS[0] if n == 10 else TENS[n // 10])[:-1] + "ினாயிரம்")
    out |= {"3": {"மூவாயிரம்"}, "4": {"நாலாயிரம்"}, "5": {"ஐயாயிரம்", "ஐந்தாயிரம்"}, "8": {"எண்ணாயிரம்"}}.get(str(n), set())
    return out


def _lakh_forms(n: int) -> set[str]:
    heads = {"ஒரு", "ஓர்"} if n == 1 else _forms_lt100(n)
    return {h + lw for h in heads for lw in LAKH_VARIANTS}


def _nostrip(s: str) -> str:
    return s.replace(" ", "").replace(ZWNJ, "").replace(ZWJ, "")


@lru_cache(maxsize=1)
def lexicon() -> dict[str, tuple[str, int, bool, str | None]]:
    """surface -> (kind, value, is_combining, suffix_tag), for the case suffixes in SUFFIX."""
    return _build_lexicon(SUFFIX)


@lru_cache(maxsize=1)
def lexicon_v6() -> dict[str, tuple[str, int, bool, str | None]]:
    """lexicon() plus every case marker and clitic in SUFFIX_V6 (ஒன்பதிலிருந்து, இரண்டுக்கான, நூறும்)."""
    return _build_lexicon(SUFFIX_V6)


def _build_lexicon(suffixes: dict[str, str]) -> dict[str, tuple[str, int, bool, str | None]]:
    lex: dict[str, tuple[str, int, bool, str | None]] = {}

    def add(form: str, kind: str, value: int, *, can_combine: bool = True):
        form = _nostrip(form)
        lex.setdefault(form, (kind, value, False, None))
        if can_combine:
            comb = _nostrip(combining(form))
            # ஆயிரத்தி / நூற்றி, and the doubled consonant before க ச த ப: தொள்ளாயிரத்துத், நூற்றுப்
            combs = {comb, comb[:-1] + "ி"} if comb.endswith(U_SIGN) else {comb}
            for c in combs:
                lex.setdefault(c, (kind, value, True, None))
                for k in "கசதப":
                    lex.setdefault(c + k + PULLI, (kind, value, True, None))
        for tag in suffixes:
            lex.setdefault(_nostrip(inflect(form, tag)), (kind, value, False, tag))
            alt = _nostrip(inflect(form, tag)).replace("த்துக்கு", "த்திற்கு").replace("ற்றுக்கு", "ற்றிற்கு")
            lex.setdefault(alt, (kind, value, False, tag))
            if form.endswith("ூறு") and suffixes[tag].startswith("க்"):  # ஐநூறுக்கு (spoken, unjoined)
                lex.setdefault(form + suffixes[tag], (kind, value, False, tag))

    for n in range(1000):
        for f in _forms_lt1000(n):
            add(f, "num", n)
    for n in range(1, 100):
        for f in _thousand_forms(n):
            add(f, "num", n * 1000)
        for f in _lakh_forms(n):
            add(f, "num", n * 10**5)
    for lw in LAKH_VARIANTS:
        add(lw, "mult", 10**5)
    add(CRORE, "mult", 10**7)
    lex[POINT] = ("point", 0, False, None)
    return lex


@lru_cache(maxsize=1)
def max_form_len() -> int:
    return max(len(k) for k in lexicon())
