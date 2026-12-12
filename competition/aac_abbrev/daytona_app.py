"""Run job scripts on one Daytona H100 inside a public Halo image, and fetch what they write.

    python competition/aac_abbrev/daytona_app.py snapshot --image serve          # once per image
    python competition/aac_abbrev/daytona_app.py up --job a1 --image serve [--put local:remote ...] [--ttl 300]
    python competition/aac_abbrev/daytona_app.py run --job a1 --script job.sh --tag decoders
    python competition/aac_abbrev/daytona_app.py wait --job a1 --tag decoders    # tails the log until it ends
    python competition/aac_abbrev/daytona_app.py fetch --job a1
    python competition/aac_abbrev/daytona_app.py down --job a1

`serve` is halo:vllm-0.32.0-1.3.1 (scoring), `train` is halo:hopper-1.3.1 (Halo's sft.py). `up` copies this
folder and the gpt-oss chat templates into the sandbox: to /repo for `serve`, into Halo's /workspace for
`train`. A script runs from that root with its output under /root/out, which `fetch` copies to
--runs/<job>/. A job keeps running when this process stops; `--ttl` deletes the sandbox whatever happens.
Needs DAYTONA_API_KEY. No other credential reaches the sandbox: the model and the data are public.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import shlex
import tarfile
import time
from pathlib import Path

from daytona import (CreateSandboxFromSnapshotParams, CreateSnapshotParams, Daytona, GpuType, Resources,
                     SessionExecuteRequest)

HERE = Path(__file__).parent
TEMPLATES = HERE.parent.parent / "jinja-templates" / "gpt-oss"
IMAGES = {"serve": "public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1", "train": "public.ecr.aws/whitecircle/halo:hopper-1.3.1"}
SNAPSHOTS = {"serve": "halo-vllm-0.32.0-1.3.1-h100", "train": "halo-hopper-1.3.1-h100"}
ROOTS = {"serve": "/repo", "train": "/workspace"}
SKIP = ("__pycache__", ".cache", "runs")
ENV = ("export HF_HOME=/root/hf HALO_DATA_ROOT=/root/scratch AAC_ABBREV_CACHE=/root/cache VLLM_SERVER_DEV_MODE=0 "
       "PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True; mkdir -p /root/scratch /root/out /root/cache; ")


def code_tarball() -> bytes:
    """This folder without the git-ignored training files, plus the chat templates, laid out as in the repository."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for path in sorted(HERE.rglob("*")):
            rel = path.relative_to(HERE)
            if path.is_file() and not set(rel.parts) & set(SKIP) and not (rel.parts[0] == "data" and rel.name.startswith("train")
                                                                         and rel.suffix == ".jsonl"):
                tar.add(path, f"competition/aac_abbrev/{rel.as_posix()}")
        for path in sorted(TEMPLATES.glob("*.jinja")):
            tar.add(path, f"jinja-templates/gpt-oss/{path.name}")
    return buf.getvalue()


def check(sb, cmd: str, timeout: int = 900) -> str:
    r = sb.process.exec(cmd, timeout=timeout)
    if r.exit_code != 0:
        raise RuntimeError(f"`{cmd}` exited {r.exit_code}: {(r.result or '')[-2000:]}")
    return r.result or ""


def state_path(runs: Path, job: str) -> Path:
    return runs / job / "state.json"


