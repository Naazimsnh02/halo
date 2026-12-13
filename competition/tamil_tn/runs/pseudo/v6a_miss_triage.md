# v6-a misses on fresh dev: triage (45 items)

Source: `runs/pseudo/v6a_freshdev_misses.txt`, gold and `accept` lists from `data/fresh_dev.jsonl`, scored with
`score.match_v6`. For each item I compared `canonical_v6(pred)` with the nearest accepted reading, then checked the
difference against `style_guide.CONVENTIONS`, `runs/fresh_gold/ADJUDICATION.md`, `runs/fresh_gold/audit.md` and the
rule-based ALTs in `alts.py`.

Verdicts: **G** means the gold is wrong or too narrow and the prediction is a correct reading. **M** means a model
error that a generator change could fix. **A** means the case is ambiguous or no convention covers it.

| id | verdict | pattern | reason | proposed accept (G) |
|---|---|---|---|---|
| fresh-0012 | M | alnum code, multi-segment | `M2010J19CI`: digits read digit by digit (an accepted reading), but the letters `CI` are split into `C I`, so source letters are not copied | |
| fresh-0022 | M | Roman numeral after a name | `அப்பாஸ் III` left as `III`. The conventions say Roman numerals are read as numbers (மூன்று) | |
| fresh-0033 | M | Roman numeral after a name | `ஜார்ஜ் VI` left as `VI` (should be ஆறு) | |
| fresh-0035 | M | formula: minus sign | `Sn−2` -> `Sn−இரண்டு`: the explicit `−` is kept as a symbol, not read as மைனஸ் | |
| fresh-0044 | G | C2 merged verb after a two-word unit | `8.35 கிலோ மீட்டர் ஆகும்` -> `...கிலோ மீட்டராகும்`. A merged ஆகும் after a unit is the C2 ALT (fresh-0257 accepts `கிலோமீட்டர்களாகும்`). The ALT rule missed it only because the unit is written as two words | `இந்த ஏரியின் உயரம் முப்பது புள்ளி ஆறு ஐந்து அடி, கரையின் அகலம் பதினொரு அடி (மூன்று புள்ளி ஐந்து மீட்டர்), கரையின் நீளம் எட்டு புள்ளி மூன்று ஐந்து கிலோ மீட்டராகும்.` |
| fresh-0045 | M | copy fidelity: punctuation | figures correct, but the model adds a closing `"` that is not in the source | |
| fresh-0050 | M | `-ந் தேதி` date marker | `7-ந் தேதி` -> `ஏழின் தேதி` (a genitive). ந் is the colloquial ஆம், so it should be ஏழாம் தேதி | |
| fresh-0070 | M | all-figure date, year first (ISO) | `2006-08-14` -> `இரண்டாயிரத்து ஆறு-ஆறு-பதினான்கு`: the month is wrong (ஆறு instead of ஆகஸ்ட்) and the date is not read as a date | |
| fresh-0073 | M | parentheses around a figure dropped | `(4/8)`: the bowling figures are read correctly, but the parentheses are dropped | |
| fresh-0081 | M | hyphen + particle after a year | `1991-வாக்கில்` -> `...தொண்ணூற்றொன்றுக்காக் கால்`, which is garbled. Rule: drop the hyphen and keep `வாக்கில்` as a separate word | |
| fresh-0094 | M | PIN code | `சென்னை-600 051` -> `அறுநூறு ஐந்து ஒன்று`: the 0 of 051 is lost, so the value is wrong (gold: digit by digit) | |
| fresh-0104 | M | `-ந் தேதி` date marker | `1-ந் தேதி` -> `ஒன்றின் தேதி` | |
| fresh-0115 | M | plural suffix on round hundreds | `700 களில்` -> `எழுநூற்றுகளில்`. The house form (numwords) is `எழுநூறுகளில்`, as in `...இருபதுகளில்` | |
| fresh-0133 | M | decimal written with a space (`1. 5`) | first `1. 5` -> `ஒன்று. ஐந்து` (no புள்ளி); the second occurrence is right | |
| fresh-0144 | M | copy fidelity: abbreviation | `நவ. , 29`: the model expands `நவ.` to `நவம்பர்` and drops ` .`. That is not a figure and must be copied | |
| fresh-0161 | M | spaced hyphen + case ending | `2010 - உக்குப்` -> made-up range `2010 முதல் 2011க்குப்`: the value is wrong | |
| fresh-0168 | M | copy fidelity: source spacing | the model joins `முன்னிலை யில்` into `முன்னிலையில்`. That word is not a figure | |
| fresh-0189 | A | open-ended span `(date - )` | `(1955.11.02 - )`: gold keeps the dash, the model reads `முதல்`. No convention covers a dash with no second figure. முதல் ("since") is a defensible spoken reading, and the date itself is right | (optional) `...நவம்பர் இரண்டு முதல் )` / `...இரண்டாம் தேதி முதல் )`, if the adjudicator adopts a lifespan rule |
| fresh-0191 | M | formula: power of ten + unit | `10−6 F` -> `பத்து மைனஸ் ஆறு பூஜ்ஜியம்`: F is misread as 0, so the value is wrong. The model also rewrites `(µF)` and `பக்கோ` | |
| fresh-0228 | M | formula: minus in a unit exponent | `m−1` -> `m−ஒன்றாகும்`: `−` is kept and `m` is not read (gold: மீட்டர் மைனஸ் ஒன்று; merged ஆகும் is already accepted) | |
| fresh-0247 | M | parentheses dropped | `E2(x)` -> `E இரண்டு x`: the code is read correctly, but the parentheses are lost | |
| fresh-0257 | M | copy fidelity: plural dropped | `52 கிலோமீட்டர்கள் ஆகும்` -> `கிலோமீட்டராகும்`: கள் is dropped. The merged form `கிலோமீட்டர்களாகும்` is already accepted | |
| fresh-0265 | M | formula: `= −1` | `x2 = −1` -> `x இரண்டு பூஜ்ஜியம்`: `= −1` is replaced by a zero, so the value is wrong | |
| fresh-0276 | M | train number, new carrier | `ரயில் எண். 56548` read as a cardinal. Train numbers are read digit by digit. The generator only draws 10001-22999, with express/வண்டி எண் carriers | |
| fresh-0283 | M | `ந் தேதி` date marker | `1ந் தேதி` -> `ஒன்றன் தேதி` | |
| fresh-0293 | M | decimal with a space (`2. 30`) | `2. 30 கோடி` -> `இரண்டு புள்ளி முப்பது`. Decimal places are read digit by digit (மூன்று பூஜ்ஜியம்) | |
| fresh-0301 | M | copy fidelity: source typo fixed | `பக்கோ` -> `பிக்கோ` (not a figure). Note: the model's `ஃபராட்` for `F` is a correct reading of the unit, and the gold's `பாரட்` is narrow. Add a ஃபராட் ALT (also in 0191), but this row still fails on பிக்கோ | |
| fresh-0303 | M | copy fidelity: broken glyphs | `ெரயில்` (dangling vowel sign) rewritten as `எரயில்`. The figures are all correct | |
| fresh-0320 | M | 24/7 idiom | `7/24` -> `இருபத்து நான்கில் ஏழு` (read as a rating, "7 out of 24"). It means round-the-clock (gold: ஏழு இருபத்து நான்கு) | |
| fresh-0326 | M | figure inside a Latin name | `(Freedom 251)`: 251 is left as digits. C3 copies the Latin word but still reads the figure | |
| fresh-0340 | M | approximate count range | `கொத்தமல்லி 4-5,` -> `நான்கு-ஐந்து`. A range takes முதல்; the dash-kept reading is not an ALT for முதல் ranges | |
| fresh-0345 | M | decimal range, `.0` | `5.5-6.0` -> `ஆறு பூஜ்ஜியம்`: புள்ளி is dropped, so the value is wrong (6 0) | |
| fresh-0355 | M | partly spelled amount (`கோடியே`) | `ரூ. 98 கோடியே 88 லட்சம்` -> `கோடி`: the source word கோடியே is changed | |
| fresh-0356 | M | list dash after a date read as a range | `நவம்பர் 29 1978 - சூறாவளி…`: a date-list separator becomes `முதல்`. Under C9 a list dash stays | |
| fresh-0362 | M | all-figure date with spaced dots | `13. 2. 2018` -> `பதின்மூன்று இரண்டு இரண்டாயிரத்து பதினெட்டு`. It should read as a date (…ஆம் தேதி பிப்ரவரி …) | |
| fresh-0370 | M | parentheses dropped + Latin scale word | `($463 million)`: parentheses dropped and `million` translated to `மில்லியன்`. The Latin word should be copied | |
| fresh-0372 | M | unit mmHg missing | `30-40mmHg` -> `மில்லிமீட்டர் கனட்`, which is nonsense (gold: மில்லிமீட்டர் பாதரசம்) | |
| fresh-0386 | M | Roman numeral (year in parentheses) | `(MDLXVIII)` is left as letters. The conventions say Roman numerals are read; gold has ஆயிரத்து ஐநூற்றறுபத்தெட்டு | |
| fresh-0406 | M | short hotline numbers | `1996 மற்றும் 1933 என்ற தொலைபேசி இலக்கங்களுக்கு` read as years. Phone numbers are read digit by digit | |
| fresh-0419 | M | copy fidelity: mojibake | `செல்சியஸýம்` rewritten as `செல்சியஸ்யம்`. The figures are correct | |
| fresh-0432 | M | `-ந் தேதி` date marker | `17-ந் தேதிக்கு` -> `பதினேழின் தேதிக்கு` | |
| fresh-0435 | M | 3-digit points score read as a range | `206-211 என்ற புள்ளிகள் கணக்கில்` -> `முதல்`. It is a score (…க்கு …). The score generator only draws numbers up to 50 | |
| fresh-0439 | A | hyphenated triples | `3-4-5, 5-12-13`: gold keeps the hyphens, the model reads a flat list. No convention covers a-b-c with hyphens. The flat list also loses the grouping into triples, so I would not accept it | |
| fresh-0476 | M | formula: + / − operators | `x3 + 2x2 − 7x + 4` -> Latin `plus`/`minus`. These should be பிளஸ்/மைனஸ் | |
| fresh-0489 | M | comma pair read as a range | `5,6 மாதங்கள்` -> `ஐந்து முதல் ஆறு`. The conventions say a comma between figures is a pause (ஐந்து, ஆறு) | |

