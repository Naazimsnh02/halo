# Tamil TN v6 plan: review of v5 and the route to near-zero limitations

Scope: analysis only. Nothing was trained, no paid API was called, no existing file was changed.
Every number below was computed from the files in this folder (v5 seed-1 predictions for real text, seeds 1-3
for synthetic) or read from `runs/final_v5/`. Scratch scripts are in `%TEMP%\v6an\` (`miss.py`, `diff.py`,
`cnt.py`, `cnt2.py`, `aud*.py`, `cmp*.py`, `ver.py`, `guard.py`), outside the repository.

## 0. What the evidence says

1. **v5's real-text misses are a coverage problem, not a capacity problem.** 66 of the 75 real-text misses
   (wild 15, wildtest 7, wild3 20, wild4 33) fall on input patterns that have zero rows in `data/train.jsonl`.
   7 are wrong values, 2 are a garbled source or a wrong gold. On templates it has seen the model is at 99.1 /
   99.6, and 6 of those 21 misses are label noise in the generator (section 1.4).
2. **The largest single cause is that training never shows a Latin token surviving.** 923 of 12,000 training
   inputs hold a Latin letter; the output keeps it in 0. The only Latin tokens in training are `US$`, `kg`,
   `km`, `Rs`, `C`, `mm`, `X`, `x`, `cm` (9 types), all of which are rewritten. The model learned "Latin means
   rewrite". Over the four real sets it matches 21 of 41 rows with Latin letters (51%) against 687 of 742
   without (92.6%).
3. **wild4 is lower than the other sets mainly because of its mix.** wild4 has 23 rows with Latin letters
   (12.2%); wild has 7 of 255, wildtest 5 of 150, wild3 6 of 189. Without those rows wild4 is 143/166 = 86.1%.
4. **The wild3-guided fixes did not transfer.** `runs/final_v5/eval3_v3.txt` and `eval3_v4.txt`: wild3 went
   79.4 -> 87.3 (v4) -> 89.4 (v5), while wild4 went 85.2 (v3) -> 82.5 (v4, v5). Patching the generator
   against one 189-item set buys that set, not the distribution. wild3 can no longer be reported as a test.
5. **The headline frontier comparison is not sound as it stands.** 10 of Kimi's 20 wild4 misses and 10 of its
   18 wildtest misses differ from gold only by a detached particle left apart (`தொண்ணூற்றாறு இல்` for
   `தொண்ணூற்றாறில்`). That rule is not in `style_guide.py` CONVENTIONS, v5 was trained on it, and the gold
   accepts the detached form in 1 of 40 such items. With that reading accepted Kimi is 179/189 = 94.7% on
   wild4 and about 142/150 = 94.7% on wildtest, against v5's 82.5% and 95.3%. The claim "beats a frontier
   model on real text" is not supported by this data; "matches it on wildtest, trails by 12 points on wild4"
   is.
6. **The faithful metric is both too strict and too lenient** (section 2.1). Cricket's 18.3% faithful is an
   artifact: the values are right in 237 of 300 items (79.0%).
7. **A deterministic layer is worth building.** A 60-line value check flags all 3 wrong-value misses on wild4
   and 7 of the 11 true wrong values on real text; a naive copy guard fixes 9 real misses and breaks 2.

## 1. Failure analysis

### 1.1 wild4: the published taxonomy reproduces, but two families are mislabelled

The counts (8 / 8 / 7 / 4 / 3 / 3 = 33) reproduce. Regrouped by root cause:

| Root cause | n | Items | Training coverage |
|---|---|---|---|
| Latin token transliterated or expanded | 8 | 0004 NME, 0055 GE, 0056 GE, 0059 BNSF, 0072 X, 0073 HP, 0077 MG, 0115 N.J. | 0 of 923 Latin rows keep a Latin token |
| Suffix attachment on forms never trained | 7 | 0016, 0027, 0033, 0035, 0042, 0053, 0178 | 17 glued suffix types in training; `லிருந்து` 0 rows, `ற்கான`/`க்களை` 6 rows in all |
| Hyphen or slash meaning | 7 | 0006 (49/1), 0009, 0011 (9/11), 0012 (8-17), 0019 (13-21), 0109, 0179 | see 1.3 |
| `யுஎஸ்$` | 4 | 0057, 0058, 0064, 0068 | `US$` 231 rows, `யுஎஸ்$` 0 |
| Wrong value | 3 | 0127 (920 -> 9200), 0128 (1960 -> 1900), 0170 (`20,1954`) | `,` with no space before a year: 0 rows |
| Time formats | 2 | 0041 (`± 00:00 ஐ`), 0044 (`10:00:00க்கு`) | `±` 0, `hh:mm:ss` 0, `+hh:mm` 0 |
| Number morphology | 2 | 0186 (`அறுநூற்றாம்` for `அறுநூறாம்`), 0000 (`1-3/8`) | `நூறாம்` 0 rows, mixed fractions 0 |

Corrections to the published version:
- "Clock times without மணி" is one item, not three. 0042's only difference is `1995 லிருந்து` left detached
  (the 08:30 reading is right). 0044's gold inserts `மணி` that the source does not have, while the same
  review removed an inserted `மணி` from 0040; v5's `இரவு பத்துக்கு` follows the house rule "read as written".
- "Suffix/sandhi slips" hides two different things: forms the generator never writes (0033, 0035, 0042, 0178,
  0027), and copy infidelity on non-figure words (0016: `பௌஸ்ச்ச்` respelled, `சாம்பியன்ஷிப் இல்` merged).
- 4 of the 33 are accept-list inconsistencies rather than model errors (0035, 0042, 0044, 0053): wild4 would
  be 160/189 = 84.7% with consistent accepts.

### 1.2 The other real sets

**wild3 (20 misses).** Slash meaning 4 (0007, 0010 launch pad `1/5` read as a fraction; 0012 bowling figures
`4/9`; 0032 train pair `22671/22672` read with முதல்). Letters glued after a number 4 (0022, 0040 `இ20ப`;
0035 `இருபது20` left with digits; 0043 `Nf3 Qf6`). UTC offsets 3 (0051, 0053, 0057). Unit word changed 3
(0055 `கிராம்` -> `கிலோ`, 0151 `கிலோகிராம்` -> `கிலோ`, 0160 `செல்சியசு` -> `செல்சியஸ்`). One each: year span
value (0016 `2021-22` -> 2), `US$1,139.9 -ஆக` (0071, decimal dropped and `-` read as minus), Latin `N-O`
(0084), `0-1` chess result read as a range (0133), `ஆகும்` merged (0138), garbled source `.மீட்டர்` (0131).

**wildtest (7 misses).** `2016-வரை` hyphen kept (0013); `ரூபாய் 5000 முதல்` currency moved after the number
(0022; `ரூபாய்` before a digit: 0 training rows); `71% ஆகும்` merged (0037); `°F` -> invented
`பைரன்சாயஸ்` (0113; `°F` 0 rows); stray Latin `r` inside a Tamil word transliterated (0139); `CO2` left as
digits (0143, and the gold itself expands it to `கார்பன் டை ஆக்சைடு`); `நெடுஞ்சாலை -7` read as minus (0145).

**wild (15 misses).** Units and spellings normalised 5 (0087 `கி.` -> `கிலோ`, 0179 `கிலோகிராம்` -> `கிலோ`,
0182 `159k` -> `கிலோ`, 0188 and 0250 `மீற்றர்` -> `மீட்டர்`). Latin 2 (0028 GNI, 0234 AS-202). Wrong value 3
(0047 `31.0` -> 30, 0095 `2,151,400`, 0125 `1502-04`). `லிருந்து` 1 (0018), `ஆகும்` merged 1 (0183),
`நூறாம்` plus `UK` 1 (0202), inserted `மணி` 1 (0088), `ம1  7.` 1 (0249).

All 75 by root cause: Latin 13, suffix attachment 13, hyphen/slash 13, units outside the trained seven 9,
wrong value 7, currency 6, time/UTC 6, `ஆகும்` 3, number morphology 3, source or gold 2.

Difficulty rises with the number of figures: one figure 93.6% (n=422), two 89.8% (n=274), three 77.0% (n=87).

### 1.3 What training does and does not contain (12,000 rows of `data/train.jsonl`)

| Pattern | Rows | Consequence |
|---|---|---|
| Latin token kept in the output | 0 | every Latin token is rewritten |
| `data/wiki_identity.jsonl` rows with Latin | 13 of 4,000 (digits: 0) | the copy-only rows teach nothing about Latin, or about a digit-free `-` or `/` (36 rows) |
| Score `a-b` with a < b | 0 (371 with a >= b; ranges: 157 with a < b) | `make_score` draws `b = randint(0, a)`, so order alone separates score from range: `13-21` is read as a range |
| Hyphen before a number that is not a minus | 0 (84 rows read `மைனஸ்`, 54 with a spaced hyphen) | `- 45` and `-7` are read as minus |
| Slash that is not a d/m/y date or a fraction | 0 (season `1947/48` 0, address, pad, `9/11`, train pair) | every other slash becomes `…இல்` |
| Cricket (`விக்கெட்`) | 0 by design | section 1.5 |
| Figure followed by ` ஆகும்` | 0 (detached ` ஆக`: 192, merged in gold) | hand split: 18 of 18 such items merged (`நான்காகும்`) |
| `லிருந்து` after a figure | 0 | `ஒன்பதலிருந்து`, left detached |
| Glued suffix types | 17 | the four real sets hold 28 types, 17 unseen |
| `நூறாம்` | 0 | model applies the oblique stem (`நூற்றில்`) to `ஆம்` |
| `±`, `hh:mm:ss`, `+hh:mm` | 0, 0, 0 | 4 of 4 real items with `±` or `+hh` missed |
| Clock time not followed by `மணி` | 0 (`templates_llm.py` forces மணி after every time) | `மணி` inserted (wild-0088) |
| `ரூபாய்` before the figure | 0 | currency moved (wildtest-0022, synthetic tn-1004-000030) |
| `யுஎஸ்$` | 0 | 4 wild4 misses |
| Month spellings `சனவரி`, `சூன்`, `திசம்பர்`, `மார்ச்சு`, `செப்டெம்பர்`, `ஒக்டோபர்` | 0 each | `MONTH_VARIANTS` has 5 entries |
| Units | 7 (`UNITS`), 1,409 of 6,025 templates | `கிராம்`, `கிலோகிராம்`, `°F`, `K`, `மீற்றர்` collapse to the nearest trained unit |
| Unseparated integers of 6-9 digits | 217 | 7-9 digits: 2 of 25 missed in eval; 5-6 digits: 1 of 22 |
| Inputs over 534 characters | 1% (max 733, at most 5 sentences) | long documents are untested and untrained |

Training-mixture facts: replay is 13.2% of rows but about 80% of supervised characters (1,820 rows x 4,478
mean characters against 12,000 x 165). `TRAIN_MIX` gives score 4 of 110 and range 7 of 110. Templates were
all drafted by DeepSeek V4.1 Flash over 8 training domains, with cricket excluded from sports in the prompt.

### 1.4 Synthetic splits (3 seeds)

**infamily + domain: 21 misses in 2,700.**
- 6 are generator label noise. `make_date` swaps in a `MONTH_VARIANTS` spelling with probability 0.15 even for
  a numeric date, so `24.7.1969` has gold `யூலை` with nothing in the input to predict it. All 7 such eval
  items (one more in hand) are missed, and 36 training rows carry the same unpredictable label.
- 5 are `25-8 புள்ளிகளுடன்` read as a range. Score items with `புள்ளி`: 5 of 42 missed; other score items 0 of 102.
- 5 wrong values: three long unseparated integers (`749087`, `119083020`, `ரூ.91,00,00,000`) and two short
  year spans (`1408 - 15` -> 1515, `1911 – 20` -> 2000).
- 3 phone slips (a repeated `0` dropped in `0431-0400811`; the last digit lost when a suffix follows). Phone
  is the weakest trained class: 12 of 210 missed.
- 1 dropped word (`எட்ட` before `எட்டு`), 1 `ரூபாய் 2,885ஐ` currency moved.

**hand: 25 misses in 600.** 18 are the `ஆகும்` merge, 3 phone, 2 rupee, 1 variant month, 1 `மி.லி.` read
`மில்லிலிட்டர்` where the house gold says `மில்லி` (the model's reading is the better one). The hand split
is therefore measuring one generator gap, not hand-written difficulty.

**paragraph: 10 misses in 300.** All inherit a single-sentence failure; the sentence `0431-0400811` alone
accounts for 4 misses across infamily and paragraph because paragraphs are sampled from the same 900 rows.
Paragraph items are not independent evidence.

### 1.5 Cricket (held-out class)

300 items, 0 match. Readings chosen: `/` -> fraction form 120, score form 84; `-` -> score form 65, range 23,
fraction 8. The values are right in 237 (79.0%); the 18.3% faithful comes from the suffix on the first number
(`நூற்றேழுக்கு`), which the gold carries on an inserted word (`ரன்களுக்கு`). The gold needs two inserted words
(`ரன்கள்`, `விக்கெட்`) that no instruction or example reveals, so 0 match is fixed by construction and says
nothing about generalization. There are 4 carrier templates, none containing `ரன்` or `விக்கெட்`.

## 2. Evaluation audit

### 2.1 Scorer (`score.py`, `roundtrip.py`)

Too lenient:
- `_unhyphen` glues a word to a hyphenated number: `figures("ஏகே-நாற்பத்தேழு")` is empty, and so is
  `ஏகே-நாற்பத்தெட்டு`. Faithful cannot see a wrong value in any hyphenated code.
- `பத்தரை` is not parsed as a figure, so faithful ignores every half-hour time.
- Faithful ignores digits left in the output: wildtest-0143 (`CO2` untouched) and wild4-0064 (`யுஎஸ்$` kept)
  both score faithful with `digits_left` set.

Too strict:
- Any inflection outside the lexicon drops the figure: `நான்காகும்`, `ஒன்பதலிருந்து`, `அறுநூற்றாம்` parse as
  no figure or a truncated one, so a right value counts as unfaithful (most of the 16 hand items scored unfaithful are `ஆகும்` merges with
  the right value).
- A suffix difference counts as a wrong figure (wild4-0006, 0009, 0011, 0044; all of cricket).
- The same hyphenated code gets no spelling normalisation in `canonical`.

Fixes, as new functions beside the old ones so v1-v5 numbers stay reproducible:
1. Report three figure metrics: `values` (multiset of values only), `faithful` (values plus suffix, current),
   and `unconverted` (digits or symbols left). Count an item value-correct only if `unconverted` is false.
2. Parse `அரை/கால்/முக்கால்` compounds and number + particle compounds (`ஆகும்`, `லிருந்து`, `ற்கான`, plural
   `க்கள்`) in `numwords.lexicon`; restrict `_unhyphen` to a hyphen before a case suffix.
3. Add a `copy` metric: the non-figure tokens of the input appear unchanged in the output. v5 fails it on
   Latin tokens, unit spellings (`மீற்றர்`, `செல்சியசு`) and names (wild4-0016).

Latent, no effect on v5: `join_rows` lists one alternative sentence at a time, so 87 of 300 paragraphs have
valid combinations that are not accepted; 0 of the 10 paragraph misses were caused by it.

### 2.2 Gold and conventions

- **Detached particles.** 40 real items have ` இல்` after a figure; one has an ALT that keeps it apart. Other
  particles (`லிருந்து`, `க்களை`, `ஐ`, `இன்`): v5 misses 7 of 12. Meanwhile the gold keeps `சென்டிகிரேட் ஆக`
  and `சதவீதம் ஆகும்` apart. Decide one rule and apply it mechanically to all four sets and the generator.
  Recommended: the primary gold merges a case suffix onto a figure; the detached form is always an ALT; a
  following verb (`ஆகும்`, `ஆகிய`) never merges, with the merged form as an ALT.
- **Latin policy is inconsistent in the gold.** Kept: GE, HP, NME, BNSF, MG, CO (ALT), N-O. Rewritten:
  `US`/`A` in currency, `C`/`F`/`k`/`nm` units, `x`, Roman numerals (wildtest-0095, wild4-0132), and CO2
  expanded to a chemical name (wildtest-0143). Write the rule down (section 3, F1) and re-derive the gold.
- **`மணி`.** wild4-0044 inserts it, wild4-0040 had it removed. One rule: never insert.
- **`மி.லி.` -> `மில்லி`** in `UNITS` is wrong aloud; make it `மில்லிலிட்டர்` with `மில்லி` as an ALT.
- **Numeric-date month variants** (section 1.4): a bug, remove.
- **Cricket**: needs an explicit convention line in the system prompt or it cannot be scored on match.
- The gold was drafted by DeepSeek V4.1 Flash and corrected by one reviewer model; wild4's log shows 53
  changed items of 190. Any model sharing DeepSeek's habits gets a head start, and DeepSeek is also a
  compared model (92.0% on wildtest) and the drafter of all 6,025 templates.

### 2.3 Leakage and statistical power

- No direct leakage: 0 real inputs appear in `train.jsonl` or `wiki_identity.jsonl`; 3 digit-masked duplicate
  groups exist inside the sets (8 items).
- Adaptive leakage is real: wild and wild3 shaped the generator, wild4 was used once for selection. Only
  wildtest (150 items) is still clean, and its 95% interval is 90.7-97.7.
- Intervals are wide: wild4 156/189 is 76.5-87.3; all real text pooled, 708/783, is 88.2-92.3. Paired tests:
  v5 against Kimi on wild4 is 12 against 25 discordant items (McNemar p = 0.047, before the accept fix);
  on wildtest 15 against 4 (p = 0.019, also before the fix). GSM8K 182/200 is 86.2-94.2 with 7 items lost
  and 7 gained against base, so "equal to base" means "within about 4 points".
- All four sets are Tamil Wikipedia, sampled by a regex class (`kind` in `data/*_candidates.jsonl`), so the
  class mix is chosen, not natural, and there is no news, notice or message text at all.

### 2.4 A test set that can carry the claim

Size, from the binomial interval: at 95% accuracy a half-width of 1 point needs 1,825 items and 0.5 points
needs 7,300; at 98% it is 753 and 3,012. Target: **3,000 test items** plus a separate 1,000-item development
set, which also gives 150-300 items per stratum for per-family numbers.

Sources, each a fixed share, each stratified into "natural sample" (sentences with any digit, taken at random)
and "class-stratified" (the current regex classes), reported separately:
- Tamil Wikipedia (new articles, disjoint by title from all existing candidates): 25%.
- News: business, sports including cricket, weather, courts, politics, from at least three outlets with
  different house spellings (Indian and Sri Lankan): 30%.
- Government notices and gazette-style text (tender amounts, G.O. numbers, dates, phone lines, addresses): 15%.
- Message-style text: bank and delivery alerts, OTPs, appointment reminders, code-mixed Tamil-English: 15%.
- Long-form: 150 documents of 10-40 sentences, scored per document and per figure: 10%.
- Robustness copies of 5% of the above with controlled noise (section 3, F12).

Gold without drafter bias:
1. Two independent drafts per item from different sources, neither a compared model nor the template drafter:
   one from the deterministic reader (`rule_baseline.py` extended, which has no stylistic preference), one
   from a human or from a model family excluded from the comparison.
2. A native-speaker adjudicator sees both drafts unlabeled and writes the gold. Items where the drafts agree
   and the verifier passes need one human check; the rest get two reviewers. Report agreement.
3. ALT lists are generated by rule from the convention file (detached particle, short second year, `ஆம் தேதி`,
   hyphen kept or dropped, score as two numbers), not typed per item. This removes the inconsistency in 2.2.
4. After the first full comparison, run a blind challenge round: every item where any system disagrees with
   gold goes back to an adjudicator who does not know which reading is gold. Publish the number of golds
   changed.
5. Freeze by hash. The test file is read by one script that prints aggregate metrics only; item-level output
   for the test set is never opened. All error analysis happens on the development set and on wild, wild3,
   wild4, which become development data from now on.

## 3. Plan by failure family

"Addressable" is the count of current misses the fix targets on sets that are now development data. It is an
upper bound, not a forecast; the test of each fix is the fresh development set from 2.4.

**F1. Latin tokens and acronyms (13 real misses; 8 on wild4).**
Root cause: generator gap (0 rows keep Latin). Policy: a Latin token stays exactly as written unless it is
(a) a unit or currency symbol attached to a figure, (b) `x`/`×` between two figures, (c) a Roman numeral
after a name, (d) a letter-digit code, where the letters stay and only the digits are read (`CO2` -> `CO
இரண்டு`, `E6` -> `E ஆறு`). Never transliterate, never expand.
Fix: add a `latin` carrier family to `generator.py`: acronyms, company names, initials (`N.J.`), chemical
formulas, chess moves, in sentences with and without figures; put Latin-bearing sentences into
`wiki_identity.jsonl` (now 13 of 4,000) from a Latin-rich Wikipedia sample; add `kind: latin` rows to
`TRAIN_MIX` at about 8%. Add the deterministic copy guard (F11) as a backstop.
Verify: Latin stratum of the new development set; `copy` metric at 100% on Latin tokens.
Expected: the Latin-row gap (51% against 92.6%) should close; on wild4 that is up to 8 items (+4.2 points).

**F2. Hyphen and slash meaning (13 real misses, 5 synthetic, all of cricket).**
Root cause: generator gaps that make surface order a shortcut. Fixes in `generator.py`:
- `make_score`: draw both orders (loser first, `13-21`, `2-6 2-6`, `0-1`), sets of several scores, and the
  `புள்ளி` carriers that now fail 5 of 42; raise score in `TRAIN_MIX` from 4.
- New non-range hyphens: list dash before a count (`பஜனை - 45 கீர்த்தனைகள்`), road and route numbers
  (`நெடுஞ்சாலை -7`), month-year spans (`ஜனவரி 1953-ஜனவரி 1961`), names with a hyphenated number (`8-17`).
  Keep the minus reading only with a temperature unit or an explicit sign context.
- New slash classes: season `1947/48`, address `49/1`, pad or platform `1/5`, paired train numbers, the date
  idiom `9/11`, ratings `5/10`, mixed fractions `1-3/8`, ratios `1:2:4`.
- Every one of these gets contrast pairs: the same figure string in two carriers with two readings, so the
  carrier words are the only cue.
- Cricket: add it to training with a convention line (F3). Hold out formats instead (F13).
Verify: a contrast-pair accuracy metric (both members right) on development data.
Expected: up to 13 real items; synthetic score misses to 0.

**F3. Conventions stated in the prompt.** `INSTRUCTION` names five classes and no conventions; `style_guide.py`
has them but the model never sees it. Keep the short instruction as the default, and also train about 20% of
rows with the full convention block in the system turn, plus optional per-request switches (`cricket`,
`24h`, `currency first`). This lets cricket, `மணி` insertion and currency order be set by the caller instead
of guessed, and makes the with-style-guide comparison apply to v6 too.

**F4. Suffix attachment (13 real misses) and `ஆகும்` (3 real, 18 hand).**
Root cause: 17 suffix types, two detached forms, no following-verb cases. Fix: replace the `WRITTEN_SUFFIX`
table with a morphology generator in `numwords.py`: all case markers and their sandhi variants
(`லிருந்து`, `இலிருந்து`, `உடன்`, `இன்`, `உடைய`, `ற்கு`, `ற்கான`, `க்கான`, `யை`, `வின்`, plural `கள்` plus
case, clitics `உம்`, `ஏ`, `தான்`), each written glued, hyphenated and detached; and verbs after a figure
(`ஆகும்`, `ஆகிய`, `ஆக இருந்தது`) that must stay apart. Add `நூறாம்`, `ஆயிரமாம்`. Extend `roundtrip` to parse
them (2.1). Add letters after a number (`இ20ப`, `எக்ஸ்11ஆர்6.8`, `இருபது20`).
Verify: a suffix-type coverage report (real types unseen in training: now 17 of 28; target 0 on development
data), and the hand split at 100% for `ஆகும்`.
Expected: up to 16 real items and 18 hand items.

**F5. Units, currencies, spellings (15 real misses).**
Fix: `UNITS` from 7 to about 60 (mass, length, area, volume, speed, power, data, temperature including `°F`
and `K`, `பாகை`), each with Latin, dotted-Tamil and full-word written forms. The rule for a unit already
written as a word: copy it, including Sri Lankan spellings (`மீற்றர்`, `செல்சியசு`, `கிலோகிராம்`).
Currency: `யுஎஸ்$`, `US $`, `A$`, `C$`, `£`, `€`, `¥`, `ரூபாய் N`, `உரூபா`, currency word before or after,
kept where the source puts it. All month spellings, only when the month is written in the source (this also
removes the label noise in 1.4).
Expected: up to 15 real items; infamily and domain lose the 6 noise misses.

**F6. Time (6 real misses).** Add times with no `மணி`, `hh:mm:ss`, UTC offsets with `+`, `−`, `±`, durations,
`a.m.`/`p.m.` and `மு.ப`/`பி.ப`. Remove the "always follow with மணி" constraint from `templates_llm.py`.
Rule: never insert `மணி`.

**F7. Wrong values (7 real misses, 5 synthetic, 3 of the phone misses).**
Root cause: reading errors on long digit runs and unusual grouping; this is the one family that more data
will shrink but not remove. Fix in three layers:
1. Data: more unseparated 6-10 digit integers (now 217 rows), Western grouping of 7+ digits, `20,1954`,
   3-digit years in lists, phones with repeated digits and suffixes, short second years across a century.
2. Verifier (F11): values are checked against the input on every output.
3. Repair: on a failed check, re-decode (beam of 4 or 8 samples) and take the first candidate that passes; if
   none passes, splice the deterministic reading of that figure into the model's sentence.
Expected: value errors on real text from 11 of 783 to the verifier's miss rate; target is 0 undetected.

**F8. Long inputs and many figures.** Accuracy falls from 93.6% (one figure) to 77.0% (three). Train on
documents of up to 40 sentences built from real paragraphs with pseudo-labels (F9), and serve long text by
sentence-window chunking with the verifier per chunk. Add the long-form stratum of 2.4. Raise
`max_new_tokens` in `eval_hf.py` above `min(1024, 3 x longest)` for long items.

**F9. Real-text data at scale (the main lever after the generator gaps).**
Pipeline, all filtered by machine checks so no single model's habits become the label:
1. Harvest 200k-500k digit-bearing Tamil sentences from sources disjoint from every test source (by outlet
   and by article title).
2. Label each with v6-candidate and with the extended rule reader. Keep a row only if the two agree on values,
   the verifier passes, and the copy metric passes. Agreements are easy rows; cap them.
3. Disagreements are the hard pool. Sort by pattern signature (the digit-masked figure with two tokens of
   context); for each frequent signature either add a generator rule (preferred: it scales and is exact) or
   send 20 samples to human labelling.
4. Hard-negative mining each round: signatures where the current model fails the verifier or disagrees with
   the rule reader are up-weighted in the next training mix.
Target mix for v6: about 40% generator rows (all families above), 40% verified real-text rows, 10% identity
rows including Latin and digit-free `-` and `/`, 10% contrast pairs; 60k-100k task rows in all.
Verify: learning curve on the development set at 12k, 30k, 60k, 100k rows; stop adding when a doubling moves
match by less than its interval.

**F10. Training choices.** Change one thing at a time against the same development set and 3 training seeds
(v5 has one training run; the 3 "seeds" are eval draws):
- First fix the data (F1-F7) at the current recipe (r32, 2 epochs). The misses are coverage misses.
- Then rank 64 and 128, and 3-4 epochs with the larger set; the long-integer and phone errors are the ones
  that would show a capacity effect.
- Replay: it is 80% of supervised characters. Cap replay answers at about 1,000 characters or sample 600
  rows, and measure GSM8K on the full 1,319-item test split (interval about ±1.5 points at 91%) plus a
  Tamil-language general check, since replay is English only.
- Full fine-tune and Ministral 14B or Mistral Small: only after the learning curve flattens, as a measured
  comparison at equal data. Report accuracy against latency so the choice is explicit.
- Preference or RL training against the checker: last. The verifier used as a filter (F9) and at inference
  (F11) captures most of the benefit with no instability; DPO pairs (passing against failing candidates from
  the same input) are worth one experiment once the verifier's false-alarm rate is under 0.5%.

**F11. Deterministic layer: verifier, copy guard, repair.**
- Value verifier. Build it from the generator's own reading functions: for each figure span in the input,
  the set of legal value sequences (whole number, digit by digit, time, date, scaled, short year); the
  output's figure multiset must be a legal cover. The prototype in `%TEMP%\v6an\ver.py` is far cruder (set
  membership only) and already flags wild4-0127, 0128, 0170, wild-0047, 0095, 0125 and wild3-0071, 7 of the
  11 true wrong values, and 11 of 21 unfaithful synthetic outputs. Its weakness is false alarms: 23 of 708
  correct real outputs (3.2%) and 29 of 783 golds. The production version needs under 0.5% on gold before it
  gates anything; the gold false-alarm list is its regression suite.
- Copy guard. Align output to input; any change to a token with no figure in or next to it is reverted. The
  naive version (`guard.py`, equal-length replacements only) fixes 9 real misses and breaks 2 (Roman numerals,
  which the policy converts) plus 4 synthetic items; with the F1 exceptions it should break none.
- Constrained decoding as an alternative to repair: at each step allow either the next input token (copy) or
  a path in a number-word automaton compiled for the current figure. It guarantees values and copying by
  construction but costs engineering and speed; build it only if verify-and-repair leaves residual errors.
- Report every result twice: model alone, and model plus deterministic layer.

**F12. Noisy input.** Real rows already have messy spacing (166 of 783 have a double space, 22 missed).
Add augmentation to `build_sets.py`: missing or extra spaces around figures and suffixes, full-width and
Tamil digits (`௧௨௩`), `Rs`/`rs`/`INR`, Unicode minus and dashes, zero-width joiners, OCR-style comma and
period swaps, truncated sentences, code-mixed English words. Measure on paired clean and noisy copies and
report the drop.

**F13. Held-out generalization that means something.** Replace the cricket class with held-out formats of
trained meanings (a separator, a suffix form, a unit, a currency symbol never seen in training) and held-out
sources (one news outlet and the message-style text appear only in test). Report these as their own rows.

## 4. External comparison

Systems:
- Deterministic: `rule_baseline.py` as is, the extended reader from F9, and any existing Tamil
  text-normalization grammar that can be found and run.
- Open weights: base Ministral 3 8B, Ministral 14B, a larger Mistral, and the models already in
  `runs/gate_summary.txt` (DeepSeek V4.1 Flash, DeepSeek V4 Pro, Kimi K3.1 Pro, GLM-5.4, gpt-oss-120b,
  Qwen3.8-27B, gemma-3-27b-it), plus any Indic-specialised model available.
- Closed: the current flagship and the current small model from each major closed provider.
- v5 and v6, each alone and with the deterministic layer.

Conditions, every system in each: (A) short instruction only; (B) full convention text plus the five worked
examples; (C) B plus 20 examples drawn from the development set. v6 runs under A and B after F3. The
convention text given to the others must contain every rule the gold enforces: today it omits the
detached-particle merge, the Latin policy and the no-`மணி` rule, which is what cost Kimi 20 items.

Fairness rules: identical items and prompts; greedy or temperature 0; a fixed output-token budget large
enough for reasoning models; one run per system for deterministic settings and three for sampled ones; gold
from the 2.4 process, drafted by none of the compared systems; the blind challenge round applied to every
system's disagreements; paired tests (McNemar) and intervals on every headline difference.

Metrics per system and condition, overall and per stratum: match; `values`; `faithful`; `unconverted`;
`copy`; contrast-pair accuracy; long-document all-figures-correct rate; noisy-input drop; median and p95
latency; cost per 1,000 sentences at list price or measured GPU seconds (v5 reference: 2,083 items in 94 s
on one GPU at batch 64, `runs/final_v5/eval3_v5.txt`).

## 5. Ranking by impact per unit of effort

| # | Action | Effort | Evidence of impact |
|---|---|---|---|
| 1 | Fix scorer and accept consistency; rescore all stored predictions (2.1, 2.2) | small | changes Kimi by 20 items, v5 by 4; makes every later number trustworthy |
| 2 | Latin keep-as-is in generator and identity rows (F1) | small | 13 real misses; 51% against 92.6% |
| 3 | Remove numeric-date month noise; `ஆகும்`; `நூறாம்`; `மி.லி.` (F4, F5 quick parts) | small | 6 infamily/domain, 18 hand, 6 real |
| 4 | Score order, non-minus hyphens, slash classes with contrast pairs (F2) | medium | 13 real, 5 synthetic |
| 5 | Copy guard and value verifier with repair (F11) | medium | 9 real fixed by the naive guard; 7 of 11 wrong values flagged by the prototype |
| 6 | Suffix morphology generator and parser (F4) | medium | 13 real; 17 unseen suffix types |
| 7 | Units, currencies, months, time formats (F5, F6) | medium | 21 real |
| 8 | New development and test sets (2.4) | large | the only way to make any claim; unblocks 9-13 |
| 9 | Real-text pseudo-labelling with verification and hard-negative mining (F9) | large | targets the patterns no one has listed yet; wild3 -> wild4 showed list-driven fixes do not transfer |
| 10 | Conventions in the prompt and switches (F3) | small | cricket, `மணி`, currency order become settable |
| 11 | Long documents and noise (F8, F12) | medium | 77.0% at three figures; no data at all beyond 5 sentences |
| 12 | External comparison (section 4) | medium | the claim itself |
| 13 | Rank, epochs, replay cap, larger model, full fine-tune (F10) | medium | no evidence yet that capacity limits v5 |
| 14 | Constrained decoding; DPO against the checker | large | only for what remains after 5 and 9 |

## 6. Milestones and exit criteria

**M0. Measurement repaired.** Scorer changes in 2.1 merged as new metrics; one written convention file; ALTs
regenerated by rule for wild, wildtest, wild3, wild4; all stored predictions rescored.
Exit: every v5 and Kimi miss on wild4 and wildtest is classified as model error or gold error with no
"inconsistent accept" left; the verifier and scorer pass on 100% of gold rows.

**M1. Fresh data.** 1,000-item development set and 3,000-item test set built per 2.4, test frozen by hash.
Exit: inter-annotator agreement reported; challenge-round process in place; v5 and three external systems
scored on development data to confirm the sets separate systems.

**M2. Generator v6.** F1-F7 implemented with contrast pairs; coverage report regenerated.
Exit: 0 real-text suffix types, units, currency forms or separators in the development set that are absent
from training; generator self-check (verifier on 100k generated rows) at 0 failures; label-noise audit: no
output token that the input and conventions do not determine.

**M3. v6-a (generator only, current recipe, 3 training seeds).**
Exit on development data: Latin-row match within 2 points of non-Latin rows; contrast-pair accuracy at least
95%; hand split at least 99%; infamily and domain at least 99.7%; GSM8K (full test split) within its
interval of base.

**M4. Deterministic layer.**
Exit: verifier false alarms under 0.5% on gold; undetected wrong values on development data 0; copy metric
100% with the layer on; latency overhead reported.

**M5. v6-b (plus verified real text, hard-negative rounds).**
Exit: learning curve flat (a doubling of data moves development match by less than its 95% interval);
development match at least 97% model-alone and `values` at least 99.5% with the layer; three-figure rows
within 3 points of one-figure rows; long documents: at least 95% with every figure right.

**M6. Training ablations.** Rank, epochs, replay cap, larger base, each as a single change over 3 seeds.
Exit: a chosen configuration with the accuracy against latency table; no change adopted without a paired
significant gain on development data.

**M7. One test run and the external comparison.** The frozen test set is scored once for v6 and for every
system in section 4 under conditions A-C.
Exit: v6 with the layer has the highest `values` and match among all systems under the same condition, with
the paired interval excluding zero against the best external system; if it does not, the report says so and
the item-level analysis is done on development data only, followed by a new test set for any further round.
