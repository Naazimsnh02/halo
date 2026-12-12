"""Train and score on Modal, inside the public Halo images (run from the repository root).

    modal run competition/aac_abbrev/modal_app.py::train --run smoke --extra "--max_steps=30"
    modal run competition/aac_abbrev/modal_app.py::train --run v1
    modal run competition/aac_abbrev/modal_app.py::score                                  # the base model
    modal run competition/aac_abbrev/modal_app.py::score --adapter /ckpt/v1               # base and adapter
    modal run competition/aac_abbrev/modal_app.py::score --reasoning --n 150 --samples 5  # base, reasoning on

Training uses halo:hopper-1.3.1 and Halo's own scripts/training/sft.py. Scoring starts `vllm serve` from
halo:vllm-0.32.0-1.3.1 with the training chat template and runs eval.py against it. Checkpoints, logs and
per-item results go to the `aac-ckpt` volume. No token leaves the host: the model and the data are public.
"""
from __future__ import annotations

import pathlib

import modal

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
BASE = "openai/gpt-oss-20b"
CONFIG = "competition/aac_abbrev/configs/gpt-oss-20b-aac-lora.yaml"
SKIP = ["__pycache__", ".cache", "*.log", "runs"]

train_image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:hopper-1.3.1")
    .env({"HF_HOME": "/hf", "HALO_DATA_ROOT": "/ckpt/scratch", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"})
    .add_local_dir(HERE, "/workspace/competition/aac_abbrev", ignore=SKIP)
)
serve_image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1")
    .entrypoint([])
    .env({"VLLM_SERVER_DEV_MODE": "0", "HF_HOME": "/hf"})
    .add_local_dir(HERE, "/task/aac_abbrev", ignore=[*SKIP, "data/train.jsonl"])
    .add_local_dir(ROOT / "jinja-templates" / "gpt-oss", "/task/templates")
)
repro_image = (  # the repository layout run_eval.py expects, for the one-command check
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1")
    .entrypoint([])
    .env({"VLLM_SERVER_DEV_MODE": "0", "HF_HOME": "/hf", "AAC_ABBREV_CACHE": "/ckpt/cache"})
    .add_local_dir(HERE, "/repo/competition/aac_abbrev", ignore=[*SKIP, "data/train*.jsonl"])
    .add_local_dir(ROOT / "jinja-templates" / "gpt-oss", "/repo/jinja-templates/gpt-oss")
)
hf_vol = modal.Volume.from_name("aac-hf", create_if_missing=True, version=2)
ckpt_vol = modal.Volume.from_name("aac-ckpt", create_if_missing=True, version=2)
app = modal.App("aac-abbrev")
VOLUMES = {"/hf": hf_vol, "/ckpt": ckpt_vol}


def _stream(cmd: list[str], cwd: str, log_path: str) -> tuple[int, str]:
    import subprocess  # noqa: PLC0415

    tail: list[str] = []
    with open(log_path, "w") as log:
        proc = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            log.write(line)
            print(line, end="", flush=True)
            tail = (tail + [line])[-80:]
        return proc.wait(), "".join(tail)


@app.function(image=train_image, gpu="H100", timeout=6 * 3600, volumes=VOLUMES)
def train_remote(run: str, config: str, extra: str) -> str:
    import os  # noqa: PLC0415
    import shlex  # noqa: PLC0415

    os.makedirs("/ckpt/logs", exist_ok=True)
    os.makedirs("/ckpt/scratch", exist_ok=True)
    cmd = ["python", "scripts/training/sft.py", config, f"--output_dir=/ckpt/{run}", *shlex.split(extra)]
    print("+", " ".join(cmd), flush=True)
    code, tail = _stream(cmd, "/workspace", f"/ckpt/logs/{run}.log")
    ckpt_vol.commit()
    hf_vol.commit()
    if code != 0:
        raise RuntimeError(f"sft.py exited {code}:\n{tail}")
    return tail


