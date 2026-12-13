# Fresh real-text candidates

Built by `fresh_build.py` with seed `20261212`. `data/fresh_candidates.jsonl` SHA-256: `c65d5cb202c6bac9f3469c951ce8300ad684d7faa0e2ad36811b845211372378`

## Sources

| source | dataset | revision | files read | licence |
|---|---|---|---|---|
| sangraha | `ai4bharat/sangraha` | `8b813c3f62d37b2fa174d68c31e8b35ae2fe85e8` | `verified/tam/data-17.parquet`, `verified/tam/data-19.parquet` (rows with `type == web` only) | CC-BY-4.0 |
| wikipedia | `wikimedia/wikipedia` | `b04c8d1ceb2f5cd4588862100d08de323dccfbaa` | `20231101.ta/train-00000-of-00002.parquet`, `20231101.ta/train-00001-of-00002.parquet` | CC-BY-SA-3.0 / GFDL (Wikipedia text) |

Sangraha rows carry `doc_id` and `type` only (no URL or site field); `doc` is the `doc_id`. Wikipedia `doc` is the title.
Wikipedia titles used before (3891 titles in `data/*_candidates.jsonl` and `data/wiki_identity.jsonl`) were excluded.

## Rules

- Units: 1-3 consecutive sentences from one paragraph (a sentence under 40 chars absorbs the next), 30-600 chars, containing an ASCII digit.
- Filters: broken encoding, markup/table/URL characters, no sentence-final punctuation, >30% Latin letters, under half Tamil letters, number lists (>30% digits or >40% numeric tokens), fragments.
- `kind`: first matching class regex in this order: time, cricket, score, phone, trainno, money, percent, date, negative, fraction, range, unit, year, ordinal, alnum, hyphen_slash, latin, cardinal.
- Dedup against every `data/*.jsonl` (inputs, texts, templates, outputs, accepted readings, user messages): exact whitespace-normalized text, digit-masked text (numbers and `{X}` slots -> 0, punctuation and spaces dropped), and digit-masked single sentences of 20+ chars; then masked-unique among the new units.
- Fresh: per source, half `natural` (uniform over eligible units, max 2 per document) and half `stratified` (equal quota per kind, water-filled, 1 per document, documents unused by `natural`).
- Split by document within each (source, sample) stratum, dev target 500/1300.
- Pool: documents disjoint from every fresh document, max 3 units per document, 65% Sangraha.

## Fresh counts

Items: 1300; documents: dev 500, test 799.

| source | sample | split | count |
|---|---|---|---|
| sangraha | natural | dev | 163 |
| sangraha | natural | test | 260 |
| sangraha | stratified | dev | 162 |
| sangraha | stratified | test | 260 |
| wikipedia | natural | dev | 88 |
| wikipedia | natural | test | 140 |
| wikipedia | stratified | dev | 87 |
| wikipedia | stratified | test | 140 |

| kind | source | count |
|---|---|---|
| alnum | sangraha | 32 |
| alnum | wikipedia | 20 |
| cardinal | sangraha | 185 |
| cardinal | wikipedia | 52 |
| cricket | sangraha | 40 |
| cricket | wikipedia | 14 |
| date | sangraha | 69 |
| date | wikipedia | 32 |
| fraction | sangraha | 24 |
| fraction | wikipedia | 13 |
| hyphen_slash | sangraha | 41 |
| hyphen_slash | wikipedia | 24 |
| latin | sangraha | 31 |
| latin | wikipedia | 29 |
| money | sangraha | 54 |
| money | wikipedia | 13 |
| negative | sangraha | 24 |
| negative | wikipedia | 13 |
| ordinal | sangraha | 54 |
| ordinal | wikipedia | 26 |
| percent | sangraha | 40 |
| percent | wikipedia | 15 |
| phone | sangraha | 25 |
| phone | wikipedia | 13 |
| range | sangraha | 30 |
| range | wikipedia | 23 |
| score | sangraha | 25 |
| score | wikipedia | 13 |
| time | sangraha | 40 |
| time | wikipedia | 13 |
| trainno | sangraha | 24 |
| trainno | wikipedia | 13 |
| unit | sangraha | 52 |
| unit | wikipedia | 29 |
| year | sangraha | 55 |
| year | wikipedia | 100 |

