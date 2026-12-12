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
the sentence is not among the five shown, the user spells out one word and the model tries again. An optional
`Vocabulary:` line in the prompt carries the user's own words, such as names. Everything is in
`competition/aac_abbrev`: the data builder, the Halo SFT config, the eval and its scorer. No file of Halo is
changed. Task rows use the stock harmony template and answer at once. 3,616 replay rows of the base model's own
reasoned answers and tool calls keep its reasoning and its tool calling on other prompts. Training sentences
that score 80 or more against an eval sentence are removed.

## Result

The intended sentence is among the five shown for 15.7% of items with the untuned model and 47.2% with the
adapter. That is an exact match, pooled over SODA and Taskmaster-2 items, as the mean of eval seeds 1, 2 and 3
with 500 items per set and seed. Both models are served by vLLM on one H100 with the stock harmony template at
reasoning effort low, 24 samples per request. The training seed is 42.

- SODA, sentence in top 5: 21.3% to 68.3%
- SODA, sentence ranked first: 12.6% to 57.4%
- SODA, keystrokes saved in a simulated session: 26.0% to 64.5%
- Taskmaster-2 (human-written), sentence in top 5: 10.2% to 26.0%
- Taskmaster-2, sentence ranked first: 6.2% to 17.9%
- Taskmaster-2, keystrokes saved: -1.8% to 30.4%
- Both sets, sentence found within two spelled-out words: 56.6% to 83.5%
- Output tokens per request: 8655 to 443. Seconds per request on the same H100 host: 12.2 to 1.1.
- Fresh items, eval seed 4, built after training, both sets top 5, one run: 14.5% to 45.6%.
- With a `Vocabulary:` line of the sentence's names and 8 others, both sets top 5: 7.6% untuned, 52.5% with the
  adapter. For the adapter, items with a name go from 7.7% to 78.3% on SODA and from 12.8% to 29.9% on
  Taskmaster-2.
- Faster decoders, both sets top 5: one greedy reply 4.2% to 33.1% (18 output tokens, 0.23 s); 5 samples 10.7%
  to 39.6%. On one L40S, seed 1, the adapter takes 0.43 s for a greedy reply and 1.71 s for 24 samples.
- Looser match, a shown sentence at least 90 similar to the intended one: SODA 31.8% to 78.1%, Taskmaster-2
  16.3% to 37.9%.
- General check, mean of three runs, base then adapter: GSM8K 95.4% and 95.1%, MMLU on 1,000 questions 83.3%
  and 81.5%, format following 98.7% and 95.0%, tool calls 100.0% and 100.0%.
- Ablations on the adapter, seeds 1 to 3, both sets. Top 5 falls from 47.2% to 19.1% without the conversation
  context and to 46.2% without the key filter. Keystrokes saved fall from 47.5% to 24.2% without hints.
- Near-duplicates, seeds 1 to 3. With punctuation removed, 1,455 of 1,500 SODA items and 1,492 of 1,500
  Taskmaster-2 items have no training sentence at similarity 80 or more, and none has one at 90 or more. On
  those items top 5 goes from 21.7% to 67.9% on SODA and from 10.1% to 26.0% on Taskmaster-2. The previous
  adapter, whose training file kept the near-duplicates, scored 67.2% and 25.8% on all items.

## How to reproduce

```bash
python competition/aac_abbrev/run_eval.py --seed 1 --adapter naazimsnh02/gpt-oss-20b-aac-abbrev-lora
```

One H100. The command needs `vllm`, so it runs in Halo's serving image of the same release,
`public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1`, and starts and stops its own server. Without `--adapter`
it scores the base model. Training is `finetune.command` in the manifest, in `halo:hopper-1.3.1`.

## What it builds on

The task follows Google's abbreviation-expansion work for eye-gaze typing (SpeakFaster, arXiv 2312.01532 and
2205.03767), whose models and data are not released. The data comes from SODA, MultiWOZ 2.2, ABCD, Taskmaster-2,
UltraChat 200k and GSM8K, and the general check also uses MMLU. The training config starts from Halo's gpt-oss recipes.

## Limits

English only. Scores on human-written turns are much lower than on machine-written dialogue, and more
human-written training data did not change that. Exact match is strict, so some misses are sentences that fit
the keys and the context. The vocabulary test gives the model a list that always holds the right names. The
adapter is about 2 points under the base on MMLU and about 4 on format following. It has not been tested with
people who use AAC devices. The fresh-seed and L40S figures are one run each.

## Acknowledgment

- Rules read and accepted by: @naazimsnh02, 2026-12-11
