# P0 rescore: old and v6 gold, old and v6 metrics

Built by `rescore.py` and `build_report.py` from prediction files already under `runs/`; no model was run.
Gold changes are listed in `data/v6_gold_changes.md`; the old gold is kept in `runs/rescore_v6/old_gold/`.

The v6 gold includes rulings D1 (ordinal `ஆம்` / `ஆவது` kept apart is an ALT) and D2 (the written dash or slash left between
two spoken numbers is an ALT wherever the plain two-number reading is accepted). D3 adds nothing (a train number is read
digit by digit only). D4 is in the v6 canonical form only (`roundtrip.canonical_v6`, metric `match v6`): `யிற்கு` = `ய்க்கு`,
`ிற்கு` = `ுக்கு` (so `த்திற்கு` = `த்துக்கு`, `ஓமிற்கும்` = `ஓமுக்கும்`), `ிற்கான` = `ுக்கான`, `ஃபாரன்ஹீட்` = `பாரன்ஹீட்`.

Metrics. `match`, `faithful`, `digits left` are the old ones, unchanged (`identity_proof.md`). New in `score.py`:
`values` (the multiset of spoken number values equals that of an accepted reading), `unconverted` (a digit, currency
sign, `%` or sign symbol is left that no accepted reading keeps), `copy` (every source word an accepted reading keeps is
kept, in order). `flagged` is `verifier.verify(input, prediction)` failing; it sees the input and the prediction only.

Model runs (base, v2, v3, v5) have three seeds; the real-text rows below are seed 1.
Across seeds: base: match differs by seed: base|wild|old [23, 24]; base|wildtest|old [11, 12]; base|wild3|old [14, 15]; base|wild|new [23, 24]; base|wildtest|new [11, 12]; base|wild3|new [18, 19]. v2: same match count on every seed. v3: match differs by seed: v3|wild|old [238, 239]; v3|wild|new [240, 241]. v5: same match count on every seed.
No v4 prediction files exist under `runs/` (only the text summary `runs/final_v5/eval3_v4.txt`), so v4 is not rescored.
v2 and v3 have no wild4 predictions; Kimi has none for wild3.

## wild (255 items)

| system | match, old gold | match, v6 gold | match v6, v6 gold | faithful, old | faithful, v6 | values, v6 | unconverted, v6 | copy, v6 | digits left | flagged |
|---|---|---|---|---|---|---|---|---|---|---|
| base (Ministral 8B, no adapter) | 23/255 (9.0%) | 23/255 (9.0%) | 23/255 (9.0%) | 47 | 48 | 49/255 (19.2%) | 56 | 131/255 (51.4%) | 56 | 202 |
| v2 | 233/255 (91.4%) | 233/255 (91.4%) | 233/255 (91.4%) | 245 | 244 | 245/255 (96.1%) | 0 | 243/255 (95.3%) | 0 | 8 |
| v3 | 238/255 (93.3%) | 240/255 (94.1%) | 240/255 (94.1%) | 248 | 249 | 249/255 (97.6%) | 1 | 250/255 (98.0%) | 1 | 4 |
| v5 | 240/255 (94.1%) | 241/255 (94.5%) | 241/255 (94.5%) | 248 | 249 | 251/255 (98.4%) | 0 | 249/255 (97.6%) | 0 | 4 |
| Kimi K3.1 Pro (style prompt) | 230/255 (90.2%) | 244/255 (95.7%) | 245/255 (96.1%) | 231 | 245 | 249/255 (97.6%) | 0 | 254/255 (99.6%) | 0 | 6 |

## wildtest (150 items)

