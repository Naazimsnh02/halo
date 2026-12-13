"""A deterministic baseline: regexes plus numwords, no context beyond the matched span.

    python rule_baseline.py eval.jsonl runs/eval_rules.jsonl

It reads phones digit by digit, numeric dates in the house style, money with its scale and suffix, percents,
units, ordinals and plain numbers (suffix moved onto the last word). What it cannot do by construction is
use the sentence: 10.30 before மணிக்கு stays a decimal, 245/6 stays a fraction-like pair, 10-15 stays two
numbers, and ஒன்று never becomes ஒரு before a noun.
"""

from __future__ import annotations

import json
import re
import sys
from decimal import Decimal

from generator import MONTHS, UNITS
from numwords import decimal_words, digits_words, inflect, sandhi, to_words

SUFFIX_WRITTEN = r"(?:-?(?P<suf>க்கும்|க்கு|இலும்|லும்|இல்|ல்|ஐ|ஆக))?"
TAGS = {"க்கும்": "kkum", "க்கு": "kku", "இலும்": "ilum", "லும்": "ilum", "இல்": "il", "ல்": "il", "ஐ": "ai", "ஆக": "aaga"}
NUM = r"\d+(?:,\d+)*(?:\.\d+)?"
SCALES = "லட்சம்|கோடி|மில்லியன்|பில்லியன்|டிரில்லியன்"
UNIT_ALT = "|".join(sorted((re.escape(w) for ws in UNITS.values() for w in ws), key=len, reverse=True))
UNIT_OF = {w: unit for unit, ws in UNITS.items() for w in ws}


def _tag(m: re.Match) -> str | None:
    return TAGS.get(m.group("suf")) if m.groupdict().get("suf") else None


def _number(text: str) -> str:
    text = text.replace(",", "")
    return decimal_words(Decimal(text)) if "." in text else to_words(int(text))


def _scale_word(word: str) -> tuple[str, str | None]:
    """லட்சத்துக்கு -> (லட்சம், kku): a scale word with its written suffix split off."""
    for scale in SCALES.split("|"):
        for tag in TAGS.values():
            if inflect(scale, tag) == word:
                return scale, tag
        if word == scale:
            return scale, None
    return word, None


def _money(m: re.Match, currency: str) -> str:
    amount, scale_raw = m.group("amt"), m.group("scale")
    if scale_raw:
        scale, tag = _scale_word(scale_raw)
        return f"{_number(amount)} {scale} {inflect(currency, tag)}"
    tag = _tag(m)
    if currency == "ரூபாய்" and "." in amount:
        rupees, paise = amount.replace(",", "").split(".")
        return f"{to_words(int(rupees))} ரூபாய் {inflect(to_words(int(paise)) + ' பைசா', tag)}"
    return f"{_number(amount)} {inflect(currency, tag)}"


def _date(m: re.Match) -> str:
    d, mo, y = int(m.group("d")), int(m.group("m")), int(m.group("y"))
    if not 1 <= mo <= 12:
        return m.group(0)
    return inflect(f"{sandhi(to_words(d), 'ஆம்')} தேதி {MONTHS[mo - 1]} {to_words(y)}", _tag(m))


RULES: list[tuple[re.Pattern, callable]] = [
    (re.compile(r"\+91[- ]?(?P<a>\d{5})[- ]?(?P<b>\d{5})" + SUFFIX_WRITTEN),
     lambda m: "பிளஸ் ஒன்பது ஒன்று " + inflect(f"{digits_words(m['a'])}, {digits_words(m['b'])}", _tag(m))),
    (re.compile(r"(?<!\d)(?P<a>[6-9]\d{4})[- ]?(?P<b>\d{5})(?!\d)" + SUFFIX_WRITTEN),
     lambda m: inflect(f"{digits_words(m['a'])}, {digits_words(m['b'])}", _tag(m))),
    (re.compile(r"(?<!\d)(?P<a>0\d{2,3})-(?P<b>\d{3,4}) ?(?P<c>\d{3,4})(?!\d)" + SUFFIX_WRITTEN),
     lambda m: inflect(", ".join(digits_words(m[g]) for g in "abc"), _tag(m))),
    (re.compile(r"(?<!\d)(?P<a>1800) (?P<b>\d{3}) (?P<c>\d{4})" + SUFFIX_WRITTEN),
     lambda m: inflect(", ".join(digits_words(m[g]) for g in "abc"), _tag(m))),
    (re.compile(r"(?<!\d)(?P<d>\d{1,2})[/.-](?P<m>\d{1,2})[/.-](?P<y>\d{4})(?!\d)" + SUFFIX_WRITTEN), _date),
    (re.compile(rf"\$(?P<amt>{NUM})(?: (?P<scale>(?:லட்ச|கோடி|மில்லிய|பில்லிய|டிரில்லிய)\S*))?" + SUFFIX_WRITTEN), lambda m: _money(m, "டாலர்")),
    (re.compile(rf"(?:₹|ரூ\. ?|Rs\.? ?)(?P<amt>{NUM})(?: (?P<scale>(?:லட்ச|கோடி)\S*))?" + SUFFIX_WRITTEN),
     lambda m: _money(m, "ரூபாய்")),
    (re.compile(rf"(?P<amt>{NUM}) ?%" + SUFFIX_WRITTEN), lambda m: f"{_number(m['amt'])} {inflect('சதவீதம்', _tag(m))}"),
    (re.compile(rf"(?P<amt>{NUM}) ?(?P<unit>{UNIT_ALT})" + SUFFIX_WRITTEN + "(?![\u0b80-\u0bff])"),
     lambda m: f"{_number(m['amt'])} " + inflect(UNIT_OF[m["unit"]], _tag(m))),
    (re.compile(r"(?P<n>\d+)-?(?:வது|ஆவது)"), lambda m: sandhi(to_words(int(m["n"])), "ஆவது")),
    (re.compile(r"(?P<n>\d{4})-?(?:ஆம்|ம்)(?= ஆண்டு)"), lambda m: sandhi(to_words(int(m["n"])), "ஆம்")),
    (re.compile(rf"(?P<amt>{NUM})" + SUFFIX_WRITTEN), lambda m: inflect(_number(m["amt"]), _tag(m))),
]


def normalize(text: str) -> str:
    for pattern, render in RULES:
        text = pattern.sub(render, text)
    return text


def main() -> None:
    rows = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({"id": r["id"], "prediction": normalize(r["input"])}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
