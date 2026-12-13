# Fresh dev/test gold: audit

Built by `runs/fresh_gold/build_fresh.py --write` from `data/fresh_candidates.jsonl` (1,300 items) and the five adjudicated chunks `runs/fresh_gold/gold/chunk0-4.jsonl`. Every change to an adjudicated reading is listed here; the full machine-readable log (every ALT, with its rule) is `runs/fresh_gold/build_log.json`.

## Files

| file | rows | ALTs | SHA-256 |
|---|---|---|---|
| `data/fresh_dev.jsonl` | 497 | 461 | `a07ab696573dc02a1110460aced9ade4c420e1da5c7445f67637095bc6377fe2` |
| `data/fresh_test.jsonl` | 798 | 1026 | `89cc27ad624897ba030d378eb58da5a36287e46f03ad4e20318c812d8212075c` |

**`data/fresh_test.jsonl` is frozen. SHA-256: `89cc27ad624897ba030d378eb58da5a36287e46f03ad4e20318c812d8212075c`** (identical to what this build produces).

Both files are written with LF line endings, UTF-8, one JSON object per line, keys as in `data/wild4.jsonl` (`id, class, accept, input, output, split, values, messages`), `class` from the candidate's `kind`, `split` `fresh_dev` / `fresh_test`, `values` empty as in the wild sets. The repository has `core.autocrlf=true`: a Windows checkout turns the line ends into CRLF, so compute the hash on the LF bytes (`git show HEAD:competition/tamil_tn/data/fresh_test.jsonl | sha256sum`, or on any Linux checkout).

No model has been scored on `fresh_test.jsonl`.

## Skipped items (excluded from both files)

| id | split | chunk | adjudicator's reason |
|---|---|---|---|
| fresh-0154 | dev | 4 | garbled: digits 9788414842 embedded inside the word மொழியியல் |
| fresh-0289 | dev | 4 | mangled math expression: superscript exponent lost (137211941292195 × 2^171960−1 written as 2171960−1) |
| fresh-0443 | dev | 3 | garbled scrape artifact 2020-XNUMX |
| fresh-0605 | test | 0 | figure is inside forum markup [size=14] |
| fresh-1009 | test | 4 | mangled scientific notation: superscript lost (6.24150948×10^18 written as x1018) |

## Consistency audit across chunks

Method: every written figure was paired with its reading (word diff of input and output), the digits masked (`N`, `YYYY`, long runs) and the readings compared across chunks, once on the number pattern and once on the words left beside the number (unit, currency, `முதல்`, `தேதி`, commas). 35 patterns had more than one reading; all but the ones below differ because the sentences differ (score against range, phone against train number, decimal against list number).

| rule | resolution | primaries changed | ALTs added |
|---|---|---|---|
| (a) day beside a written month | plain cardinal day primary (as wild4); `...ஆம் தேதி` ALT on every item where a bare day stands beside a month written as a word (`22 ஜூன் 1992`, `நவம்பர் 11, 1955`, `சூன் 9 1977`, `ஏப்ரல் 17 இல்` -> `பதினேழாம் தேதியில்`). A day the source already marks (`7 ஆம் தேதி`, `4ம் தேதி`) and a list of days (`ஜூன் 25, 26 ஆகிய தேதிகளில்`) are not touched. | 2 | 82 |
| (b) ungrouped ten-digit mobile number | one group, digit by digit, no comma (what the generator reads for an unseparated number; style guide: groups are separated by commas, and here there is one group). The 5+5 reading with a comma is an ALT on all nine such numbers. A grouping the source writes is kept. | 3 | 9 |
| (c) rupee symbol before the figure | number, then ரூபாய் with the case ending (all 40 items already read so). ALT with ரூபாய் first and the ending on the number, on every site except `ரூ. 27. 50` (rupees and paise, fresh-0480) and the two sites of fresh-0800 the adjudicator had covered by hand. | 0 | 58 |
| (d) year span, short second year | both years in full (all ten sites already read so); the short second year is an ALT on every site (seven came from the adjudicators). | 0 | 7 |
| (e) year span before ஆம் ஆண்டு | `2022-23 ஆம் ஆண்டு`: first year plain, ஆம் on the second (chunks 1-3). Chunk 0 had ஆம் on both; that reading is an ALT on every such site. | 3 | 14 |
| (e) clock time written `4. 15` | `4. 15 மணி`: hour and minutes, no dot. | 1 | 0 |
| (e) °F spelling | `°F`: டிகிரி ஃபாரன்ஹீட் (generator spelling); the other spelling stays an ALT. | 1 | 0 |
| (e) all-figure date, year first | `2006-08-14`: the day reads `...ஆம் தேதி` as in every other all-figure date; the cardinal day stays an ALT. | 1 | 0 |
| (e) 9/11 | `9/11` read `செப்டம்பர் பதினொன்று`: the generator's two readings (`செப்டம்பர் பதினொன்றாம் தேதி`, `ஒன்பது பதினொன்று`) added as ALTs. | 0 | 2 |