| system | match, old gold | match, v6 gold | match v6, v6 gold | faithful, old | faithful, v6 | values, v6 | unconverted, v6 | copy, v6 | digits left | flagged |
|---|---|---|---|---|---|---|---|---|---|---|
| base (Ministral 8B, no adapter) | 11/150 (7.3%) | 11/150 (7.3%) | 11/150 (7.3%) | 39 | 39 | 41/150 (27.3%) | 16 | 82/150 (54.7%) | 16 | 105 |
| v2 | 133/150 (88.7%) | 136/150 (90.7%) | 136/150 (90.7%) | 142 | 143 | 143/150 (95.3%) | 1 | 145/150 (96.7%) | 1 | 4 |
| v3 | 142/150 (94.7%) | 145/150 (96.7%) | 145/150 (96.7%) | 148 | 147 | 148/150 (98.7%) | 1 | 149/150 (99.3%) | 1 | 2 |
| v5 | 143/150 (95.3%) | 144/150 (96.0%) | 144/150 (96.0%) | 149 | 148 | 149/150 (99.3%) | 1 | 149/150 (99.3%) | 1 | 1 |
| Kimi K3.1 Pro (style prompt) | 132/150 (88.0%) | 145/150 (96.7%) | 146/150 (97.3%) | 138 | 147 | 147/150 (98.0%) | 0 | 150/150 (100.0%) | 0 | 2 |

## wild3 (189 items)

| system | match, old gold | match, v6 gold | match v6, v6 gold | faithful, old | faithful, v6 | values, v6 | unconverted, v6 | copy, v6 | digits left | flagged |
|---|---|---|---|---|---|---|---|---|---|---|
| base (Ministral 8B, no adapter) | 15/189 (7.9%) | 19/189 (10.1%) | 19/189 (10.1%) | 39 | 50 | 49/189 (25.9%) | 34 | 111/189 (58.7%) | 34 | 140 |
| v2 | 144/189 (76.2%) | 153/189 (81.0%) | 153/189 (81.0%) | 160 | 168 | 171/189 (90.5%) | 2 | 181/189 (95.8%) | 2 | 12 |
| v3 | 150/189 (79.4%) | 153/189 (81.0%) | 153/189 (81.0%) | 161 | 163 | 171/189 (90.5%) | 3 | 185/189 (97.9%) | 3 | 17 |
| v5 | 169/189 (89.4%) | 171/189 (90.5%) | 171/189 (90.5%) | 176 | 179 | 182/189 (96.3%) | 1 | 184/189 (97.4%) | 1 | 7 |

## wild4 (189 items)

| system | match, old gold | match, v6 gold | match v6, v6 gold | faithful, old | faithful, v6 | values, v6 | unconverted, v6 | copy, v6 | digits left | flagged |
|---|---|---|---|---|---|---|---|---|---|---|
| base (Ministral 8B, no adapter) | 17/189 (9.0%) | 18/189 (9.5%) | 18/189 (9.5%) | 44 | 51 | 52/189 (27.5%) | 41 | 97/189 (51.3%) | 40 | 135 |
| v5 | 156/189 (82.5%) | 158/189 (83.6%) | 158/189 (83.6%) | 176 | 179 | 184/189 (97.4%) | 2 | 180/189 (95.2%) | 1 | 5 |
| Kimi K3.1 Pro (style prompt) | 169/189 (89.4%) | 180/189 (95.2%) | 181/189 (95.8%) | 171 | 182 | 183/189 (96.8%) | 0 | 188/189 (99.5%) | 0 | 6 |

## Four real sets together (v6 gold)

| system | sets | match, old gold | match, v6 gold | match v6, v6 gold | values | copy | unconverted |
|---|---|---|---|---|---|---|---|
| base (Ministral 8B, no adapter) | wild, wildtest, wild3, wild4 | 66/783 (8.4%) | 71/783 (9.1%) | 71/783 (9.1%) | 191/783 (24.4%) | 421/783 (53.8%) | 147 |
| v2 | wild, wildtest, wild3 | 510/594 (85.9%) | 522/594 (87.9%) | 522/594 (87.9%) | 559/594 (94.1%) | 569/594 (95.8%) | 3 |
| v3 | wild, wildtest, wild3 | 530/594 (89.2%) | 538/594 (90.6%) | 538/594 (90.6%) | 568/594 (95.6%) | 584/594 (98.3%) | 5 |
| v5 | wild, wildtest, wild3, wild4 | 708/783 (90.4%) | 714/783 (91.2%) | 714/783 (91.2%) | 766/783 (97.8%) | 762/783 (97.3%) | 4 |
| Kimi K3.1 Pro (style prompt) | wild, wildtest, wild4 | 531/594 (89.4%) | 569/594 (95.8%) | 572/594 (96.3%) | 579/594 (97.5%) | 592/594 (99.7%) | 0 |

