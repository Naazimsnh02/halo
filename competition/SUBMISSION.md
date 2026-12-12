# Submission

## Track

- Track: ft-gpt-oss
- Model: openai/gpt-oss-20b
- Category (optimization tracks): not an optimization track
- Reference row (optimization tracks): none
- Best-use tracks: modal
- Team lead: @naazimsnh02
- Branch of the public fork that holds the final code: ft-gpt-oss

## What changed and why

People who type with an eye-gaze keyboard select one key at a time. Here the user types only the first letter of
each word, and a LoRA adapter on gpt-oss-20b returns the sentence they meant from the conversation so far. When
the sentence is not among the five shown, the user spells out one word and the model tries again. Everything is
in `competition/aac_abbrev`: the data builder, the Halo SFT config, the eval and its scorer. No file of Halo is
changed. Task rows use the stock harmony template and answer at once. 3,616 replay rows of the base model's own
reasoned answers and tool calls keep its reasoning and its tool calling on other prompts.

## Result

The intended sentence is among the five shown for 15.7% of items with the untuned model and 46.4% with the
adapter. That is an exact match, pooled over SODA and Taskmaster-2 items, as the mean of eval seeds 1, 2 and 3
with 500 items per set and seed. Both models are served by vLLM on one H100 with the stock harmony template at
reasoning effort low, 24 samples per request. The training seed is 42.

- SODA, sentence in top 5: 21.3% to 66.7%
- SODA, sentence ranked first: 12.6% to 56.3%
- SODA, keystrokes saved in a simulated session: 26.0% to 63.8%
- Taskmaster-2 (human-written), sentence in top 5: 10.2% to 26.0%
- Taskmaster-2, sentence ranked first: 6.2% to 18.0%
- Taskmaster-2, keystrokes saved: -1.8% to 28.6%
- Both sets, sentence found within two spelled-out words: 56.6% to 82.4%
- Output tokens per request: 8655 to 445. Seconds per request: 15.3 to 1.3.
- Fresh items, eval seed 4, built after training, both sets top 5, one run: 14.9% to 45.7%.
- General check, one run, base then adapter: GSM8K 96.0% and 95.5%, MMLU 81.5% and 79.5%, format following
  99.0% and 97.0%, tool calls 100.0% and 100.0%.
- Ablations on the adapter, seed 1, both sets. Top 5 falls from 45.8% to 18.0% without the conversation
  context and to 44.7% without the key filter. Keystrokes saved fall from 46.2% to 23.2% without hints.
- Near-duplicates, seeds 1 to 3. Eval sentences are short, so many resemble a training sentence: by rapidfuzz
  ratio on lower-cased text without punctuation, 31.6% of SODA items and 11.7% of Taskmaster-2 items score 90 to
  99 against their nearest training sentence, and 8 of 1,500 Taskmaster-2 items are identical to one. Top 5 for
  items below 80, base to adapter: SODA 7.5% to 48.1%, Taskmaster-2 4.6% to 12.6%. At 80 to 89: 23.2% to 68.8%
  and 11.3% to 43.7%. At 90 to 99: 30.8% to 81.9% and 38.9% to 68.6%. The adapter side is a second run of the
  same seeds.
## How to reproduce

```bash
python competition/aac_abbrev/run_eval.py --seed 1 --adapter naazimsnh02/gpt-oss-20b-aac-abbrev-lora
```

One H100. The command needs `vllm`, so it runs in Halo's serving image of the same release,
`public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1`, and starts and stops its own server. Without `--adapter`
it scores the base model. Training is `finetune.command` in the manifest, in `halo:hopper-1.3.1`.

## What it builds on

The task follows Google's abbreviation-expansion work for eye-gaze typing (SpeakFaster, arXiv 2312.01532 and
2205.03767), whose models and data are not released. The data comes from SODA, MultiWOZ 2.2, Taskmaster-2,
UltraChat 200k and GSM8K, and the general check also uses MMLU. The training config starts from Halo's gpt-oss recipes.

## Limits

English only. Exact match is strict, so some misses are sentences that fit the keys and the context. Scores on
human-written turns are much lower than on machine-written dialogue. It has not been tested with people who
use AAC devices. The ablations and the general checks ran once. Only the 24-sample decoder was scored. Measured on
H100 only.

## Acknowledgment

- Rules read and accepted by: @naazimsnh02, 2026-12-11
