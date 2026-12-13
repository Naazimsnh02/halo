"""Run Halo SFT, eval_hf.py and hf_predict.py on one Daytona H100 inside the Halo image, then fetch the results.

    python daytona_run.py --job v6a --train v6a [--extra "--max_steps=20"] --eval-seeds 1,2,3 \
        --predict data/gsm8k_200.jsonl:gsm8k.jsonl:1024 [--adapter <repo id>] [--ttl 200]

The code shipped is competition/tamil_tn at the git commit --ref; data/train.jsonl (git-ignored) is rebuilt in
the sandbox by build_sets.py, whose output is deterministic, and its md5 is saved. Steps run in this order in one sandbox: train, eval (the trained adapter, or --adapter, or the base model with
--eval-base), predictions. Everything lands in runs/daytona/<job>/ (log, adapter, evals, predictions). Only the
Hugging Face token reaches the sandbox, as the Daytona secret `hf-token` (sent to huggingface.co only). The
sandbox is deleted when the job ends, fails or is interrupted, and `--ttl` deletes it even if this host dies.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import pathlib
import shlex
import subprocess
import tarfile
import time

from daytona import Daytona
from daytona.v0 import (CreateSandboxFromImageParams, CreateSandboxFromSnapshotParams, GpuType, Resources,
                       SessionExecuteRequest)

HERE = pathlib.Path(__file__).parent
IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.1"
SNAPSHOT = "halo-hopper-1.3.1-h100"  # IMAGE prebuilt with 1x H100, 8 vCPU, 64 GiB, 200 GB
CONFIG = "competition/tamil_tn/configs/ministral3-8b-tamil-tn-lora.yaml"
REMOTE = "/workspace/competition/tamil_tn"
ENV = "export HF_HOME=/root/hf HALO_DATA_ROOT=/root/scratch PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True; mkdir -p /root/scratch /root/out; "


def code_tarball(ref: str) -> bytes:
    """competition/tamil_tn as committed at `ref`, so a run never picks up uncommitted edits."""
    data = subprocess.run(["git", "archive", "--format=tar.gz", f"{ref}:competition/tamil_tn"],
                          cwd=HERE.parent.parent, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        if "eval_hf.py" not in tar.getnames():
            raise RuntimeError(f"git archive of {ref} holds no competition/tamil_tn/eval_hf.py")
    return data


def check(sb, cmd: str, timeout: int = 600) -> str:
    """Runs a short setup command and raises with its output when it fails."""
    r = sb.process.exec(cmd, timeout=timeout)
    if r.exit_code != 0:
        raise RuntimeError(f"`{cmd}` exited {r.exit_code}: {(r.result or '')[-2000:]}")
    return r.result or ""


GPU_CHECK = f"cd {REMOTE} && python gpu_bench.py"
MIN_TFLOPS = 400  # a healthy H100 sustains about 600-700 bf16 TFLOPS on this matmul; a throttled one far less


def gpu_healthy(sb) -> tuple[bool, str]:
    """Runs a 20 s bf16 matmul benchmark; False when the GPU is throttled (a node fault seen in practice)."""
    lines = check(sb, GPU_CHECK, 300).strip().splitlines()
    tflops = int(lines[0])
    return tflops >= MIN_TFLOPS, f"{tflops} TFLOPS; temp, SM clock, throttle: {lines[-1]}"


def run(sb, cmd: str, log: pathlib.Path, poll: int = 30) -> int:
    """Runs `cmd` in its own session, mirrors its output to `log`, and returns the exit code."""
    session = f"s{int(time.time())}"
    sb.process.create_session(session)
    cid = sb.process.execute_session_command(session, SessionExecuteRequest(command=ENV + cmd, run_async=True)).cmd_id
    print(f"+ {cmd}", flush=True)
    shown = 0
    while True:
        time.sleep(poll)
        logs = sb.process.get_session_command_logs(session, cid)
        text = (logs.output if hasattr(logs, "output") else str(logs)) or ""
        log.write_text(text, encoding="utf-8")
        for line in text[shown:].splitlines()[-3:]:
            print("  " + line[:200], flush=True)
        shown = len(text)
        code = sb.process.get_session_command(session, cid).exit_code
        if code is not None:
            print(f"  exit {code}", flush=True)
            return code


def fetch(sb, remote_dir: str, local: pathlib.Path) -> None:
    check(sb, f"tar czf /root/fetch.tgz -C {shlex.quote(remote_dir)} .")
    data = sb.fs.download_file("/root/fetch.tgz")
    local.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        tar.extractall(local, filter="data")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--train", default="", help="run name; trains with --config and --extra")
    ap.add_argument("--config", default=CONFIG)
    ap.add_argument("--extra", default="")
    ap.add_argument("--adapter", default="", help="adapter to evaluate when not training (Hub repo id)")
    ap.add_argument("--eval-base", action="store_true")
    ap.add_argument("--eval-seeds", default="")
    ap.add_argument("--predict", action="append", default=[], help="gold:out[:max_tokens[:split]], gold relative to this folder")
    ap.add_argument("--ref", default="HEAD", help="git commit whose competition/tamil_tn is shipped")
    ap.add_argument("--upload", action="append", default=[], help="extra local file (path relative to this folder, not in git)")
    ap.add_argument("--ttl", type=int, default=200, help="minutes before Daytona deletes the sandbox regardless")
    args = ap.parse_args()

    out = HERE / "runs" / "daytona" / args.job
    out.mkdir(parents=True, exist_ok=True)
    d = Daytona()
    t0 = time.time()
    sb = None
    try:
        common = dict(name=f"tn-{args.job}", auto_stop_interval=0, auto_delete_interval=0, ttl_minutes=args.ttl,
                      secrets={"HF_TOKEN": "hf-token"}, labels={"project": "tamil-tn"})
        ready = {x.name for x in d.v0.snapshot.list().items if str(x.state).endswith("ACTIVE")}
        if SNAPSHOT in ready:
            params = CreateSandboxFromSnapshotParams(snapshot=SNAPSHOT, **common)
        else:
            print(f"snapshot {SNAPSHOT} not active; building from {IMAGE} (about 15 min)", flush=True)
            params = CreateSandboxFromImageParams(image=IMAGE, resources=Resources(
                cpu=8, memory=64, disk=200, gpu=1, gpu_type=[GpuType.H100]), **common)
        ref = subprocess.run(["git", "rev-parse", args.ref], cwd=HERE, check=True, capture_output=True, text=True).stdout.strip()
        bundle = code_tarball(ref)
        for _ in range(3):
            sb = d.v0.create(params, timeout=0)
            sb.fs.upload_file(bundle, "/root/code.tgz")
            check(sb, f"rm -rf {REMOTE} && mkdir -p {REMOTE} && tar xzf /root/code.tgz -C {REMOTE} && ls {REMOTE}/configs")
            ok, health = gpu_healthy(sb)
            print(f"sandbox {sb.id} ready after {time.time() - t0:.0f} s; GPU {health}", flush=True)
            if ok:
                break
            d.v0.delete(sb)
            sb = None
            print("GPU below the health bar; trying another sandbox", flush=True)
        if sb is None:
            raise RuntimeError("three sandboxes in a row had a throttled GPU")
        (out / "ref.txt").write_text(ref + "\n", encoding="utf-8")
        for rel in args.upload:
            data = (HERE / rel).read_bytes()
            sb.fs.upload_file(data, f"{REMOTE}/{rel}")
            with open(out / "uploads.txt", "a", encoding="utf-8") as f:
                f.write(f"{hashlib.md5(data).hexdigest()}  {rel}\n")

        adapter = args.adapter
        if args.train:
            md5 = check(sb, f"cd {REMOTE} && python build_sets.py > /root/build.log 2>&1 && md5sum data/train.jsonl", 1800)
            (out / "train_md5.txt").write_text(md5, encoding="utf-8")
            print("train.jsonl", md5.strip(), flush=True)
            cmd = f"cd /workspace && python scripts/training/sft.py {args.config} --output_dir=/root/out/{args.train} {args.extra}"
            code = run(sb, cmd, out / "train.log")
            if code != 0:
                raise RuntimeError(f"training exited {code}; see {out / 'train.log'}")
            fetch(sb, f"/root/out/{args.train}", out / "adapter")
            last = check(sb, f"ls -d /root/out/{args.train}/checkpoint-* | sort -t- -k2 -n | tail -1").strip()
            print(f"trained adapter: {last}", flush=True)
            adapter = args.adapter or last
        for seed in filter(None, args.eval_seeds.split(",")):
            flag = "" if args.eval_base else f"--adapter {shlex.quote(adapter)}"
            cmd = f"cd /workspace && python {REMOTE}/eval_hf.py --seed {seed} --out /root/out/eval {flag}"
            if run(sb, cmd, out / f"eval_seed{seed}.log") != 0:
                raise RuntimeError(f"eval seed {seed} failed; see {out}")
        if args.eval_seeds:
            fetch(sb, "/root/out/eval", out / "eval")
        for spec in args.predict:
            gold, name, *rest = spec.split(":")
            tokens = rest[0] if rest and rest[0] else "1024"
            split = f"--split {shlex.quote(rest[1])}" if len(rest) > 1 else ""
            flag = "" if args.eval_base or not adapter else f"--adapter {shlex.quote(adapter)}"
            cmd = (f"cd {REMOTE} && python hf_predict.py --gold {gold} --out /root/out/pred/{name} "
                   f"--max-tokens {tokens} {split} {flag}")
            check(sb, "mkdir -p /root/out/pred")
            if run(sb, cmd, out / f"predict_{name}.log") != 0:
                raise RuntimeError(f"predict {name} failed; see {out}")
        if args.predict:
            fetch(sb, "/root/out/pred", out / "pred")
    finally:
        if sb is not None:
            d.v0.delete(sb)
            print(f"sandbox deleted after {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