@app.function(image=serve_image, gpu="H100", timeout=3 * 3600, volumes=VOLUMES)
def score_remote(adapter: str, seeds: str, n: int, samples: int, tag: str, reasoning: bool, general: bool = False,
                 replay: bool = False, ablate: str = "", extra: str = "") -> str:
    import os  # noqa: PLC0415
    import subprocess  # noqa: PLC0415
    import time  # noqa: PLC0415
    import urllib.request  # noqa: PLC0415

    os.makedirs("/ckpt/logs", exist_ok=True)
    serve = ["vllm", "serve", BASE, "--served-model-name", "base", "--max-model-len", "2048", "--port", "8000",
             "--gpu-memory-utilization", "0.9"]
    if reasoning:  # the base as shipped: harmony prompt, analysis channel split off by Halo's parser plugin
        serve += ["--chat-template", "/task/templates/gpt-oss-harmony.jinja", "--reasoning-parser-plugin",
                  "/opt/gpt_oss_reasoning_parser.py", "--reasoning-parser", "openai_gptoss"]
    else:
        serve += ["--chat-template", "/task/templates/gpt-oss-multiturn.jinja"]
    if general or replay:  # tool calls need Halo's text tool parser
        serve += ["--enable-auto-tool-choice", "--tool-parser-plugin", "/opt/gpt_oss_text_tool_parser.py",
                  "--tool-call-parser", "gpt_oss_text"]
    if adapter:
        serve += ["--enable-lora", "--max-lora-rank", "32", "--lora-modules", f"tuned={adapter}"]
    print("+", " ".join(serve), flush=True)
    server_log = open(f"/ckpt/logs/serve_{tag}.log", "w")
    server = subprocess.Popen(serve, stdout=server_log, stderr=subprocess.STDOUT)
    try:
        for _ in range(240):
            if server.poll() is not None:
                break
            try:
                if urllib.request.urlopen("http://localhost:8000/health", timeout=5).status == 200:  # noqa: S310
                    break
            except OSError:
                time.sleep(5)
        else:
            raise RuntimeError("vllm did not come up in 20 minutes")
        if server.poll() is not None:
            server_log.flush()
            raise RuntimeError("vllm exited:\n" + open(server_log.name).read()[-6000:])
        hf_vol.commit()
        out = []
        if replay:
            code, tail = _stream(["python3", "make_replay.py", "answers", *extra.split()],
                                 "/task/aac_abbrev", "/ckpt/logs/replay.log")
            if code != 0:
                raise RuntimeError(f"make_replay.py exited {code}:\n{tail}")
            return tail
        for ab in ablate.split(",") if ablate else []:  # the tuned model only, one part removed at a time
            for seed in seeds.split(","):
                cmd = ["python3", "eval.py", "--model", "tuned", "--seed", seed, "--n", str(n), "--samples",
                       str(samples), "--ablate", ab, "--out", f"/ckpt/evals/{tag}_{ab}"]
                code, tail = _stream(cmd, "/task/aac_abbrev", f"/ckpt/logs/eval_{tag}_{ab}_s{seed}.log")
                if code != 0:
                    raise RuntimeError(f"eval.py exited {code}:\n{tail}")
                out.append(tail)
        if ablate:
            return "\n".join(out)
        for model in ["base", "tuned"] if adapter else ["base"]:
            if general:
                code, tail = _stream(["python3", "general_check.py", "--model", model, "--n", str(n), *extra.split()],
                                     "/task/aac_abbrev", f"/ckpt/logs/general_{tag}_{model}.log")
                if code != 0:
                    raise RuntimeError(f"general_check.py exited {code}:\n{tail}")
                out.append(tail)
                continue
            for seed in seeds.split(","):
                cmd = ["python3", "eval.py", "--model", model, "--seed", seed, "--n", str(n), "--samples", str(samples),
                       "--out", f"/ckpt/evals/{tag}"]
                code, tail = _stream(cmd, "/task/aac_abbrev", f"/ckpt/logs/eval_{tag}_{model}_s{seed}.log")
                if code != 0:
                    raise RuntimeError(f"eval.py exited {code}:\n{tail}\n--- server ---\n"
                                       + open(server_log.name).read()[-3000:])
                out.append(tail)
        return "\n".join(out)
    finally:
        server.terminate()
        ckpt_vol.commit()


