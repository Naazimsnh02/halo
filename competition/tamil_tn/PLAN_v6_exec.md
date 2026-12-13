# v6 execution plan (final submission)

Builds on `PLAN_v6.md` (the analysis). This file is the order of work, the checks at each step, and the rule
for replacing v5. Times are IST; the cutoff is Mon Dec 14 13:29.

## Verified facts this plan rests on

| Fact | How it was checked |
|---|---|
| Daytona on-demand H100 $4.29/h, H200 $4.99/h; vCPU $0.0504/h, RAM $0.0162/GiB/h | daytona.io/pricing HTML (the on-demand table is behind a toggle) |
| No Tier 2, so no spot | user; spot needs Tier 2 (Daytona docs) |
| Quota 10 GPUs; 8 single-H100 sandboxes free at check time | `get_gpu_capacity`, `get_organization_usage_overview` |
| Halo image runs on a Daytona H100: torch 2.11 sees the GPU, `/workspace/scripts/training/sft.py` present, transformers 5.26, peft 0.22 | smoke sandbox, deleted after 17 min |
| GPU sandboxes must be ephemeral (`auto_delete_interval=0`); the first image build took 17 min | API error, then a successful create |
| HF token through a Daytona secret reaches huggingface.co (HTTP 200) and downloads work | smoke sandbox |
| v5 training takes 3,105 s on one H100; eval 2,083 items about 94 s per seed with vLLM | v5 train log, `runs/final_v5/eval3_v5.txt` |
| Fresh text sources: `ai4bharat/sangraha` (CC-BY-4.0, Tamil web and news), `Fduv/tamil-language-corpus-tamilmurasu-news` (MIT, Singapore news) | HF Hub metadata |

## Rule for replacing v5 (decided before any v6 number exists)

v5 stays the submission unless a v6 candidate meets every condition below:
1. On the new development set plus wild, wild3 and wild4: match higher than v5, McNemar p < 0.05 on paired items.
2. No stratum (Latin, hyphen/slash, suffix, units, currency, time, plain) drops by more than 2 points.
3. Synthetic splits not below v5 by more than 0.5 points.
4. GSM8K on the full 1,319-item test split within 2 points of base.
5. Values metric (new scorer) not below v5 on any set.

The frozen test set (new test + wildtest) is scored once, after the choice, for v5, v6 and every external
system, and is never used to choose anything.

## Phases

**P0. Measurement repair** (local, no GPU)
- Scorer: add `values`, `unconverted` and `copy` beside the existing metrics; parse `அரை/கால்` compounds and
  number + particle forms. Old metrics stay byte-identical; check by rescoring the stored v5 predictions to the
  published numbers.
- One convention file: merged case suffix primary, detached as ALT; `ஆகும்`/`ஆகிய` stay apart; Latin kept as
  written except units, currency, `x` between figures, Roman numerals; never insert `மணி`; `மி.லி.` reads
  `மில்லிலிட்டர்`.
- Regenerate ALTs by rule for the four real sets, log every changed item, rescore v3, v4, v5, base and Kimi.
- Exit: the scorer passes 100% of gold rows; every v5 and Kimi miss is labelled model error or gold error.

**P1. Fresh development and test sets** (local plus about $3 of HF drafting)
- Harvest digit-bearing sentences from Sangraha (news and web), Tamil Murasu and new Wikipedia titles, disjoint
  from every existing set by title and text. Natural sample plus class-stratified, 1,000 items: 400 dev, 600 test.
- Gold: two drafts (the extended rule reader and one LLM that is then excluded from the comparison), Claude
  adjudicates every disagreement, ALTs by rule. Optional: the user checks 100 random items to estimate the
  gold error rate.
- Freeze the test file by SHA-256 before any v6 prediction exists.

**P2. Daytona runner** (about $2)
- `daytona_train.py`: train, eval and predict entry points mirroring `modal_train.py`. One H100, 8 vCPU,
  64 GiB, 200 GB, `ttl_minutes` cap on every sandbox, deletion in `finally`, logs streamed to a local file,
  adapter pushed to a private HF repo and downloaded locally.
- Exit: a 20-step smoke train plus a 50-item eval reproduces one v5 score exactly from the v5 adapter.

**P3. Generator v6** (local)
- Fixes F1 (Latin kept), F2 (scores in both orders, non-minus hyphens, slash classes, contrast pairs), F4
  (suffix morphology, `ஆகும்`, `நூறாம்`), F5 (units, currencies, all month spellings, no month noise on numeric
  dates), F6 (times without `மணி`, seconds, UTC offsets), F7 (long digit runs, `20,1954`, phones with repeats).
- New carrier templates drafted through HF Inference for the new classes; Latin-bearing identity rows.
- Exit: 100k-row self-check 0 bad; a label-determinism audit (no output token that the input and conventions
  do not decide); coverage report shows no suffix type, unit, currency form or separator in the dev set that
  is absent from training; an independent review agent checks the diff.

**P4. v6-a train and dev evaluation** (about $12)
- Current recipe (r32, 2 epochs, self-replay unchanged), one training run.
- Error analysis on dev only. One fix round to the generator if dev shows a gap.

**P5. Verified real text** (about $8)
- Label 20k harvested sentences (disjoint from dev and test) with v6-a; keep a row only if the rule reader
  agrees on values and the copy and verifier checks pass. Add 3k-5k such rows.
- Train v6-b; train two more seeds of the better of v6-a and v6-b in parallel to measure training variance.

**P6. Decision, one test run, external comparison** (about $10 Daytona plus about $10-15 HF)
- Apply the replacement rule on dev. Score the frozen test once: base, v5, v6, rule baseline, and open models
  through HF Inference (Kimi K3.1 Pro, DeepSeek V4 Pro unless it drafted gold, GLM-5.4, Qwen3.8-27B,
  gpt-oss-120b, gemma-3-27b-it), each with the short instruction and with the full convention text.
- Report match, values, faithful, copy, digits left, latency and cost per 1,000 sentences, with intervals
  and paired tests.

**P7. Release** (after user review)
- Model card, dataset card, Space, `submission.yaml`, `SUBMISSION.md`. Then, only on the user's word: public
  fork push, repos public, X post, trajectories, `final_review: true`.

## Not in v6 (stated as limits)

Human adjudication of a 3,000-item test set; 100k-row pseudo-labelling; rank, epoch and model-size ablations;
the repair layer and constrained decoding (the verifier is reported, not used at inference); DPO.

## Budget

Daytona, at on-demand rates with 8 vCPU and 64 GiB: about $5.85/h if CPU and RAM are billed on top of the GPU.
About 7-9 GPU hours in all, so about $40-55; cap $90. HF Inference credits: about $15-20 of the $30.
