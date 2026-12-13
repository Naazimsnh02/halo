"""Batch greedy predictions from an open-weights model with vLLM on a Modal GPU.

    modal run modal_predict.py --gold gate.jsonl --out runs/gate_ministral-8b-base.jsonl \
        [--model mistralai/Ministral-3-8B-Instruct-2512-BF16] [--adapter-repo user/lora]
"""

from __future__ import annotations

import json
import os

import modal

MODEL = "mistralai/Ministral-3-8B-Instruct-2512-BF16"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("vllm>=0.12", "huggingface_hub[hf_transfer]")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1"})
)
hf_cache = modal.Volume.from_name("hf-cache", create_if_missing=True)
ckpt_vol = modal.Volume.from_name("tamil-tn-ckpt", create_if_missing=True)
app = modal.App("tamil-tn-predict", image=image)


@app.function(gpu="H100", timeout=3600, volumes={"/root/.cache/huggingface": hf_cache, "/ckpt": ckpt_vol},
              secrets=[modal.Secret.from_dict({"HF_TOKEN": os.environ.get("HF_TOKEN", "")})])  # only the HF token leaves the host
def generate(model: str, prompts: list[list[dict]], adapter_repo: str | None, max_tokens: int) -> list[str]:
    from vllm import LLM, SamplingParams  # noqa: PLC0415  (exists only in the Modal image)
    from vllm.lora.request import LoRARequest  # noqa: PLC0415

    mistral = "mistralai/" in model
    llm = LLM(model=model, max_model_len=4096, enable_lora=bool(adapter_repo), max_lora_rank=64,
              **({"tokenizer_mode": "mistral", "config_format": "mistral", "load_format": "mistral"} if mistral else {}))
    lora = None
    if adapter_repo:  # a path on the checkpoint volume (/ckpt/...) or a Hub repo id
        from huggingface_hub import snapshot_download  # noqa: PLC0415
        path = adapter_repo if adapter_repo.startswith("/ckpt/") else snapshot_download(adapter_repo)
        lora = LoRARequest("tn", 1, path)
    outs = llm.chat(prompts, SamplingParams(temperature=0, max_tokens=max_tokens), lora_request=lora)
    hf_cache.commit()
    return [o.outputs[0].text.strip() for o in outs]


@app.local_entrypoint()
def main(gold: str, out: str, model: str = MODEL, adapter_repo: str = "", max_tokens: int = 512):
    rows = [json.loads(line) for line in open(gold, encoding="utf-8")]
    prompts = [[m for m in r["messages"] if m["role"] != "assistant"] for r in rows]
    preds = generate.remote(model, prompts, adapter_repo or None, max_tokens)
    with open(out, "w", encoding="utf-8") as f:
        for r, p in zip(rows, preds):
            f.write(json.dumps({"id": r["id"], "prediction": p}, ensure_ascii=False) + "\n")
    print(f"wrote {len(preds)} predictions to {out}")
