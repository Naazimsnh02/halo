"""Generate scripts with a local model under vLLM on a Modal GPU (offline batch, greedy unless --temperature).

    modal run modal_vllm.py --tasks runs/pilot_tasks.jsonl --model Qwen/Qwen3-4B-Instruct-2507 --out runs/x.jsonl
    modal run modal_vllm.py ... --adapter user/lora-repo      # base model plus a LoRA adapter from the Hub
"""

import json

import modal

from generate import extract_code
from tasks import SYSTEM_PROMPT

image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("vllm==0.32.0", "huggingface_hub[hf_transfer]")
         # FlashInfer's JIT sampler fails to compile against the pip CUDA headers on this image; the PyTorch
         # sampler gives the same greedy tokens.
         .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "VLLM_USE_FLASHINFER_SAMPLER": "0"})
         .add_local_python_source("generate", "tasks"))
cache = modal.Volume.from_name("hf-cache-blender", create_if_missing=True)
adapters = modal.Volume.from_name("blender-adapters", create_if_missing=True)
app = modal.App("halo-blender-vllm", image=image)


@app.function(gpu="L40S", timeout=3600, volumes={"/root/.cache/huggingface": cache, "/adapters": adapters})
def run(tasks: list[dict], model: str, adapter: str, max_tokens: int, temperature: float, seed: int) -> list[dict]:
    from vllm import LLM, SamplingParams  # noqa: PLC0415  (vllm exists only inside this image)
    from vllm.lora.request import LoRARequest  # noqa: PLC0415

    llm = LLM(model=model, max_model_len=8192, enable_lora=bool(adapter), max_lora_rank=64, seed=seed,
              gpu_memory_utilization=0.9)
    params = SamplingParams(temperature=temperature, top_p=0.8 if temperature else 1.0, max_tokens=max_tokens, seed=seed)
    convs = [t["messages"] if "messages" in t else
             [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": t["prompt"]}] for t in tasks]
    lora = None
    if adapter:
        from huggingface_hub import snapshot_download  # noqa: PLC0415
        # "vol:<dir>" is an adapter uploaded to the blender-adapters volume; anything else is a Hub repo id.
        path = f"/adapters/{adapter[4:]}" if adapter.startswith("vol:") else snapshot_download(adapter)
        lora = LoRARequest("adapter", 1, path)
    outs = llm.chat(convs, params, lora_request=lora)
    cache.commit()
    rows = []
    for t, o in zip(tasks, outs):
        text = o.outputs[0].text
        rows.append({"id": t["id"], "model": model + (f"+{adapter}" if adapter else ""), "raw": text,
                     "code": extract_code(text), "finish": o.outputs[0].finish_reason,
                     "usage": {"in": len(o.prompt_token_ids), "out": len(o.outputs[0].token_ids)}})
    return rows


@app.local_entrypoint()
def main(tasks: str, model: str, out: str, adapter: str = "", max_tokens: int = 4096, temperature: float = 0.0,
         seed: int = 1):
    rows = [json.loads(line) for line in open(tasks, encoding="utf-8") if line.strip()]
    res = run.remote(rows, model, adapter, max_tokens, temperature, seed)
    with open(out, "w", encoding="utf-8") as fh:
        for r in res:
            fh.write(json.dumps(r) + "\n")
    print(f"wrote {len(res)} rows to {out}")