Checked and found consistent across chunks (no change): `%` -> சதவீதம்; `$` -> number then டாலர்; scores `a-b` -> `a-க்கு b`; ranges -> `முதல்`; a dash before a figure kept unless a temperature follows (`மைனஸ்`); clock times (`:00` before மணி reads the hour, `:30` reads `...அரை`, other minutes as a number); all-figure dates day first (`...ஆம் தேதி`, month name); train numbers and landline numbers digit by digit with the written groups; decimals digit by digit after புள்ளி; fractions.

### Primaries changed

The adjudicated primary stays in `accept` in every case. Values are unchanged.

| id | chunk | rule | change | why |
|---|---|---|---|---|
| fresh-0023 | 3 | e2 | `நான்கு. பதினைந்து` -> `நான்கு பதினைந்து` | clock time written `4. 15`: hour and minutes with no dot, as the other 8 such times (5. 15, 6. 45, 12. 05 ...) |
| fresh-0070 | 0 | e4 | `ஆகஸ்ட் பதினான்கு அன்று` -> `ஆகஸ்ட் பதினான்காம் தேதி அன்று` | all-figure date 2006-08-14: the day is ...ஆம் தேதி as in every other all-figure date (style guide, fresh-0571) |
| fresh-0210 | 0 | e1 | `எண்ணூற்று தொண்ணூற்றொன்பதாம் முதல்` -> `எண்ணூற்று தொண்ணூற்றொன்பது முதல்` | year span before ஆம் ஆண்டு: the first year plain, ஆம் on the second (6 of 9 sites in chunks 1-3 read it so) |
| fresh-0356 | 1 | a | `நவம்பர் இருபத்தொன்பதாம் தேதி ஆயிரத்து` -> `நவம்பர் இருபத்தொன்பது ஆயிரத்து` | bare day after a written month: cardinal primary (the ordinal was chosen only to get past the verifier, now fixed) |
| fresh-0356 | 1 | a | `பிப்ரவரி இருபத்தொன்பதாம் தேதி ஆயிரத்து` -> `பிப்ரவரி இருபத்தொன்பது ஆயிரத்து` | same |
| fresh-0600 | 0 | e1 | `இரண்டாயிரத்து இருபத்திரண்டாம் முதல்` -> `இரண்டாயிரத்து இருபத்திரண்டு முதல்` | same |
| fresh-0600 | 0 | e1 | `இருபத்து மூன்றாம் முதல்` -> `இருபத்து மூன்று முதல்` | same |
| fresh-0644 | 4 | e3 | `டிகிரி பாரன்ஹீட் வரை` -> `டிகிரி ஃபாரன்ஹீட் வரை`; `டிகிரி பாரன்ஹீட் வரை` -> `டிகிரி ஃபாரன்ஹீட் வரை`; `டிகிரி பாரன்ஹீட் வரை` -> `டிகிரி ஃபாரன்ஹீட் வரை`; `டிகிரி பாரன்ஹீட் வரை` -> `டிகிரி ஃபாரன்ஹீட் வரை`; `டிகிரி பாரன்ஹீட்டுக்கும் குறைவான` -> `டிகிரி ஃபாரன்ஹீட்டுக்கும் குறைவான` | °F is டிகிரி ஃபாரன்ஹீட் in the generator and in fresh-0473 (same word under D4; three sites) |
| fresh-0968 | 3 | b | `எட்டு ஒன்று, பூஜ்ஜியம்` -> `எட்டு ஒன்று பூஜ்ஜியம்` | unseparated ten-digit number: one group, no comma |
| fresh-0999 | 4 | b | `ஆறு ஏழு, ஒன்று` -> `ஆறு ஏழு ஒன்று` | unseparated ten-digit number: one group, no comma |
| fresh-1270 | 0 | b | `இரண்டு மூன்று, ஆறு` -> `இரண்டு மூன்று ஆறு` | unseparated ten-digit number: one group, no comma |

### ALTs added by the audit rules

One line per item and rule; the fragments show what differs from the reading the ALT was derived from (sites are also combined, up to 12 variants per rule).

