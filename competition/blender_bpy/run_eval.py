"""Score a model on Blender scripting on one GPU, with no accounts or tokens: the rerun command.

    python competition/blender_bpy/run_eval.py --seed 1                                    # base model
    python competition/blender_bpy/run_eval.py --seed 1 --adapter naazimsnh02/qwen3-4b-blender-bpy-lora
    python competition/blender_bpy/run_eval.py --seed 1 --fresh-seed 4242                  # brand-new requests

Runs in Halo's serving image (vLLM 0.32.0). On first use it downloads the official Blender 5.3.1 Linux build into
--blender-dir. vLLM writes one script per request at temperature 0.7, top-p 0.8; each script runs in headless
Blender in an empty scene, and check.py checks the scene it leaves. Prints the pass rate and writes per-item
results to --out.
"""

import argparse
import concurrent.futures
import json
import os
import pathlib
import subprocess
import tarfile
import tempfile
import urllib.request

from check import score
from generate import extract_code
from tasks import SYSTEM_PROMPT, build

HERE = pathlib.Path(__file__).resolve().parent
MODEL = "Qwen/Qwen3-4B-Instruct-2507"
BLENDER_VERSION = "5.3.1"
BLENDER_URL = f"https://download.blender.org/release/Blender5.3/blender-{BLENDER_VERSION}-linux-x64.tar.xz"
SCRIPT_TIMEOUT_S = 60


def ensure_blender(root: pathlib.Path) -> pathlib.Path:
    exe = root / f"blender-{BLENDER_VERSION}-linux-x64" / "blender"
    if not exe.exists():
        root.mkdir(parents=True, exist_ok=True)
        archive = root / "blender.tar.xz"
        print(f"downloading {BLENDER_URL}", flush=True)
        urllib.request.urlretrieve(BLENDER_URL, archive)
        with tarfile.open(archive) as tar:
            tar.extractall(root, filter="tar")
        archive.unlink()
    probe = subprocess.run([str(exe), "-b", "--factory-startup", "-noaudio", "--python-expr",
                            "import bpy; print('BLENDER', bpy.app.version_string)"], capture_output=True, text=True)
    if "BLENDER " + BLENDER_VERSION not in probe.stdout:
        raise RuntimeError(f"Blender {BLENDER_VERSION} does not start here:\n{probe.stdout[-1500:]}{probe.stderr[-1500:]}")
    return exe


def generate(tasks: list[dict], model: str, adapter: str, seed: int, max_tokens: int) -> list[str]:
    from vllm import LLM, SamplingParams  # noqa: PLC0415  (only the serving image has vLLM)
    from vllm.lora.request import LoRARequest  # noqa: PLC0415

    llm = LLM(model=model, max_model_len=8192, enable_lora=bool(adapter), max_lora_rank=64, seed=seed,
              gpu_memory_utilization=0.85)
    params = SamplingParams(temperature=0.7, top_p=0.8, max_tokens=max_tokens, seed=seed)
    convs = [[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": t["prompt"]}] for t in tasks]
    lora = None
    if adapter:
        from huggingface_hub import snapshot_download  # noqa: PLC0415

        lora = LoRARequest("adapter", 1, adapter if os.path.isdir(adapter) else snapshot_download(adapter))
    return [o.outputs[0].text for o in llm.chat(convs, params, lora_request=lora)]


def run_script(exe: pathlib.Path, code: str, frames: list[int]) -> dict:
    if not code.strip():
        return {"error": "no script in the reply", "objects": {}}
    with tempfile.TemporaryDirectory() as d:
        script, out = pathlib.Path(d, "gen.py"), pathlib.Path(d, "out.json")
        script.write_text(code, encoding="utf-8")
        cmd = [str(exe), "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1", "--python",
               str(HERE / "scene_dump.py"), "--", str(script), str(out), ",".join(map(str, frames))]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=SCRIPT_TIMEOUT_S, cwd=d)
        except subprocess.TimeoutExpired:
            return {"error": f"timeout after {SCRIPT_TIMEOUT_S}s", "objects": {}}
        if not out.exists():
            return {"error": "blender exited without a dump: " + (p.stderr or p.stdout)[-600:], "objects": {}}
        try:
            return json.loads(out.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            return {"error": f"unreadable dump ({e})", "objects": {}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--adapter", default="", help="Hub repo id or local directory of a LoRA adapter")
    ap.add_argument("--set", default="test", help="test | test_para | handwritten | handwritten2")
    ap.add_argument("--fresh-seed", type=int, default=0, help="build new requests from this generator seed instead")
    ap.add_argument("--per-family", type=int, default=10, help="requests per task type with --fresh-seed")
    ap.add_argument("--blender-dir", default=os.path.join(os.environ.get("HALO_DATA_ROOT", "/tmp"), "blender"))
    ap.add_argument("--workers", type=int, default=max(2, (os.cpu_count() or 4) // 2))
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    exe = ensure_blender(pathlib.Path(a.blender_dir))
    if a.fresh_seed:
        tasks, name = build(a.fresh_seed, a.per_family), f"fresh{a.fresh_seed}"
    else:
        path = HERE / "data" / ("test_tasks.jsonl" if a.set == "test" else f"{a.set}.jsonl")
        tasks, name = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()], a.set
    texts = generate(tasks, a.model, a.adapter, a.seed, a.max_tokens)
    codes = [extract_code(t) for t in texts]
    with concurrent.futures.ThreadPoolExecutor(a.workers) as pool:
        dumps = list(pool.map(lambda tc: run_script(exe, tc[1], tc[0].get("frames", [])), zip(tasks, codes)))
    results = [{"id": t["id"], "family": t["family"], **score(t, d), "error": d.get("error"), "code": c}
               for t, d, c in zip(tasks, dumps, codes)]
    n = len(results)
    ran, passed = sum(r["ran"] for r in results) / n, sum(r["passed"] for r in results) / n
    out = a.out or f"blender_eval_{name}_{'adapter' if a.adapter else 'base'}_s{a.seed}.jsonl"
    with open(out, "w", encoding="utf-8") as fh:
        for r in results:
            fh.write(json.dumps(r) + "\n")
    print(json.dumps({"set": name, "n": n, "model": a.model, "adapter": a.adapter or None, "seed": a.seed,
                      "script_runs": round(ran, 4), "scene_correct": round(passed, 4), "results": out}))


if __name__ == "__main__":
    main()