On the three sets both have predictions for (wild, wildtest, wild4; 594 items):

| system | match, old gold | match, v6 gold | match v6, v6 gold | values | copy |
|---|---|---|---|---|---|
| v5 | 539/594 (90.7%) | 543/594 (91.4%) | 543/594 (91.4%) | 584/594 (98.3%) | 578/594 (97.3%) |
| Kimi K3.1 Pro (style prompt) | 531/594 (89.4%) | 569/594 (95.8%) | 572/594 (96.3%) | 579/594 (97.5%) | 592/594 (99.7%) |

## Synthetic eval (gold unchanged; three seeds pooled, 1,300 items each)

| system | split | n | match | faithful | values | copy | unconverted | flagged |
|---|---|---|---|---|---|---|---|---|
| base | synthetic | 3900 | 6.1% | 17.3% | 19.7% | 84.0% | 334 | 3035 |
| base | infamily | 1800 | 6.4% | 18.8% | 23.2% | 83.4% | 133 | 1343 |
| base | domain | 900 | 6.6% | 18.4% | 19.0% | 83.4% | 80 | 700 |
| base | class | 300 | 0.0% | 2.7% | 4.0% | 97.3% | 14 | 280 |
| base | hand | 600 | 9.8% | 26.0% | 26.5% | 90.0% | 55 | 424 |
| base | paragraph | 300 | 1.0% | 2.0% | 3.0% | 63.3% | 52 | 288 |
| v2 | synthetic | 3900 | 74.6% | 82.3% | 87.2% | 99.6% | 9 | 123 |
| v2 | infamily | 1800 | 82.9% | 84.4% | 89.7% | 99.7% | 2 | 26 |
| v2 | domain | 900 | 83.0% | 84.2% | 88.1% | 99.7% | 3 | 18 |
| v2 | class | 300 | 0.0% | 79.3% | 79.3% | 100.0% | 0 | 51 |
| v2 | hand | 600 | 83.0% | 85.7% | 90.8% | 99.8% | 1 | 8 |
| v2 | paragraph | 300 | 57.3% | 59.7% | 70.7% | 98.7% | 3 | 20 |
| v3 | synthetic | 3900 | 90.8% | 96.0% | 97.0% | 99.3% | 0 | 57 |
| v3 | infamily | 1800 | 99.0% | 99.3% | 99.4% | 99.9% | 0 | 10 |
| v3 | domain | 900 | 99.3% | 99.6% | 99.9% | 99.7% | 0 | 5 |
| v3 | class | 300 | 0.0% | 59.3% | 66.7% | 100.0% | 0 | 26 |
| v3 | hand | 600 | 96.0% | 98.3% | 99.8% | 97.2% | 0 | 11 |
| v3 | paragraph | 300 | 96.7% | 97.3% | 98.3% | 98.3% | 0 | 5 |
| v5 | synthetic | 3900 | 90.9% | 92.8% | 97.9% | 99.4% | 0 | 70 |
| v5 | infamily | 1800 | 99.1% | 99.6% | 99.6% | 99.9% | 0 | 7 |
| v5 | domain | 900 | 99.6% | 99.7% | 99.8% | 99.9% | 0 | 2 |
| v5 | class | 300 | 0.0% | 18.3% | 79.0% | 100.0% | 0 | 52 |
| v5 | hand | 600 | 95.8% | 97.3% | 99.3% | 96.8% | 0 | 3 |
| v5 | paragraph | 300 | 96.7% | 97.3% | 97.7% | 99.7% | 0 | 6 |

## Verifier (`verifier.py`)