def load(d: Daytona, runs: Path, job: str):
    state = json.loads(state_path(runs, job).read_text(encoding="utf-8"))
    return d.get(state["sandbox"]), state


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["snapshot", "up", "run", "wait", "fetch", "down"])
    ap.add_argument("--job", default="")
    ap.add_argument("--image", choices=list(IMAGES), default="serve")
    ap.add_argument("--put", action="append", default=[], help="local file:remote path, uploaded by `up`")
    ap.add_argument("--script", default="")
    ap.add_argument("--tag", default="job")
    ap.add_argument("--ttl", type=int, default=300, help="minutes before Daytona deletes the sandbox regardless")
    ap.add_argument("--runs", default=os.environ.get("AAC_RUNS", str(HERE / "runs" / "daytona")))
    a = ap.parse_args()
    d, runs = Daytona(), Path(a.runs)

    if a.what == "snapshot":
        d.snapshot.create(CreateSnapshotParams(
            name=SNAPSHOTS[a.image], image=IMAGES[a.image], entrypoint=["sleep", "infinity"],
            resources=Resources(cpu=8, memory=64, disk=200, gpu=1, gpu_type=[GpuType.H100])),
            on_logs=lambda line: print(line, flush=True), timeout=0)
        print(f"snapshot {SNAPSHOTS[a.image]} is ready")
        return
    if a.what == "up":
        start = time.time()
        sb = d.create(CreateSandboxFromSnapshotParams(
            snapshot=SNAPSHOTS[a.image], name=f"aac-{a.job}", auto_stop_interval=0, auto_delete_interval=0,
            ttl_minutes=a.ttl, labels={"project": "aac-abbrev"}), timeout=0)
        state_path(runs, a.job).parent.mkdir(parents=True, exist_ok=True)
        state_path(runs, a.job).write_text(json.dumps({"sandbox": sb.id, "image": a.image, "tags": {}}), encoding="utf-8")
        root = ROOTS[a.image]
        sb.fs.upload_file(code_tarball(), "/root/code.tgz")
        check(sb, f"mkdir -p {root} /root/out && tar xzf /root/code.tgz -C {root} && nvidia-smi -L")
        for spec in a.put:
            local, remote = spec.rsplit(":", 1) if ":" in spec[2:] else (spec, "/root/" + Path(spec).name)
            check(sb, f"mkdir -p {shlex.quote(str(Path(remote).parent.as_posix()))}")
            sb.fs.upload_file(Path(local).read_bytes(), remote)
            print(f"put {local} -> {remote}")
        print(f"sandbox {sb.id} up after {time.time() - start:.0f} s")
        return

    sb, state = load(d, runs, a.job)
    root = ROOTS[state["image"]]
    if a.what == "run":
        sb.fs.upload_file(Path(a.script).read_bytes().replace(b"\r\n", b"\n"), f"/root/{a.tag}.sh")
        session = f"s-{a.tag}-{int(time.time())}"
        sb.process.create_session(session)
        cmd = (f"{ENV}cd {root} && bash /root/{a.tag}.sh > /root/out/{a.tag}.log 2>&1; "
               f"echo $? > /root/out/{a.tag}.exit")
        sb.process.execute_session_command(session, SessionExecuteRequest(command=cmd, run_async=True))
        state["tags"][a.tag] = session
        state_path(runs, a.job).write_text(json.dumps(state), encoding="utf-8")
        print(f"started {a.tag} in sandbox {sb.id}")
    elif a.what == "wait":
        while True:
            out = check(sb, f"tail -c 1500 /root/out/{a.tag}.log 2>/dev/null | tr '\\r' '\\n' | tail -n 4; "
                            f"echo; cat /root/out/{a.tag}.exit 2>/dev/null || echo RUNNING")
            lines = out.strip().splitlines()
            print("\n".join(x[:200] for x in lines[-5:]), flush=True)
            if lines and lines[-1].strip() != "RUNNING":
                raise SystemExit(int(lines[-1].strip()))
            time.sleep(60)
    elif a.what == "fetch":
        check(sb, "tar czf /root/fetch.tgz -C /root/out .")
        with tarfile.open(fileobj=io.BytesIO(sb.fs.download_file("/root/fetch.tgz")), mode="r:gz") as tar:
            tar.extractall(runs / a.job, filter="data")
        print(f"fetched to {runs / a.job}")
    elif a.what == "down":
        d.delete(sb)
        print(f"sandbox {sb.id} deleted")


if __name__ == "__main__":
    main()