## Summary

**Counts:** 1 G, 42 M, 2 A (45 items).

- **G (1):** fresh-0044. The C2 merged-verb ALT was not generated because the unit is written as two words (`கிலோ மீட்டர்`). Adding the accept above makes it a match. Fixing the cause in `alts.c2_sites`/`loose_pairs` (a multi-word unit before ஆகும்) would also catch any test items like it.
- **Gold-narrowness note (no verdict change):** fresh-0191 and fresh-0301 should also accept `ஃபராட்` for `F`. Neither prediction matches anyway, because of other errors.
- **A (2):** fresh-0189 (open-ended `(date - )`) and fresh-0439 (hyphenated triples). These need a ruling before anything is added.

Fixing only the G item raises v6-a's fresh-dev score by 1 item (0.2 points on 497). Almost all of the gap is real model error.

### M patterns, ranked by count, with generator suggestions

| # | pattern (items) | n | generator today | suggestion |
|---|---|---|---|---|
| 1 | Copy fidelity of non-figure text: the model "fixes" the source (0045, 0144, 0168, 0257, 0301, 0303, 0419) | 7 | No family. Carriers are all clean | Add a noise pass over about 5% of carriers (about 1,500 rows) in every class: unbalanced quotes, split words (`முன்னிலை யில்`), abbreviated months (`நவ.`, `ஜன.`, `செப்.`), typos (`பக்கோ`), dangling vowel signs and mojibake (`ý`), plural units before ஆகும். The target copies them verbatim. This is the biggest family and it does not depend on numbers |
| 2 | Formulas: minus/plus/equals and powers of ten (0035, 0191, 0228, 0265, 0476) | 5 | None. `−` appears only in temperature and UTC offsets | New `formula` maker (about 800 rows): `x2 = −1`, `Sn−2`, `ax2 + bx − c`, `10−6 F`, `m−1`, `s−1`. Read `−`/`+` as மைனஸ்/பிளஸ் (never in Latin script), keep `=`, Latin variables and brackets. Read the unit after a power of ten (F -> ஃபராட், m -> மீட்டர்) |
| 3 | Range / score / list confusion (0161, 0340, 0356, 0435, 0489) | 5 | Range and score families exist; `make_contrast` has a `dash` kind; score values go up to 50 | About 800 rows: 3-digit point scores with `என்ற புள்ளிகள் கணக்கில்`; comma pairs `5,6 மாதங்கள்` -> `ஐந்து, ஆறு` (in contrast with thousands commas); a date-list dash `date - event` kept; small-count ranges after a noun with no unit (`4-5,` -> முதல்); a spaced `- உக்கு` case ending |
| 4 | `-ந் தேதி` / `ந் தேதி` date marker (0050, 0104, 0283, 0432) | 4 | `make_date` has marks ` ஆம் தேதி`, `-ஆம் தேதி`, `ஆம் தேதி`, `ம் தேதி`, but no ந் | Add `-ந் தேதி`, `ந் தேதி`, `-ந்தேதி`, `ந்தேதி` to the mark list, with case endings (`தேதிக்கு`, `தேதியன்று`), with and without a month (about 600 rows). This is a cheap, high-yield fix |
| 5 | Roman numerals (0022, 0033, 0386) | 3 | None (0 templates, no maker) | New `roman` family (about 600 rows): a regnal name + I to XX (`ஜார்ஜ் VI`, `போப் … III`, `எலிசபெத் II`, `மார்க் II`), and a year with its Roman form in parentheses (`1568 (MDLXVIII)`) |
| 6 | Parentheses around a figure dropped (0073, 0247, 0370) | 3 | No template has a figure inside parentheses | In `_fill`/`attach`, wrap about 5-8% of figures (with their unit or currency) in parentheses, e.g. `(4/8)`, `($463 million)`, `E2(x)` (about 1,000 rows). Also keep Latin scale words (`million`) as Latin when the source writes them so |
| 7 | Decimals with a space or a trailing `.0` (0133, 0293, 0345) | 3 | `rand_decimal` never writes `a. b`; ranges are whole numbers | Write about 10% of unit/money/cardinal decimals as `1. 5`, `2. 30`, and add decimal ranges `5.5-6.0` (about 400 rows) |
| 8 | Digit strings read as cardinals: train number, hotline, PIN (0094, 0276, 0406) | 3 | Train numbers are 10001-22999 with express carriers only; phone numbers are 10/11-digit and 1800 only; no PIN codes | Train carriers `ரயில் எண்.` over 10000-99999; short hotlines (`1996`, `1933`, `108`, `1077`) in `…என்ற தொலைபேசி இலக்கங்களுக்கு`; PIN codes `சென்னை-600 051` / `600051` read digit by digit (about 500 rows in all) |
| 9 | All-figure dates in other shapes (0070, 0362; also the date in 0189) | 2 | `make_date` writes only `dd/mm/yyyy` and similar, day first, with no spaces | Add year-first `YYYY-MM-DD` / `YYYY.MM.DD` and spaced `13. 2. 2018` (about 400 rows) |
| 10 | Alphanumeric codes and Latin product names (0012, 0326) | 2 | `read_code` exists (544 `latincode` templates), but codes are short (CO2, COVID-19) | Add multi-segment model codes (`M2010J19CI`, `SM-G991B`) with letter blocks kept intact, and Latin names with a separate number (`Freedom 251`, `(Galaxy S 21)`) (about 400 rows) |
| 11 | Hyphen + particle after a year (0081) | 1 | `POSTPOSITIONS` has வரை/முதல்/மேல்/பிறகு/பின்னர்/முன்பு/வரையிலான | Add `வாக்கில்`, `அளவில்`, `காலத்தில்` (about 150 rows) |
| 12 | Unit mmHg (0372) | 1 | Not in `UNIT_TABLE` | Add `mmHg` -> மில்லிமீட்டர் பாதரசம் and `F` -> ஃபராட் (about 100 rows) |
| 13 | Partly spelled amounts (0355) | 1 | The verifier handles them (`_scaled`); the generator never writes them | `ரூ. 98 கோடியே 88 லட்சம்`, `ரூ.3 ஆயிரத்து 850 கோடி`, with the written scale words copied (about 300 rows) |
| 14 | Plural `கள்` on round hundreds (0115) | 1 | The decade family covers 4-digit years only | Add `700 களில்`, `கி.மு 300 களில்` -> `…நூறுகளில்` (about 100 rows) |
| 15 | 24/7 idiom (0320) | 1 | The slash `idiom` kind has only 9/11 | Add `24/7`, `7/24`, `24x7` read as two plain numbers (about 60 rows) |

Priority by yield per effort: 4 (ந் தேதி, a one-line change), 1 (copy-noise pass), 6 (parentheses wrapper),
5 (Roman), 2 (formulas), 3 (range/score/list contrasts), then 7-10. Families 1, 2, 5 and 6 are wholly new. The
others extend an existing maker.