| id | rule | ALTs | fragments |
|---|---|---|---|
| fresh-0002 | a | 1 | `இருபத்து மூன்று ஏப்ரல்` -> `இருபத்து மூன்றாம் தேதி ஏப்ரல்` |
| fresh-0003 | a | 1 | `மே மூன்று- தேசிய` -> `மே மூன்றாம் தேதி- தேசிய` |
| fresh-0022 | a | 1 | `பிப்ரவரி பத்தொன்பது, ஆயிரத்து` -> `பிப்ரவரி பத்தொன்பதாம் தேதி, ஆயிரத்து` |
| fresh-0037 | a | 1 | `மார்ச்சு பன்னிரண்டு ஆயிரத்து` -> `மார்ச்சு பன்னிரண்டாம் தேதி ஆயிரத்து` |
| fresh-0045 | hand | 2 | `செப்டம்பர் பதினொன்று -` -> `செப்டம்பர் பதினொன்றாம் தேதி -`; `செப்டம்பர் பதினொன்று எண்ணைப்` -> `செப்டம்பர் பதினொன்றாம் தேதி எண்ணைப்`; `- செப்டம்பர் பதினொன்று` -> `- ஒன்பது பதினொன்று`; `அதிரடிதான் செப்டம்பர் பதினொன்று` -> `அதிரடிதான் ஒன்பது பதினொன்று` |
| fresh-0048 | c | 5 | `மொத்தம் ஐம்பது` -> `மொத்தம் ரூபாய் ஐம்பது`; `கோடி ரூபாய் மதிப்பில்` -> `கோடி மதிப்பில்`; `பூங்கா மூன்று` -> `பூங்கா ரூபாய் மூன்று`; `மூன்று கோடி ரூபாயில் அமைக்க` -> `மூன்று கோடியில் அமைக்க` |
| fresh-0048 | e1 | 4 | `இரண்டாயிரத்து இருபத்திரண்டு முதல்` -> `இரண்டாயிரத்து இருபத்திரண்டாம் முதல்` |
| fresh-0049 | c | 1 | `நிலப்பரப்பில் நாற்பது` -> `நிலப்பரப்பில் ரூபாய் நாற்பது`; `கோடி ரூபாய் செலவில்` -> `கோடி செலவில்` |
| fresh-0058 | e1 | 1 | `இரண்டாயிரத்து இருபத்தொன்று முதல்` -> `இரண்டாயிரத்து இருபத்தொன்றாம் முதல்` |
| fresh-0067 | a | 1 | `இருபத்து நான்கு, இரண்டாயிரத்து` -> `இருபத்து நான்காம் தேதி, இரண்டாயிரத்து` |
| fresh-0074 | c | 1 | `சுமார் மூன்று` -> `சுமார் ரூபாய் மூன்று`; `லட்சம் ரூபாய் மதிப்புள்ள` -> `லட்சம் மதிப்புள்ள` |
| fresh-0116 | c | 3 | `எழுபத்தொன்பது ரூபாய்க்கான பேக்கில்` -> `ரூபாய் எழுபத்தொன்பதுக்கான பேக்கில்`; `பேக்கில் அறுபத்து` -> `பேக்கில் ரூபாய் அறுபத்து`; `அறுபத்து நான்கு ரூபாய்க்கு பேசிக்கொள்ளலாம்.` -> `அறுபத்து நான்குக்கு பேசிக்கொள்ளலாம்.` |
| fresh-0125 | a | 1 | `ஆகத்து பத்தொன்பது –` -> `ஆகத்து பத்தொன்பதாம் தேதி –` |
| fresh-0212 | d | 1 | `முதல் இரண்டாயிரத்து பதினொன்று` -> `முதல் பதினொன்று` |
| fresh-0232 | e1 | 1 | `இரண்டாயிரத்து பதினெட்டு முதல்` -> `இரண்டாயிரத்து பதினெட்டாம் முதல்` |
| fresh-0262 | a | 1 | `(மே எட்டு) காலை` -> `(மே எட்டாம் தேதி) காலை` |
| fresh-0263 | e1 | 1 | `இரண்டாயிரத்து ஒன்பது முதல்` -> `இரண்டாயிரத்து ஒன்பதாம் முதல்` |
| fresh-0277 | a | 1 | `பெப்ரவரி முப்பது உருவானது.` -> `பெப்ரவரி முப்பதாம் தேதி உருவானது.` |
| fresh-0292 | e1 | 1 | `இரண்டாயிரத்து பத்து முதல்` -> `இரண்டாயிரத்து பத்தாம் முதல்` |
| fresh-0304 | c | 1 | `அணிக்கு ஐந்து` -> `அணிக்கு ரூபாய் ஐந்து`; `பூஜ்ஜியம் கோடி ரூபாய்க்குத் தேர்வானார்.` -> `பூஜ்ஜியம் கோடிக்குத் தேர்வானார்.` |
| fresh-0312 | c | 1 | `அரசுக்கு ஒன்று` -> `அரசுக்கு ரூபாய் ஒன்று`; `லட்சம் கோடி ரூபாயை அளிக்க` -> `லட்சம் கோடியை அளிக்க` |
| fresh-0321 | c | 1 | `நிறுவனத்தால் மூவாயிரம்` -> `நிறுவனத்தால் ரூபாய் மூவாயிரம்`; `கோடி ரூபாய் செலவில்` -> `கோடி செலவில்` |
| fresh-0332 | c | 1 | `ஆண்டிற்கு நாற்பதாயிரம்` -> `ஆண்டிற்கு ரூபாய் நாற்பதாயிரம்`; `கோடி ரூபாய் இழப்பு` -> `கோடி இழப்பு` |
| fresh-0348 | a | 3 | `மே இருபத்தொன்பது முதல்` -> `மே இருபத்தொன்பதாம் தேதி முதல்`; `ஜுன் ஒன்று வரை` -> `ஜுன் ஒன்றாம் தேதி வரை` |
| fresh-0350 | a | 1 | `நவம்பர் பதினொன்று, ஆயிரத்து` -> `நவம்பர் பதினொன்றாம் தேதி, ஆயிரத்து` |
| fresh-0353 | a | 1 | `அக்டோபர் பத்தொன்பது அன்று,` -> `அக்டோபர் பத்தொன்பதாம் தேதி அன்று,` |
| fresh-0356 | a | 2 | `பிப்ரவரி இருபத்தொன்பது ஆயிரத்து` -> `பிப்ரவரி இருபத்தொன்பதாம் தேதி ஆயிரத்து`; `நவம்பர் இருபத்தொன்பது ஆயிரத்து` -> `நவம்பர் இருபத்தொன்பதாம் தேதி ஆயிரத்து` |
| fresh-0369 | a | 1 | `அக்டோபர் ஒன்பது, இரண்டாயிரத்து` -> `அக்டோபர் ஒன்பதாம் தேதி, இரண்டாயிரத்து` |
| fresh-0387 | a | 1 | `திசம்பர் முப்பத்தொன்று அன்று` -> `திசம்பர் முப்பத்தொன்றாம் தேதி அன்று` |
| fresh-0399 | a | 2 | `முதல் பதினைந்து சூன்` -> `முதல் பதினைந்தாம் தேதி சூன்`; `Bhagwati இருபத்தொன்று திசம்பர்` -> `Bhagwati இருபத்தொன்றாம் தேதி திசம்பர்` |
| fresh-0403 | a | 2 | `இருபத்து நான்கு நவம்பர்` -> `இருபத்து நான்காம் தேதி நவம்பர்`; `ஒன்பது நவம்பர்` -> `ஒன்பதாம் தேதி நவம்பர்` |
| fresh-0424 | a | 3 | `என்பது எட்டு மார்ச்சு` -> `என்பது எட்டாம் தேதி மார்ச்சு`; `முதல் பதினொன்று அக்டோபர்` -> `முதல் பதினொன்றாம் தேதி அக்டோபர்` |
| fresh-0445 | a | 2 | `சூன் ஒன்பது ஆயிரத்து` -> `சூன் ஒன்பதாம் தேதி ஆயிரத்து`; `சூன் ஒன்பது, ஆயிரத்து` -> `சூன் ஒன்பதாம் தேதி, ஆயிரத்து` |
| fresh-0511 | a | 2 | `(ஜூலை முப்பத்தொன்று வரை)` -> `(ஜூலை முப்பத்தொன்றாம் தேதி வரை)` |
| fresh-0542 | c | 3 | `தண்டனையும், இரண்டரை` -> `தண்டனையும், ரூபாய் இரண்டரை`; `லட்சம் ரூபாய் அபராதமும்,` -> `லட்சம் அபராதமும்,`; `தண்டனையும் ஐம்பதாயிரம்` -> `தண்டனையும் ரூபாய் ஐம்பதாயிரம்`; `ஐம்பதாயிரம் ரூபாய் அபராதமும்,` -> `ஐம்பதாயிரம் அபராதமும்,` |
| fresh-0543 | a | 3 | `மே பதினைந்து, ஆயிரத்து` -> `மே பதினைந்தாம் தேதி, ஆயிரத்து`; `பெப்ரவரி இருபத்தைந்து, இரண்டாயிரத்து` -> `பெப்ரவரி இருபத்தைந்தாம் தேதி, இரண்டாயிரத்து` |
| fresh-0562 | a | 1 | `ஆகத்து இருபது, ஆயிரத்து` -> `ஆகத்து இருபதாம் தேதி, ஆயிரத்து` |
| fresh-0577 | c | 2 | `விலை பதினான்காயிரத்து` -> `விலை ரூபாய் பதினான்காயிரத்து`; `தொண்ணூற்றொன்பது ரூபாய் என` -> `தொண்ணூற்றொன்பது என` |
| fresh-0587 | a | 1 | `(ஜூலை முப்பத்தொன்று) காலை` -> `(ஜூலை முப்பத்தொன்றாம் தேதி) காலை` |
| fresh-0588 | a | 1 | `ஏப்ரல் பதினான்கு அன்று,` -> `ஏப்ரல் பதினான்காம் தேதி அன்று,` |
| fresh-0600 | d | 6 | `முதல் இரண்டாயிரத்து இருபத்து` -> `முதல் இருபத்து` |
| fresh-0600 | e1 | 4 | `இருபத்து மூன்று முதல்` -> `இருபத்து மூன்றாம் முதல்`; `இரண்டாயிரத்து இருபத்திரண்டு முதல்` -> `இரண்டாயிரத்து இருபத்திரண்டாம் முதல்` |
| fresh-0601 | a | 1 | `அக்டோபர் இருபத்தொன்பது -` -> `அக்டோபர் இருபத்தொன்பதாம் தேதி -` |
| fresh-0611 | a | 1 | `சென்னை,ஆகஸ்டு நான்கு- தமிழ்நாட்டில்` -> `சென்னை,ஆகஸ்டு நான்காம் தேதி- தமிழ்நாட்டில்` |
| fresh-0613 | a | 1 | `ஏப்ரல் முப்பது, இரண்டாயிரத்து` -> `ஏப்ரல் முப்பதாம் தேதி, இரண்டாயிரத்து` |
| fresh-0624 | a | 3 | `பெப்ரவரி பத்தொன்பது, ஆயிரத்து` -> `பெப்ரவரி பத்தொன்பதாம் தேதி, ஆயிரத்து`; `ஆகத்து முப்பத்தொன்று, ஆயிரத்து` -> `ஆகத்து முப்பத்தொன்றாம் தேதி, ஆயிரத்து` |
| fresh-0631 | e1 | 1 | `இரண்டாயிரத்து இருபத்தொன்று முதல்` -> `இரண்டாயிரத்து இருபத்தொன்றாம் முதல்` |
| fresh-0637 | c | 1 | `இரண்டு ரூபாய்க்கு டீ` -> `ரூபாய் இரண்டுக்கு டீ` |
| fresh-0652 | c | 1 | `அரசு பத்து` -> `அரசு ரூபாய் பத்து`; `பத்து கோடி ரூபாயாக உயர்த்தி` -> `பத்து கோடியாக உயர்த்தி` |
| fresh-0654 | a | 1 | `மார்ச் ஆறு, இரண்டாயிரத்து` -> `மார்ச் ஆறாம் தேதி, இரண்டாயிரத்து` |
| fresh-0657 | a | 2 | `முதல் இருபத்தைந்து செப்டம்பர்` -> `முதல் இருபத்தைந்தாம் தேதி செப்டம்பர்`; `साधु) (பதினேழு ஜூன்` -> `साधु) (பதினேழாம் தேதி ஜூன்` |
| fresh-0658 | a | 1 | `செப்டம்பர் இருபத்தைந்தில் இந்திய` -> `செப்டம்பர் இருபத்தைந்தாம் தேதியில் இந்திய` |
| fresh-0682 | c | 2 | `விலை ஐந்து` -> `விலை ரூபாய் ஐந்து`; `ஐந்து ரூபாய் ஆக` -> `ஐந்து ஆக`; `விலை ஐந்து ரூபாயாக இருக்கும்பொழுது` -> `விலை ரூபாய் ஐந்தாக இருக்கும்பொழுது` |
| fresh-0685 | a | 1 | `மார்ச் பதினைந்து, ஆயிரத்து` -> `மார்ச் பதினைந்தாம் தேதி, ஆயிரத்து` |
| fresh-0693 | a | 1 | `ஜூலை முப்பதில் காப்பு` -> `ஜூலை முப்பதாம் தேதியில் காப்பு` |
| fresh-0697 | a | 1 | `அக்டோபர் இருபத்தொன்பது, ஆயிரத்து` -> `அக்டோபர் இருபத்தொன்பதாம் தேதி, ஆயிரத்து` |
| fresh-0701 | a | 1 | `ஏப்ரல் ஆறில் நடைபெற` -> `ஏப்ரல் ஆறாம் தேதியில் நடைபெற` |
| fresh-0724 | c | 1 | `உரிமையாளருக்கு ஒன்பது` -> `உரிமையாளருக்கு ரூபாய் ஒன்பது`; `இருபத்தெட்டாயிரம் ரூபாய் இழப்பீடு` -> `இருபத்தெட்டாயிரம் இழப்பீடு` |
| fresh-0725 | a | 1 | `ஏப்ரல் ஒன்பது, இரண்டாயிரத்து` -> `ஏப்ரல் ஒன்பதாம் தேதி, இரண்டாயிரத்து` |
| fresh-0737 | c | 1 | `சுதாகரனிடம் ஐம்பது` -> `சுதாகரனிடம் ரூபாய் ஐம்பது`; `ஐம்பது லட்சம் ரூபாய்க்கான மூன்று` -> `ஐம்பது லட்சத்துக்கான மூன்று` |
| fresh-0741 | c | 1 | `வீடுகள் பத்தாயிரத்து` -> `வீடுகள் ரூபாய் பத்தாயிரத்து`; `பத்தாயிரத்து ஐநூறு ரூபாய்க்கு விற்கப்பட்டன.` -> `பத்தாயிரத்து ஐநூற்றுக்கு விற்கப்பட்டன.` |
| fresh-0748 | c | 1 | `அட்டைதாரர்களுக்கு இரண்டாயிரத்து` -> `அட்டைதாரர்களுக்கு ரூபாய் இரண்டாயிரத்து`; `ஐநூறு ரூபாய் வழங்கப்படும்` -> `ஐநூறு வழங்கப்படும்` |
| fresh-0774 | a | 1 | `தருகிறார்." பதினான்கு யூன்` -> `தருகிறார்." பதினான்காம் தேதி யூன்` |
| fresh-0782 | c | 1 | `பருவத்தில் முப்பத்தைந்தாயிரத்து` -> `பருவத்தில் ரூபாய் முப்பத்தைந்தாயிரத்து`; `கோடி ரூபாய் இழப்பு` -> `கோடி இழப்பு` |
| fresh-0800 | c | 2 | `அதிகபட்சமாக இருபத்து` -> `அதிகபட்சமாக ரூபாய் இருபத்து`; `மூன்றாயிரம் ரூபாய் வரை` -> `மூன்றாயிரம் வரை` |
| fresh-0802 | a | 1 | `டிசம்பர் பத்தொன்பது, ஆயிரத்து` -> `டிசம்பர் பத்தொன்பதாம் தேதி, ஆயிரத்து` |
| fresh-0808 | e1 | 1 | `இரண்டாயிரத்து எட்டு முதல்` -> `இரண்டாயிரத்து எட்டாம் முதல்` |
| fresh-0814 | a | 1 | `பிப்ரவரி இரண்டு, ஆயிரத்து` -> `பிப்ரவரி இரண்டாம் தேதி, ஆயிரத்து` |
| fresh-0839 | c | 7 | `மாதம் ஏழாயிரத்து` -> `மாதம் ரூபாய் ஏழாயிரத்து`; `ஏழாயிரத்து ஐநூறு ரூபாய்,- பட்டதாரி` -> `ஏழாயிரத்து ஐநூறு,- பட்டதாரி`; `மாதம் பத்தாயிரம் ரூபாய், முதுகலை` -> `மாதம் ரூபாய் பத்தாயிரம், முதுகலை`; `மாதம் பன்னிரண்டாயிரம்` -> `மாதம் ரூபாய் பன்னிரண்டாயிரம்`; `பன்னிரண்டாயிரம் ரூபாய் வீதம்` -> `பன்னிரண்டாயிரம் வீதம்` |
| fresh-0863 | a | 1 | `பெப்ரவரி பன்னிரண்டு –` -> `பெப்ரவரி பன்னிரண்டாம் தேதி –` |
| fresh-0911 | a | 1 | `ஜூன் மூன்றில் வெளியிடப்பட` -> `ஜூன் மூன்றாம் தேதியில் வெளியிடப்பட` |
| fresh-0921 | c | 1 | `வங்கியில் ஒன்பது` -> `வங்கியில் ரூபாய் ஒன்பது`; `லட்சம் ரூபாய் கடன்` -> `லட்சம் கடன்` |
| fresh-0931 | a | 1 | `ஏப்ரல் நான்கு, இரண்டாயிரத்து` -> `ஏப்ரல் நான்காம் தேதி, இரண்டாயிரத்து` |
| fresh-0937 | c | 1 | `பக்தர்கள் எழுநூற்றைம்பது` -> `பக்தர்கள் ரூபாய் எழுநூற்றைம்பது`; `எழுநூற்றைம்பது ரூபாய் கட்டணம்` -> `எழுநூற்றைம்பது கட்டணம்` |
| fresh-0948 | a | 3 | `அக்டோபர் மூன்று, ஆயிரத்து` -> `அக்டோபர் மூன்றாம் தேதி, ஆயிரத்து` |
| fresh-0958 | a | 1 | `செப்டம்பர் ஐந்து, ஆயிரத்து` -> `செப்டம்பர் ஐந்தாம் தேதி, ஆயிரத்து` |
| fresh-0977 | a | 1 | `சூலை ஏழு அன்று` -> `சூலை ஏழாம் தேதி அன்று` |
| fresh-1004 | a | 2 | `முதல் பத்து செப்டம்பர்` -> `முதல் பத்தாம் தேதி செப்டம்பர்`; `பருவம் இருபத்தேழு ஏப்ரல்` -> `பருவம் இருபத்தேழாம் தேதி ஏப்ரல்` |
| fresh-1010 | a | 1 | `முதல் இருபத்தெட்டு ஜனவரி` -> `முதல் இருபத்தெட்டாம் தேதி ஜனவரி` |
| fresh-1014 | c | 1 | `நாளிலேயே, நாற்பத்து` -> `நாளிலேயே, ரூபாய் நாற்பத்து`; `கோடி ரூபாய் (அறுபத்தேழு` -> `கோடி (அறுபத்தேழு` |
| fresh-1019 | c | 1 | `தாமதம்ஃ அறுபத்து` -> `தாமதம்ஃ ரூபாய் அறுபத்து`; `மூன்றாயிரம் ரூபாய் இழப்பீடு` -> `மூன்றாயிரம் இழப்பீடு` |
| fresh-1065 | a | 3 | `(டிசம்பர் பதினான்கு, ஆயிரத்து` -> `(டிசம்பர் பதினான்காம் தேதி, ஆயிரத்து`; `அக்டோபர் எட்டு, இரண்டாயிரத்து` -> `அக்டோபர் எட்டாம் தேதி, இரண்டாயிரத்து` |
| fresh-1080 | a | 1 | `ஆகத்து பதின்மூன்று, ஆயிரத்து` -> `ஆகத்து பதின்மூன்றாம் தேதி, ஆயிரத்து` |
| fresh-1085 | c | 1 | `அதிகாரிக்கு பத்து` -> `அதிகாரிக்கு ரூபாய் பத்து`; `லட்சம் ரூபாய் தர` -> `லட்சம் தர` |
| fresh-1087 | a | 3 | `ஏப்ரல் பதினான்கு முதல்` -> `ஏப்ரல் பதினான்காம் தேதி முதல்`; `ஏப்ரல் பதினாறு வரை` -> `ஏப்ரல் பதினாறாம் தேதி வரை` |
| fresh-1105 | a | 2 | `முதல் இருபத்தொன்று ஜூன்` -> `முதல் இருபத்தொன்றாம் தேதி ஜூன்`; `தொடர் ஒன்று அக்டோபர்` -> `தொடர் ஒன்றாம் தேதி அக்டோபர்` |
| fresh-1114 | a | 1 | `(செப்டம்பர் பதினெட்டு, இரண்டாயிரத்து` -> `(செப்டம்பர் பதினெட்டாம் தேதி, இரண்டாயிரத்து` |
| fresh-1155 | c | 10 | `முதல் முப்பதாயிரம்` -> `முதல் ரூபாய் முப்பதாயிரம்`; `முப்பதாயிரம் ரூபாய் வரை` -> `முப்பதாயிரம் வரை`; `பெறுவோர் நூற்று` -> `பெறுவோர் ரூபாய் நூற்று`; `முப்பத்தைந்து ரூபாய் செலுத்த` -> `முப்பத்தைந்து செலுத்த`; `பொறுத்தவரையில் இருபத்தோராயிரத்து` -> `பொறுத்தவரையில் ரூபாய் இருபத்தோராயிரத்து`; `ஒன்று ரூபாய்` -> `ஒன்று முதல் ரூபாய்`; `ரூபாய் முதல் முப்பதாயிரம்` -> `ரூபாய் முப்பதாயிரம்`; `ஒன்று ரூபாய் முதல்` -> `ஒன்று முதல்` |
| fresh-1165 | a | 1 | `மே ஐந்து, இரண்டாயிரத்து` -> `மே ஐந்தாம் தேதி, இரண்டாயிரத்து` |
| fresh-1177 | c | 2 | `இலக்கு பதின்மூன்று` -> `இலக்கு ரூபாய் பதின்மூன்று`; `லட்சம் கோடி ரூபாயாக நிர்ணயிக்` -> `லட்சம் கோடியாக நிர்ணயிக்` |
| fresh-1207 | c | 1 | `குழுமத்திடமிருந்து நூற்றெண்பது` -> `குழுமத்திடமிருந்து ரூபாய் நூற்றெண்பது`; `நூற்றெண்பது மில்லியன் ரூபாய்க்கு யுடிவி` -> `நூற்றெண்பது மில்லியனுக்கு யுடிவி` |
| fresh-1215 | a | 1 | `செப்டம்பர் பதினைந்து, இரண்டாயிரத்து` -> `செப்டம்பர் பதினைந்தாம் தேதி, இரண்டாயிரத்து` |
| fresh-1222 | c | 1 | `நிறுவனத்திற்கு நாற்பத்தெட்டாயிரம்` -> `நிறுவனத்திற்கு ரூபாய் நாற்பத்தெட்டாயிரம்`; `கோடி ரூபாய் மதிப்பு` -> `கோடி மதிப்பு` |
| fresh-1236 | a | 1 | `மார்ச் இருபது –` -> `மார்ச் இருபதாம் தேதி –` |
| fresh-1243 | a | 1 | `ஏப்ரல் பதினைந்து, ஆயிரத்து` -> `ஏப்ரல் பதினைந்தாம் தேதி, ஆயிரத்து` |
| fresh-1244 | c | 1 | `இருந்து, எண்ணூற்றைம்பது` -> `இருந்து, ரூபாய் எண்ணூற்றைம்பது`; `எண்ணூற்றைம்பது ரூபாய் பணம்` -> `எண்ணூற்றைம்பது பணம்` |
| fresh-1246 | a | 1 | `நவம்பர் ஒன்று, இரண்டாயிரத்து` -> `நவம்பர் ஒன்றாம் தேதி, இரண்டாயிரத்து` |
| fresh-1252 | a | 1 | `.ஏப்ரல் பதினேழில் ஹராரேயில்` -> `.ஏப்ரல் பதினேழாம் தேதியில் ஹராரேயில்` |
| fresh-1260 | c | 1 | `நாட்கள் ஐம்பது` -> `நாட்கள் ரூபாய் ஐம்பது`; `கோடி ரூபாய் (ஐநூறு` -> `கோடி (ஐநூறு` |
| fresh-1278 | a | 1 | `மார்ச் ஏழு, இரண்டாயிரத்து` -> `மார்ச் ஏழாம் தேதி, இரண்டாயிரத்து` |
| fresh-1296 | a | 1 | `ஜனவரி ஆறு, இரண்டாயிரத்து` -> `ஜனவரி ஆறாம் தேதி, இரண்டாயிரத்து` |
| fresh-1297 | a | 1 | `நவம்பர் பதினைந்து, ஆயிரத்து` -> `நவம்பர் பதினைந்தாம் தேதி, ஆயிரத்து` |
| fresh-0727 | b | 1 | 5+5 digits with a comma |
| fresh-0807 | b | 1 | 5+5 digits with a comma |
| fresh-0842 | b | 1 | 5+5 digits with a comma |
| fresh-0968 | b | 1 | 5+5 digits with a comma |
| fresh-0999 | b | 1 | 5+5 digits with a comma |
| fresh-1028 | b | 1 | 5+5 digits with a comma |
| fresh-1072 | b | 1 | 5+5 digits with a comma |
| fresh-1189 | b | 1 | 5+5 digits with a comma |
| fresh-1270 | b | 1 | 5+5 digits with a comma |