False alarms on gold primaries: wild 0/255, wildtest 0/150, wild3 0/189, wild4 0/189, data/eval.jsonl 0/1400 (rows it was developed on).
On generator output (`generated_check.py`, 100,000 rows plus 10,000 contrast rows per seed; every row is a correct reading): seed 7 0/110000, seed 123 0/110000, seed 2026 0/110000. Seed 123 is the sample the 311 false alarms were reported on (0.28% before the fix); the other seeds were not looked at while fixing.
Regenerated ALTs pass it by construction (`regold.py` drops a generated ALT that fails).
Reviewed ALTs kept from the old gold that it flags: 9 of 810 (wild3-0022, wild3-0029, wild3-0040, wild4-0008, wild4-0127, wild4-0184, wildtest-0038, wildtest-0076, wildtest-0144): short second years (`2001-2011` read `… முதல் பதினொன்று`), `இ20` read `இருபது இருபது`, `94/95` read with the century added, and the unparsed spelling `எழுநூறில்`.

On predictions the v6 gold accepts (false alarms on correct output):

| system | accepted predictions | flagged |
|---|---|---|
| base | 71 | 0 |
| v2 | 522 | 0 |
| v3 | 538 | 0 |
| v5 | 714 | 0 |
| kimi | 572 | 2 (wildtest-0144, wild4-0026) |

Known v5 wrong-value cases: 10 of 11 flagged. Missed: wild4-0041.

## Remaining misses on wildtest and wild4 under the v6 gold (`match v6`)

`model error`: the output breaks a convention, a value or the copy rule. `gold gap`: an acceptable reading the gold still
lacks and no convention or ruling generates. `undecided`: values right, and the conventions do not say whether the form is accepted.

| system | set | misses, old gold | misses, v6 gold | model error | gold gap | undecided |
|---|---|---|---|---|---|---|
| v5 | wildtest | 7 | 6 | 6 | 0 | 0 |
| v5 | wild4 | 33 | 31 | 31 | 0 | 0 |
| Kimi K3.1 Pro (style prompt) | wildtest | 18 | 4 | 4 | 0 | 0 |
| Kimi K3.1 Pro (style prompt) | wild4 | 20 | 8 | 7 | 1 | 0 |

### v5, wildtest

| id | class | verdict | values | copy | flagged | what |
|---|---|---|---|---|---|---|
| wildtest-0013 | money | model error | ok | ok | no | keeps the source hyphen in `2016-வரை` (`பதினாறு-வரை`); the style guide drops a hyphen before a postposition |
| wildtest-0022 | money | model error | ok | ok | no | C8: moves the currency word (`ரூபாய் 5000` read `ஐந்தாயிரம் ரூபாய்`) |
| wildtest-0113 | unit | model error | ok | ok | no | wrong unit word for °F (`பைரன்சாயஸ்`) |
| wildtest-0139 | cardinal | model error | ok | changed | no | copy: rewrites a Latin letter inside a Tamil word (`மதங்கrள்`) |
| wildtest-0143 | cardinal | model error | wrong | ok | yes | C3d: leaves the digit of `CO2` unread |
| wildtest-0145 | cardinal | model error | ok | ok | no | C9: reads the dash in `நெடுஞ்சாலை -7` as `மைனஸ்` |

Old-gold misses the v6 gold now accepts (gold errors, fixed): wildtest-0037 (C2).

### v5, wild4

