# Gold adjudication brief (fresh real-text sets)

You write the reference ("gold") reading for Tamil sentences used to evaluate a text-normalization-for-TTS model.
The task: rewrite written Tamil so every figure (numbers, money, %, dates, times, ordinals, years, units, ranges,
fractions, scores, codes, phone/train numbers, symbols attached to figures) becomes spoken Tamil words in one house
style, and **nothing else changes**.

## The house style is the only authority
Read `competition/tamil_tn/style_guide.py` in full (INSTRUCTION, CONVENTIONS, EXAMPLES) before starting, and follow
CONVENTIONS exactly, even where you would personally prefer another reading. For worked examples of finished gold,
read `competition/tamil_tn/data/wild4.jsonl` (fields `input`, `output`, `accept`). Number words, sandhi and suffix
forms come from `competition/tamil_tn/numwords.py`; you may run it
(`C:/Users/naazi/AppData/Local/Temp/tamil_venv/Scripts/python.exe`, set `PYTHONIOENCODING=utf-8`, run from the
`competition/tamil_tn` folder: `from numwords import to_words, inflect, sandhi, attributive, digits_words, decimal_words`)
to get exact word forms instead of writing them by hand. Prefer computing forms with it.

## Per item
Each chunk row has `input`, a `draft` from another model (may be wrong or empty), a `verifier` flag (`pass`, or
`FAIL: reason` when the draft's figure values do not match the input), and `words_changed` (input words, other than
figures, that the draft dropped or altered). Treat the draft as a suggestion only.

Write the gold yourself:
1. Every figure read per CONVENTIONS with the right value; case suffixes, ordinals and verbs attached per the rules.
2. Every other character copied exactly: spelling (even nonstandard or Sri Lankan), Latin words, punctuation,
   spacing, typos in the source. Do not fix, translate, transliterate or expand anything that is not a figure.
3. If a figure is genuinely ambiguous even with full context, choose the most likely reading as `output` and put
   the other plausible reading(s) in `accept`. Also put in `accept` any reading that CONVENTIONS explicitly allows
   as an alternative. Do not pad `accept` with near-duplicates; rule-based alternatives (detached suffix, separator
   kept, etc.) are added automatically later.
4. Set `skip: true` (with a reason) only when the input is broken beyond a fair reading: garbled text, the figure
   is part of a URL/email/markup, a list of numbers with no sentence, or the sentence cannot be read aloud at all.
   Expect under 3% skips.

## Output
Write one JSON line per input row, same order, to the output file named in your task:
`{"id": ..., "output": <gold>, "accept": [..], "skip": false, "note": "<short reason if you changed the draft or skipped>"}`
Keep `note` empty when the draft was right as is. Use `ensure_ascii=False`.

When done, run the check script named in your task, fix every row it flags (or justify it in `note`), and return a
short summary: rows, how many drafts you changed, skips, and anything in CONVENTIONS you found unclear or
contradictory (with item ids). Do not edit any other file.