### ALTs added by `alts.alts_by_rule` (conventions)

Applied to every non-skipped item with the adjudicated and audit ALTs as `reviewed`; each generated ALT passes `verifier.verify`. Per-item list in `build_log.json`.

| rule | ALTs |
|---|---|
| C1 | 183 |
| C10 | 170 |
| C2 | 34 |
| C9 | 28 |
| D1 | 441 |
| D2 | 267 |
| SG | 92 |

Adjudicated ALTs kept: 109 (none dropped; `dropped` in the log: 0). Items with at least one ALT: 518 of 1295.

## Verifier

Every primary and every ALT of both files passes `verifier.verify`, except:

| id | reading | verifier says | reason it stays |
|---|---|---|---|
| fresh-0568 | primary | spoken ['1', '1.99', '100', '12000', '8'] is no legal reading of [8 1 100 12 ஆயிரம் 1 99] | `1,99%` is a decimal comma (1.99); the verifier reads a comma that is not a thousands separator as two numbers (1 and 99). Not fixed: accepting a,bb as a decimal would also pass a misread list `1,99`. |
| fresh-0568 | accept[0] | spoken ['1', '1.99', '100', '12000', '8'] is no legal reading of [8 1 100 12 ஆயிரம் 1 99] | `1,99%` is a decimal comma (1.99); the verifier reads a comma that is not a thousands separator as two numbers (1 and 99). Not fixed: accepting a,bb as a decimal would also pass a misread list `1,99`. |

