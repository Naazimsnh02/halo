"""Check run_eval.py the way the judges run it: inside Halo's public serving image, on one GPU, with no tokens.

    modal run rerun_modal.py --args "--seed 1 --adapter naazimsnh02/qwen3-4b-blender-bpy-lora"

Copies this folder into the image, runs `python competition/blender_bpy/run_eval.py <args>` with no HF token
and prints its output and wall time.
"""

import pathlib
import subprocess
import time

import modal

HERE = pathlib.Path(__file__).parent
image = (modal.Image.from_registry("public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.1")
         .entrypoint([])
         .add_local_dir(HERE, "/workspace/competition/blender_bpy", ignore=["runs", "__pycache__", "data/train*.jsonl",
                                                                            "data/replay*.jsonl"]))
app = modal.App("halo-blender-rerun", image=image)


@app.function(gpu="H100", timeout=3600, cpu=16.0, memory=65536)
def rerun(args: str) -> str:
    t0 = time.time()
    p = subprocess.run(f"cd /workspace && python competition/blender_bpy/run_eval.py {args}", shell=True,
                       capture_output=True, text=True)
    return f"exit {p.returncode}, {time.time() - t0:.0f} s\n{p.stdout[-3000:]}\n--- stderr tail ---\n{p.stderr[-3000:]}"


@app.local_entrypoint()
def main(args: str = "--seed 1"):
    print(rerun.remote(args))