| kind | split | count |
|---|---|---|
| alnum | dev | 24 |
| alnum | test | 28 |
| cardinal | dev | 88 |
| cardinal | test | 149 |
| cricket | dev | 24 |
| cricket | test | 30 |
| date | dev | 34 |
| date | test | 67 |
| fraction | dev | 12 |
| fraction | test | 25 |
| hyphen_slash | dev | 29 |
| hyphen_slash | test | 36 |
| latin | dev | 21 |
| latin | test | 39 |
| money | dev | 22 |
| money | test | 45 |
| negative | dev | 13 |
| negative | test | 24 |
| ordinal | dev | 29 |
| ordinal | test | 51 |
| percent | dev | 23 |
| percent | test | 32 |
| phone | dev | 9 |
| phone | test | 29 |
| range | dev | 28 |
| range | test | 25 |
| score | dev | 11 |
| score | test | 27 |
| time | dev | 20 |
| time | test | 33 |
| trainno | dev | 16 |
| trainno | test | 21 |
| unit | dev | 32 |
| unit | test | 49 |
| year | dev | 65 |
| year | test | 90 |

## Pool counts

Items: 25000; documents: 23596.

| source | count |
|---|---|
| sangraha | 16250 |
| wikipedia | 8750 |

| kind | count |
|---|---|
| alnum | 627 |
| cardinal | 8182 |
| cricket | 565 |
| date | 2544 |
| fraction | 73 |
| hyphen_slash | 807 |
| latin | 660 |
| money | 1278 |
| negative | 13 |
| ordinal | 1473 |
| percent | 807 |
| phone | 15 |
| range | 689 |
| score | 50 |
| time | 680 |
| unit | 1752 |
| year | 4785 |

## Filter and dedup counts (all units read)

| stat | count |
|---|---|
| dedup_exact_existing | 222 |
| dedup_masked_existing | 648 |
| dedup_within_new | 155714 |
| eligible_docs_sangraha | 211072 |
| eligible_docs_wikipedia | 106419 |
| eligible_units_sangraha | 840222 |
| eligible_units_wikipedia | 414656 |
| filter_encoding | 558 |
| filter_fragment | 74172 |
| filter_latin_heavy | 49667 |
| filter_length | 174954 |
| filter_markup_or_table | 36940 |
| filter_no_sentence_end | 149318 |
| filter_not_tamil | 1730 |
| filter_number_list | 2421 |
| sangraha_docs_pdf | 25155 |
| sangraha_docs_speech | 1230 |
| sangraha_docs_web | 273209 |
| units_seen | 2163483 |
| wiki_articles | 160651 |
| wiki_articles_title_excluded | 3891 |

## De-duplication reference files

eval_v5.jsonl and eval_s1000_all.jsonl are not in git (repo size limit); they are in datasets/naazimsnh02/tamil-tn-data under extra/.

| file (rows) | count |
|---|---|
| eval.jsonl | 1300 |
| eval_s1000_all.jsonl | 1655 |
| eval_v5.jsonl | 1300 |
| gsm8k_200.jsonl | 200 |
| gsm8k_full.jsonl | 1319 |
| replay.jsonl | 1820 |
| replay_prompts.jsonl | 2000 |
| templates.jsonl | 6025 |
| train.jsonl | 12000 |
| wiki_identity.jsonl | 4000 |
| wild.jsonl | 255 |
| wild3.jsonl | 189 |
| wild3_candidates.jsonl | 191 |
| wild4.jsonl | 189 |
| wild4_candidates.jsonl | 190 |
| wild_candidates.jsonl | 255 |
| wildtest.jsonl | 150 |
| wildtest_candidates.jsonl | 150 |

## Post-build verification

Some files changed under `data/` while the build ran: `wiki_identity.jsonl` was rewritten at 05:48 and `wild*.jsonl` at 05:52. The tables above show what the build loaded. After the build, both outputs were checked against the current `data/*.jsonl` (32,414 exact keys, 37,770 masked keys, 5,369 used titles):

- 0 exact, 0 digit-masked and 0 used-title hits in `fresh_candidates.jsonl` and `pool_real.jsonl`
- 0 internal masked duplicates
- 0 pool documents shared with fresh, and 0 pool items masked-equal to a fresh item
- 0 documents in both dev and test
