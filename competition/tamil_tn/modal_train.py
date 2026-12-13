"""Run Halo SFT on a Modal GPU inside the official Halo image (public.ecr.aws/whitecircle/halo:hopper-1.3.1).

    modal run modal_train.py --run smoke --extra "--max_steps=20"
    modal run modal_train.py --run v1 --push-repo naazimsnh02/tamil-tn-ministral3-8b-lora
    modal run modal_train.py::evaluate --adapter /ckpt/v2/checkpoint-792 --seeds 1,2,3   # eval_hf.py in the image

Only competition/tamil_tn is uploaded (the image holds Halo's source at /workspace); checkpoints and logs go to
the `tamil-tn-ckpt` volume, and only HF_TOKEN leaves the host.
"""

from __future__ import annotations

import os
import pathlib

import modal

HERE = pathlib.Path(__file__).parent
CONFIG = "competition/tamil_tn/configs/ministral3-8b-tamil-tn-lora.yaml"

image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:hopper-1.3.1")
    .env({"HF_HOME": "/hf", "HALO_DATA_ROOT": "/ckpt/scratch", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"})
    .add_local_dir(HERE, "/workspace/competition/tamil_tn", ignore=["runs", "__pycache__", "*.log"])
)
hf_vol = modal.Volume.from_name("hf-cache", create_if_missing=True)
ckpt_vol = modal.Volume.from_name("tamil-tn-ckpt", create_if_missing=True)
app = modal.App("tamil-tn-train", image=image)


@app.function(gpu="H100", timeout=4 * 3600, volumes={"/hf": hf_vol, "/ckpt": ckpt_vol},
              secrets=[modal.Secret.from_dict({"HF_TOKEN": os.environ.get("HF_TOKEN", "")})])
def train(run: str, config: str, extra: str, push_repo: str) -> str:
    import shlex  # noqa: PLC0415
    import subprocess  # noqa: PLC0415

    out, log_path = f"/ckpt/{run}", f"/ckpt/logs/{run}.log"  # Halo refuses a non-empty output_dir
    os.makedirs("/ckpt/logs", exist_ok=True)
    os.makedirs("/ckpt/scratch", exist_ok=True)
    cmd = ["python", "scripts/training/sft.py", config, f"--output_dir={out}", *shlex.split(extra)]
    print("+", " ".join(cmd), flush=True)
    with open(log_path, "w") as log:
        proc = subprocess.Popen(cmd, cwd="/workspace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        tail: list[str] = []
        for line in proc.stdout:
            log.write(line)
            print(line, end="", flush=True)
            tail = (tail + [line])[-60:]
        code = proc.wait()
    ckpt_vol.commit()
    hf_vol.commit()
    if code != 0:
        raise RuntimeError(f"sft.py exited {code}:\n{''.join(tail)}")
    if push_repo:
        from huggingface_hub import HfApi  # noqa: PLC0415
        api = HfApi()
        api.create_repo(push_repo, private=True, exist_ok=True)
        api.upload_folder(folder_path=out, repo_id=push_repo, allow_patterns=["*.json", "*.safetensors", "*.md"],
                          ignore_patterns=["checkpoint-*/*"])
        api.upload_file(path_or_fileobj=log_path, path_in_repo="train.log", repo_id=push_repo)
    return "".join(tail)


@app.function(gpu="H100", timeout=2 * 3600, volumes={"/hf": hf_vol, "/ckpt": ckpt_vol},
              secrets=[modal.Secret.from_dict({"HF_TOKEN": os.environ.get("HF_TOKEN", "")})])
def run_eval(adapter: str, seed: int) -> str:
    import subprocess  # noqa: PLC0415

    cmd = ["python", "competition/tamil_tn/eval_hf.py", "--seed", str(seed), "--out", f"/ckpt/evals/{adapter.strip('/').replace('/', '_') or 'base'}"]
    cmd += ["--adapter", adapter] if adapter else []
    proc = subprocess.run(cmd, cwd="/workspace", capture_output=True, text=True)
    ckpt_vol.commit()
    hf_vol.commit()
    if proc.returncode != 0:
        raise RuntimeError(proc.stdout[-3000:] + proc.stderr[-3000:])
    return "\n".join(line for line in proc.stdout.splitlines() if not line.split("/")[0].isdigit())


@app.local_entrypoint()
def evaluate(adapter: str = "", seeds: str = "1,2,3"):
    for seed, text in zip(seeds.split(","), run_eval.starmap([(adapter, int(s)) for s in seeds.split(",")])):
        print(f"=== seed {seed}\n{text}")


@app.local_entrypoint()
def main(run: str = "smoke", config: str = CONFIG, extra: str = "", push_repo: str = ""):
    print(train.remote(run, config, extra, push_repo)[-3000:])
