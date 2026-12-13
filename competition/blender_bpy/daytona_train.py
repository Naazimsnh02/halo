"""Train the LoRA with Halo SFT on one Daytona H100 inside the public Halo image, then fetch the adapter.

    python daytona_train.py --job r1 [--extra "--num_train_epochs=1"] [--ttl 180]

Ships competition/blender_bpy as committed at --ref plus the two data files (git-ignored: they live on the Hub),
saving their md5s. Only the Hugging Face token reaches the sandbox, as the Daytona secret `hf-token`. The sandbox
is deleted when the job ends, fails or is interrupted, and --ttl deletes it even if this host dies.
"""

import argparse
import hashlib
import io
import pathlib
import shlex
import subprocess
import tarfile
import time

from daytona import (CreateSandboxFromImageParams, CreateSandboxFromSnapshotParams, Daytona, GpuType, Resources,
                     SessionExecuteRequest)

HERE = pathlib.Path(__file__).parent
IMAGE = "public.ecr.aws/whitecircle/halo:hopper-1.3.1"
SNAPSHOT = "halo-hopper-1.3.1-h100"  # IMAGE prebuilt with 1x H100, 8 vCPU, 64 GiB, 200 GB
CONFIG = "competition/blender_bpy/configs/qwen3-4b-blender-lora.yaml"
REMOTE = "/workspace/competition/blender_bpy"
DATA = ["data/train.jsonl", "data/train_free.jsonl", "data/replay.jsonl"]
ENV = ("export HF_HOME=/root/hf HALO_DATA_ROOT=/root/scratch PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True; "
       "mkdir -p /root/scratch /root/out; ")
MIN_TFLOPS = 400  # a healthy H100 sustains about 600-700 bf16 TFLOPS on gpu_bench.py's matmul


def check(sb, cmd: str, timeout: int = 600) -> str:
    r = sb.process.exec(cmd, timeout=timeout)
    if r.exit_code != 0:
        raise RuntimeError(f"`{cmd}` exited {r.exit_code}: {(r.result or '')[-2000:]}")
    return r.result or ""


def run(sb, cmd: str, log: pathlib.Path, poll: int = 30) -> int:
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
        for line in text[shown:].splitlines()[-2:]:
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
    ap.add_argument("--config", default=CONFIG)
    ap.add_argument("--extra", default="")
    ap.add_argument("--ref", default="HEAD", help="git commit to ship, or WORKTREE for the folder as it is on disk")
    ap.add_argument("--ttl", type=int, default=180)
    a = ap.parse_args()
    out = HERE / "runs" / "daytona" / a.job
    out.mkdir(parents=True, exist_ok=True)
    if a.ref == "WORKTREE":
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            for p in sorted(HERE.rglob("*")):
                rel = p.relative_to(HERE)
                if p.is_file() and rel.parts[0] not in ("runs", "data", "__pycache__") and "__pycache__" not in rel.parts:
                    tar.add(p, arcname=str(rel).replace("\\", "/"))
        bundle = buf.getvalue()
        ref = "worktree md5 " + hashlib.md5(bundle).hexdigest()
    else:
        root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, check=True, capture_output=True,
                              text=True).stdout.strip()
        ref = subprocess.run(["git", "rev-parse", a.ref], cwd=root, check=True, capture_output=True,
                             text=True).stdout.strip()
        bundle = subprocess.run(["git", "archive", "--format=tar.gz", f"{ref}:competition/blender_bpy"], cwd=root,
                                check=True, capture_output=True).stdout
    d = Daytona()
    t0 = time.time()
    sb = None
    try:
        common = dict(name=f"blender-{a.job}", auto_stop_interval=0, auto_delete_interval=0, ttl_minutes=a.ttl, spot=False,
                      secrets={"HF_TOKEN": "hf-token"}, labels={"project": "blender-bpy"})
        ready = {x.name for x in d.snapshot.list().items if str(x.state).upper().endswith("ACTIVE")}
        if SNAPSHOT in ready:
            params = CreateSandboxFromSnapshotParams(snapshot=SNAPSHOT, **common)
        else:
            print(f"snapshot {SNAPSHOT} not active; building from {IMAGE}", flush=True)
            params = CreateSandboxFromImageParams(image=IMAGE, resources=Resources(
                cpu=8, memory=64, disk=200, gpu=1, gpu_type=[GpuType.H100]), **common)
        for _ in range(3):
            sb = d.create(params, timeout=0)
            sb.fs.upload_file(bundle, "/root/code.tgz")
            check(sb, f"rm -rf {REMOTE} && mkdir -p {REMOTE} && tar xzf /root/code.tgz -C {REMOTE}")
            lines = check(sb, f"cd {REMOTE} && python gpu_bench.py", 300).strip().splitlines()
            print(f"sandbox {sb.id} ready after {time.time() - t0:.0f} s; {lines[0]} TFLOPS; {lines[-1]}", flush=True)
            if int(lines[0]) >= MIN_TFLOPS:
                break
            d.delete(sb)
            sb = None
        if sb is None:
            raise RuntimeError("three sandboxes in a row had a throttled GPU")
        (out / "ref.txt").write_text(ref + "\n", encoding="utf-8")
        with open(out / "data_md5.txt", "w", encoding="utf-8") as f:
            for rel in DATA:
                blob = (HERE / rel).read_bytes()
                sb.fs.upload_file(blob, f"{REMOTE}/{rel}")
                f.write(f"{hashlib.md5(blob).hexdigest()}  {rel}\n")
        cmd = f"cd /workspace && python scripts/training/sft.py {a.config} --output_dir=/root/out/{a.job} {a.extra}"
        if run(sb, cmd, out / "train.log") != 0:
            raise RuntimeError(f"training failed; see {out / 'train.log'}")
        last = check(sb, f"ls -d /root/out/{a.job}/checkpoint-* | sort -t- -k2 -n | tail -1").strip()
        fetch(sb, last, out / "adapter")
        print(f"adapter {last} -> {out / 'adapter'}", flush=True)
    finally:
        if sb is not None:
            d.delete(sb)
            print(f"sandbox deleted after {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
