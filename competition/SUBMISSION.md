# Submission

<!-- One page at most. This file says in words what submission.yaml says in fields, so keep the two in step:
update this file in the same commit as the manifest, and state no number here that the manifest does not hold. -->

## Track

- Track: ft-mistral
- Model: mistralai/Ministral-3-8B-Instruct-2512-BF16
- Best-use tracks: nebius, modal
- Team lead: @naazimsnh02
- Branch of the public fork that holds the final code: work
- Writeup: https://huggingface.co/spaces/naazimsnh02/tamil-tn-halo
- X post: https://x.com/naazimhussain02/status/2131996519217930643
- Trajectories: https://huggingface.co/datasets/naazimsnh02/tamil-tn-trajectories

## What changed and why

A Halo LoRA SFT recipe (`competition/tamil_tn/`) that teaches Ministral 3 8B to rewrite written Tamil for
text-to-speech. Tamil TTS engines read "₹18 ஆயிரத்தை" or "4.06%" badly or not at all; the model turns every
figure (money, percentages, dates, clock times, ordinals, years, units, ranges, fractions, scores, codes, Roman
numerals, formulas, phone, PIN and train numbers) into spoken Tamil in one written house style and copies every
other word, Latin-script words and noise included, unchanged. The 16,000 training rows come from 12,456
LLM-drafted Tamil carrier sentences and a rule-exact figure generator; a value verifier checks every reading, so
the synthetic gold is correct by construction. 1,820 self-replay rows (general prompts answered by the base model
itself) keep its general ability.

## Result

House-style match on fresh_test, 798 fresh real Tamil sentences (Sangraha web text and unseen Wikipedia
articles) frozen before any model was scored on them and scored once after the model was chosen: base 11.9%,
tuned 93.2%. Mean of eval seeds 1, 2 and 3, one H100, greedy; training seed 42.

- Figures read with the right value, fresh_test: 29.9% → 97.9%
- wildtest (150 real Wikipedia sentences), match / values: 8.2% → 98.7% / 27.8% → 99.3%
- fresh_dev (497, chose the model; its misses guided the last generator round), match: 10.3% → 95.6%
- Development sets wild (255), wild3 (189), wild4 (189), match: 9.4% → 96.9%, 9.9% → 97.9%, 9.9% → 98.4%
- Fresh synthetic from held-out templates and domains (1,400 per seed), match / values: 5.7% → 98.5% / 21.4% → 99.5%
- Cricket scores (100; held out in earlier versions, trained in this one), match: 0.0% → 99.7%
- All 3,478 items, match: 8.6% → 96.7%
- GSM8K full test (1,319), general-capability check: 92.0% → 91.7%

The model was chosen on development sets by a rule written before training (`tamil_tn/runs/final_v6/DECISION.md`).
For reference, on fresh_test with the same short prompt the strongest hosted model tried (Kimi K3.1 Pro) scores
78.4%; given the full style guide and examples it scores 96.1%, above ours, at a median 8.1 s per sentence.

## How to reproduce

```bash
python competition/tamil_tn/eval_hf.py --seed 1 --adapter naazimsnh02/ministral3-8b-tamil-tn-lora
```

One H100, about 8 minutes with the downloads. Leave out `--adapter` for the base model. Training:
`cd competition/tamil_tn && python build_sets.py && cd ../.. && python scripts/training/sft.py
competition/tamil_tn/configs/ministral3-8b-tamil-tn-lora.yaml --report_to=none` (rebuilds the training file
byte for byte from the committed templates; the self-replay file `data/replay.jsonl` is committed).

## What it builds on

Halo's Ministral 3 LoRA recipe; HuggingFaceH4/ultrachat_200k and openai/gsm8k (train split) for the self-replay
prompts; Tamil Wikipedia (wikimedia/wikipedia 20231101.ta, CC BY-SA 4.0) and Sangraha (ai4bharat/sangraha
verified Tamil, CC BY 4.0) for the real-text sets; DeepSeek V4.1 Flash on Nebius and Hugging Face Inference
Providers for drafting.

## Limits

A frontier model given the full style guide is still more accurate on fresh text. Rare formats (spaced decimals,
mixed digit strings, formulas) and context-dependent hyphens and slashes cause most remaining errors. The
real-text gold was LLM-drafted, then adjudicated by AI reviewers with automatic checks, not written by a linguist.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @naazimsnh02, 2026-12-11