Every primary and ALT also scores as correct on its own row (`match_v6`, `values`, `copy`, no unconverted digit).

### Verifier limitations fixed in this round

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

Before the fixes 22 adjudicated primaries and 5 adjudicated ALTs failed; after them 1 primary and 1 ALT (fresh-0568).

Checks after the fixes:

- generated rows (`runs/rescore_v6/generated_check.py --n 100000`): seed 123: 0 of 110,000 flagged; seed 7: 0 of 110,000; seed 2026: 0 of 110,000.
- gold of the existing sets (`runs/rescore_v6/verifier_check.py`): 0 false alarms on wild 255, wildtest 150, wild3 189, wild4 189, eval 1,400, eval_seed1-3 1,300 each.
- known v5 wrong-value cases: still 10 of 11 flagged (missed wild4-0041, as before). Verdicts on all 21,194 stored predictions (base, v2, v3, v5, Kimi) compared with the round-3 verifier and reader: 0 changed.
- `runs/rescore_v6/prove_identity.py`: RESULT IDENTICAL (old `match`, `faithful`, `digits_left` on the 12 stored prediction files).
- `runs/rescore_v6/rescore.py`, `build_report.py` and `regold.py` rerun: `scores.json`, `report.md` and the four wild files come out byte-identical.

## Sanity check: v5 on fresh dev