@app.local_entrypoint()
def train(run: str = "smoke", config: str = CONFIG, extra: str = ""):
    print(train_remote.remote(run, config, extra)[-4000:])


@app.local_entrypoint()
def score(adapter: str = "", seeds: str = "1", n: int = 500, samples: int = 24, tag: str = "", reasoning: bool = False):
    tag = tag or (adapter.strip("/").replace("/", "_") if adapter else "base") + ("_reasoning" if reasoning else "")
    print(score_remote.remote(adapter, seeds, n, samples, tag, reasoning)[-6000:])


@app.local_entrypoint()
def general(adapter: str = "", n: int = 200, tag: str = "", extra: str = ""):
    """GSM8K under the stock harmony template with reasoning on, base and (with --adapter) tuned."""
    tag = tag or (adapter.strip("/").replace("/", "_") if adapter else "base")
    print(score_remote.remote(adapter, "", n, 1, tag, True, True, False, "", extra)[-9000:])


@app.local_entrypoint()
def replay(extra: str = "--out /ckpt/replay/replay.jsonl"):
    """The base model's reasoned answers to a prompt file (make_replay.py answers), written to the volume."""
    print(score_remote.remote("", "", 0, 1, "replay", True, False, True, "", extra)[-2000:])


@app.local_entrypoint()
def ablate(adapter: str, parts: str = "no_context,no_filter,no_hints", seeds: str = "1", n: int = 500,
           samples: int = 24, tag: str = "ablate"):
    """The tuned model with one part of the system removed at a time (eval.py --ablate)."""
    print(score_remote.remote(adapter, seeds, n, samples, tag, True, False, False, parts)[-6000:])


def _reproduce(adapter: str, seed: int, tag: str, extra: str) -> str:
    import os  # noqa: PLC0415
    import time  # noqa: PLC0415

    os.makedirs("/ckpt/logs", exist_ok=True)
    cmd = ["python", "competition/aac_abbrev/run_eval.py", "--seed", str(seed), "--out", f"/ckpt/evals/{tag}", *extra.split()]
    start = time.monotonic()
    code, tail = _stream(cmd + (["--adapter", adapter] if adapter else []), "/repo", f"/ckpt/logs/reproduce_{tag}.log")
    hf_vol.commit()
    ckpt_vol.commit()
    if code != 0:
        raise RuntimeError(f"run_eval.py exited {code}:\n{tail}")
    return tail + f"\nwall clock: {(time.monotonic() - start) / 60:.1f} minutes"


@app.function(image=repro_image, gpu="H100", timeout=3 * 3600, volumes=VOLUMES)
def reproduce_remote(adapter: str, seed: int, tag: str, extra: str = "") -> str:
    return _reproduce(adapter, seed, tag, extra)


@app.function(image=repro_image, gpu="L40S", timeout=3 * 3600, volumes=VOLUMES)
def reproduce_l40s(adapter: str, seed: int, tag: str, extra: str = "") -> str:
    return _reproduce(adapter, seed, tag, extra)


@app.local_entrypoint()
def reproduce(adapter: str = "", seed: int = 1, tag: str = "repro", gpu: str = "H100", extra: str = ""):
    """run_eval.py as the manifest gives it, in the serving image, from the repository root (--gpu L40S: a smaller card)."""
    print((reproduce_l40s if gpu == "L40S" else reproduce_remote).remote(adapter, seed, tag, extra)[-5000:])