| id | class | verdict | values | copy | flagged | what |
|---|---|---|---|---|---|---|
| wild4-0000 | fraction | model error | ok | ok | no | form: `1-3/8` read `ஒன்று எட்டில் மூன்று`; the style guide reads `ஒன்றே எட்டில் மூன்று` and accepts `ஒன்று மற்றும் …` |
| wild4-0004 | fraction | model error | ok | changed | no | C3: transliterates `NME` |
| wild4-0006 | fraction | model error | ok | ok | no | C10: address `49/1` read as a fraction (`நாற்பத்தொன்பதில் ஒன்று`) |
| wild4-0009 | fraction | model error | ok | ok | no | C10: `9/11` read as a score (`ஒன்பதுக்கு பதினொன்று`) |
| wild4-0011 | fraction | model error | ok | ok | no | C10: `9/11` read as a score |
| wild4-0012 | score | model error | ok | ok | no | C3d: transliterates the letter of `E6`; reads the name `8-17` as a range |
| wild4-0016 | score | model error | ok | changed | no | copy: drops a letter of a name and merges a detached `இல்` onto a noun |
| wild4-0019 | score | model error | ok | ok | no | C10: score `13-21` read as a range with `முதல்` |
| wild4-0027 | alnum | model error | wrong | ok | yes | value: `எக்ஸ்11ஆர்6.8` glued into a non-word (`பதினொன்றார்`) |
| wild4-0033 | alnum | model error | ok | ok | no | form: misspelt suffix (`ஒன்பதலிருந்து`) |
| wild4-0035 | alnum | model error | ok | ok | no | form: changes the written particle (`க்களைப்` to `களைப்`) |
| wild4-0041 | time24 | model error | wrong | ok | no | unconverted: `±` and `:` left in the output |
| wild4-0053 | negative | model error | ok | ok | no | C2 and form: merges `ஆக` before `இருப்பதுதான்` and writes `சென்டிகிரேடாக` (the accepted merged form is `சென்டிகிரேட்டாக`; numwords.sandhi builds the undoubled form) |
| wild4-0055 | money | model error | ok | changed | no | C3: expands `GE` |
| wild4-0056 | money | model error | ok | changed | no | C3: transliterates `GE` |
| wild4-0057 | money | model error | ok | ok | no | C8: `யுஎஸ்$` read `யுஎஸ் டாலர்` |
| wild4-0058 | money | model error | ok | ok | no | C8: `யுஎஸ்$` read `யுஎஸ் … டாலர்` |
| wild4-0059 | money | model error | ok | changed | no | C3: transliterates `BNSF` |
| wild4-0064 | money | model error | ok | ok | yes | unconverted: `யுஎஸ்$` left in the output |
| wild4-0068 | money | model error | ok | ok | no | C8: `யுஎஸ் $` read `யுஎஸ் … டாலர்` |
| wild4-0072 | money | model error | ok | changed | no | C3: transliterates `X` |
| wild4-0073 | money | model error | ok | changed | no | C3: transliterates `HP` |
| wild4-0077 | percent | model error | ok | changed | no | C3: expands `MG` to a unit |
| wild4-0109 | date | model error | ok | ok | no | C10: range dash between two dates left unread |
| wild4-0115 | date | model error | ok | changed | no | C3: transliterates `N.J.` |
| wild4-0127 | range | model error | wrong | ok | yes | value: 920 read 9200 |
| wild4-0128 | range | model error | wrong | ok | yes | value: 1960 read 1900 |
| wild4-0170 | year | model error | wrong | ok | yes | value: `20,1954` read as one number |
| wild4-0178 | cardinal | model error | ok | ok | no | form: `2ற்கான` read `இரண்டற்கான` |
| wild4-0179 | cardinal | model error | ok | ok | no | C9: reads the dash in `பஜனை - 45` as `மைனஸ்` |
| wild4-0186 | cardinal | model error | ok | ok | no | form: `அறுநூற்றாம்` for `அறுநூறாம்` |

Old-gold misses the v6 gold now accepts (gold errors, fixed): wild4-0042 (C1), wild4-0044 (C1/C4).

### Kimi K3.1 Pro (style prompt), wildtest

| id | class | verdict | values | copy | flagged | what |
|---|---|---|---|---|---|---|
| wildtest-0022 | money | model error | ok | ok | no | C8: moves the currency word |
| wildtest-0044 | time | model error | wrong | ok | no | D3: train number `12674` read as a cardinal; digit by digit is the only reading |
| wildtest-0051 | time | model error | wrong | ok | no | D3: train number `12112` read as a cardinal |
| wildtest-0084 | range | model error | wrong | ok | yes | form: non-standard number words (`பதின்நான்கில்`, `இருபத்துமூன்றில்`) |

Old-gold misses the v6 gold now accepts (gold errors, fixed): wildtest-0006 (C1), wildtest-0034 (C1), wildtest-0065 (C1), wildtest-0074 (C1), wildtest-0076 (C1), wildtest-0077 (rule ALT), wildtest-0078 (C1/C10), wildtest-0081 (C1), wildtest-0083 (rule ALT), wildtest-0113 (C2), wildtest-0120 (C1), wildtest-0125 (C1), wildtest-0126 (rule ALT), wildtest-0145 (C9).