`score.report_v6` on `runs/daytona/freshdev_v5/pred/freshdev_v5.jsonl` against `data/fresh_dev.jsonl` (497 items; the 3 skipped dev items are not scored). Dev only; nothing was scored on the test split.

| | n | match_v6 | match (old) | values | copy | unconverted | verifier flags |
|---|---|---|---|---|---|---|---|
| ALL | 497 | 81.7% | 81.7% | 96.6% | 92.0% | 0.6% | 1.6% |
| class:alnum | 24 | 45.8% | 45.8% | 87.5% | 91.7% | 8.3% | 8.3% |
| class:cardinal | 88 | 94.3% | 94.3% | 100.0% | 95.5% | 0.0% | 0.0% |
| class:cricket | 24 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 0.0% |
| class:date | 34 | 70.6% | 70.6% | 100.0% | 85.3% | 0.0% | 0.0% |
| class:fraction | 12 | 41.7% | 41.7% | 100.0% | 91.7% | 0.0% | 0.0% |
| class:hyphen_slash | 28 | 75.0% | 75.0% | 96.4% | 96.4% | 0.0% | 3.6% |
| class:latin | 21 | 57.1% | 57.1% | 85.7% | 71.4% | 4.8% | 9.5% |
| class:money | 22 | 86.4% | 86.4% | 100.0% | 86.4% | 0.0% | 0.0% |
| class:negative | 12 | 16.7% | 16.7% | 83.3% | 58.3% | 0.0% | 16.7% |
| class:ordinal | 29 | 96.5% | 96.5% | 100.0% | 100.0% | 0.0% | 0.0% |
| class:percent | 23 | 95.7% | 95.7% | 100.0% | 95.7% | 0.0% | 0.0% |
| class:phone | 8 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 0.0% |
| class:range | 28 | 85.7% | 85.7% | 100.0% | 89.3% | 0.0% | 0.0% |
| class:score | 11 | 72.7% | 72.7% | 90.9% | 90.9% | 0.0% | 0.0% |
| class:time | 20 | 80.0% | 80.0% | 85.0% | 95.0% | 0.0% | 0.0% |
| class:trainno | 16 | 68.8% | 68.8% | 87.5% | 87.5% | 0.0% | 0.0% |
| class:unit | 32 | 81.2% | 81.2% | 96.9% | 90.6% | 0.0% | 0.0% |
| class:year | 65 | 95.4% | 95.4% | 98.5% | 96.9% | 0.0% | 1.5% |
