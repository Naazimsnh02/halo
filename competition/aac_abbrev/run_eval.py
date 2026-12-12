"""Score gpt-oss-20b, or an adapter on it, on abbreviated typing: one command, one GPU, no token.

    python competition/aac_abbrev/run_eval.py --seed 1                                   # the base model
    python competition/aac_abbrev/run_eval.py --seed 1 --adapter naazimsnh02/gpt-oss-20b-aac-abbrev-lora

Run it in Halo's serving image (public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1). It starts `vllm serve`
with gpt-oss's stock harmony template, runs eval.py against it and stops the server. Per-item results and the
server log go under --out, outside the repository.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
BASE = "openai/gpt-oss-20b"
TEMPLATE = HERE.parent.parent / "jinja-templates" / "gpt-oss" / "gpt-oss-harmony.jinja"
PARSER = "/opt/gpt_oss_reasoning_parser.py"  # ships in Halo's serving image


def serve_command(adapter: str, port: int) -> list[str]:
    cmd = ["vllm", "serve", BASE, "--served-model-name", "base", "--max-model-len", "2048", "--port", str(port),
           "--gpu-memory-utilization", "0.9", "--chat-template", str(TEMPLATE),
           "--reasoning-parser-plugin", PARSER, "--reasoning-parser", "openai_gptoss"]
    if adapter:
        if not Path(adapter).is_dir():
            from huggingface_hub import snapshot_download  # noqa: PLC0415 - only a Hub adapter needs it

            adapter = snapshot_download(adapter)
        cmd += ["--enable-lora", "--max-lora-rank", "32", "--lora-modules", f"tuned={adapter}"]
    return cmd


def wait_until_up(server: subprocess.Popen, port: int, log: Path, minutes: int) -> None:
    for _ in range(minutes * 12):
        if server.poll() is not None:
            sys.exit(f"vllm exited before it was ready:\n{log.read_text(errors='replace')[-4000:]}")
        try:
            if urllib.request.urlopen(f"http://localhost:{port}/health", timeout=5).status == 200:  # noqa: S310
                return
        except OSError:
            time.sleep(5)
    sys.exit(f"vllm was not ready after {minutes} minutes; see {log}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", default="", help="a LoRA adapter, as a Hub repository or a local folder")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--n", type=int, default=500, help="items per set")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--temperature", type=float, default=1.0, help="with --samples 1, 0 gives one greedy reply")
    ap.add_argument("--vocab", type=int, default=None, help="add a vocabulary line (see eval.py)")
    ap.add_argument("--ablate", default="none")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--out", default="/tmp/aac_abbrev_eval")
    ap.add_argument("--startup-minutes", type=int, default=40, help="the first start downloads the model")
    a = ap.parse_args()
    if not shutil.which("vllm"):
        sys.exit("vllm is not on PATH: run this in public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    log = out / "vllm.log"
    with log.open("w") as f:
        server = subprocess.Popen(serve_command(a.adapter, a.port), stdout=f, stderr=subprocess.STDOUT)
    try:
        wait_until_up(server, a.port, log, a.startup_minutes)
        code = subprocess.run(
            [sys.executable, str(HERE / "eval.py"), "--model", "tuned" if a.adapter else "base", "--seed", str(a.seed),
             "--n", str(a.n), "--samples", str(a.samples), "--ablate", a.ablate, "--out", str(out),
             "--temperature", str(a.temperature), *(["--vocab", str(a.vocab)] if a.vocab is not None else []),
             "--base-url", f"http://localhost:{a.port}/v1"], check=False).returncode
    finally:
        server.terminate()
        server.wait(timeout=60)
    sys.exit(code)


if __name__ == "__main__":
    main()