### Kimi K3.1 Pro (style prompt), wild4

| id | class | verdict | values | copy | flagged | what |
|---|---|---|---|---|---|---|
| wild4-0027 | alnum | model error | wrong | ok | yes | form: code glued into one word (`எக்ஸ்பதினொன்றுஆர்ஆறு`) |
| wild4-0030 | alnum | model error | wrong | ok | yes | form: code glued into one word |
| wild4-0041 | time24 | gold gap | ok | ok | no | `±` read `பிளஸ் அல்லது மைனஸ்`; gold has only `பிளஸ் மைனஸ்` |
| wild4-0044 | time24 | model error | ok | ok | no | C4: inserts `மணி` (accepted by the old gold, not by the v6 gold) |
| wild4-0061 | money | model error | wrong | ok | yes | form: `ஏழுநூற்றிருபது` for `எழுநூற்றிருபது` |
| wild4-0079 | percent | model error | wrong | ok | yes | form: `இரண்டாயிராம்` for `இரண்டாயிரமாம்` |
| wild4-0134 | range | model error | ok | changed | no | copy: corrects a source spelling (`இசைக்குழுகளில்`) |
| wild4-0164 | year | model error | wrong | ok | yes | form: `எட்டுநூற்று` for `எண்ணூற்று` |

Old-gold misses the v6 gold now accepts (gold errors, fixed): wild4-0006 (C1), wild4-0033 (C1), wild4-0035 (C1), wild4-0042 (C1), wild4-0055 (C1), wild4-0114 (C1), wild4-0115 (C1), wild4-0117 (C1), wild4-0119 (C1), wild4-0125 (C1), wild4-0150 (rule ALT), wild4-0163 (C1), wild4-0173 (C1).

## Gold against style_guide.py

Readings where the documented convention and the gold primary differ. The documented reading is now an ALT in every
case (rule `SG` in `data/v6_gold_changes.md`, or an ALT that was already there); no primary was changed.

| id | written | gold primary | style_guide.py | status |
|---|---|---|---|---|
| wild3-0032 | `22671/22672` | digits `/` digits | digits, comma, digits | comma form added as ALT |
| wild3-0053 | second `+06:30` | `பிளஸ் பூஜ்ஜியம் ஆறு முப்பதின்` | hour without the leading zero | ALT added; the first offset in the same primary already drops the zero |
| wild4-0044 | `10:00:00க்கு` | `பத்துக்கு` | all three parts: `பத்து பூஜ்ஜியம் பூஜ்ஜியத்துக்கு` | already an ALT; the primary could be swapped |
| wild3-0012 | `4/9` (bowling) | `… நான்கு விக்கெட்டுகள்` | `… நான்கு விக்கெட்` | ALT added |
| wild3-0151 | `94 கி.கி` | `கிலோகிராம்` | `கிலோ` (unit table) | ALT added |
| wild3-0007, wild3-0010 | `தளம் 1/5` | `ஒன்று ஐந்து` | same; `பை` accepted | `ஒன்று பை ஐந்து` added as ALT |
| 20 rows with `Nவது` / `N ஆவது` | ordinal | `…ாவது` | same; `…ாம்` accepted | `…ாம்` added as ALT by rule (`alts.py`, rule SG) |
| wild4-0053 | `-39° சென்டிகிரேட் ஆக இருப்பதுதான்` | `சென்டிகிரேட் ஆக` (C2) | merged `சென்டிகிரேட்டாக` | already an ALT since round 1 |

Checked and found in agreement: mixed fraction `1-3/8`, name `8-17`, ratings `3/5`, door number `49/1`, seasons, `9/11`, times
(`:30` up to 12, `:00` before `மணி`, 24-hour), offsets, verses, ratios, century ranges, scaled money, letter-digit codes, glued Tamil letters.

## Still open

- wild4-0041 (Kimi): `±` read `பிளஸ் அல்லது மைனஸ்`; the gold and the style guide have only `பிளஸ் மைனஸ்`.
