# Submission

## Track

- Track: ft-hf
- Model: Qwen/Qwen3-4B-Instruct-2507
- Category (optimization tracks): none, post-training track
- Reference row (optimization tracks): none
- Best-use tracks: modal
- Team lead: @naazimsnh02
- Branch of the public fork that holds the final code: ft-hf
- Writeup: https://huggingface.co/spaces/naazimsnh02/blender-bpy-writeup
- X post: https://x.com/naazimhussain02/status/2132164654566973905

## What changed and why

A LoRA adapter for Qwen3-4B-Instruct-2507, trained with Halo SFT (`scripts/training/sft.py`, config `competition/blender_bpy/configs/qwen3-4b-blender-lora.yaml`), turns a plain-English scene request into a Python script for Blender 5.3. Small local models fail at this mostly through API drift, such as `bsdf.inputs['Emission']`, renamed in Blender 4.0. Every script in the project is judged by running it in headless Blender 5.3.1 and checking the scene it builds: object names and types, sizes and positions, materials, modifiers, lights, cameras, keyframes and render settings. The training data has three parts, and every script in it passed those checks in Blender:

- 6,675 rows from a seeded generator with 12 task types, most of them reworded
- 3,468 free-form requests authored with their checks by Qwen4-35B-A3B, each kept only if a script written separately from the request text passed them
- 1,461 self-replay rows

Training rows near any test request were removed. The code is in `competition/blender_bpy`.

## Result

Scene correct, meaning the script runs and the scene passes every check, on 300 held-out generator requests: **9.4% for the base model, 92.7% with the adapter**. Each figure is the mean of sampling seeds 1, 2 and 3 at temperature 0.7 and top-p 0.8, served by vLLM 0.32.0 for Qwen3-4B-Instruct-2507. The training seed was 42, on one H100.

| Set | Base | Adapter |
|---|---|---|
| Held-out generator requests, n=300, 3 seeds | 9.4% | 92.7% |
| Same requests reworded, n=227, 3 seeds | 9.8% | 91.2% |
| Fresh generator seed 4242, n=120, 1 seed | 14.2% | 94.2% |
| Hand-written set A, n=16, 3 seeds | 0.0% | 72.9% |
| Hand-written set B, n=16, 3 seeds | 12.5% | 75.0% |
| Script runs without error, held-out, n=300, 3 seeds | 40.4% | 98.6% |
| GSM8K test, n=200, 1 run (general check) | 93.0% | 91.5% |

## How to reproduce

```bash
python competition/blender_bpy/run_eval.py --seed 1 --adapter naazimsnh02/qwen3-4b-blender-bpy-lora
```

- **Image:** Halo's serving image, `public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1`.
- **Hardware:** one GPU, measured on an H100.
- **Time:** about 6 minutes from a cold start, with no tokens. That rerun scored 92.0% on seed 1.
- **Downloads:** Blender 5.3.1 is downloaded on first use.
- **Base model:** leave out `--adapter` to score the base model.

## What it builds on

- Halo recipe `examples/sft/qwen3/qwen3-4b-ultrachat-lora.yaml`, the starting point of the training config.
- Qwen/Qwen3-4B-Instruct-2507, the base model.
- Qwen/Qwen4-35B-A3B through HF Inference, which wrote and reworded the requests and wrote the training scripts.
- Blender 5.3.1, the official Linux build.
- HuggingFaceH4/ultrachat_200k and openai/gsm8k, for the replay prompts and the general check.

## Limits

- **Scope:** it writes scripts for an empty scene, does not edit existing .blend files, and the checks measure scene contents, not looks.
- **Not covered:** geometry nodes, shader graphs beyond the Principled BSDF, rigging, physics and add-ons.
- **Hand-written requests** are the weak spot: 74.0% against 84% for Qwen4-35B-A3B (1 run). That rests on only 32 requests, and set A varies between seeds.
- **General ability:** GSM8K moved from 93.0% to 91.5%.
- **Large multi-part objects:** on 12 larger ungraded requests the tuned model's scripts ran 19 of 36 tries (base 0 of 12, Qwen4-35B-A3B 8 of 12). Loop-built scenes such as a city block or a spiral staircase come out well; a house, a ferris wheel or an arched bridge mostly do not. The scripts are in `competition/blender_bpy/results/showcase/`.

## Acknowledgment

- Rules read and accepted by: @naazimsnh02, 2026-12-11
