"""Run generated Blender scripts headless in Modal sandboxed containers and return each scene dump.

    modal run competition/blender_bpy/blender_modal.py --inp scripts.jsonl --out dumps.jsonl

Each input row holds `id`, `code` and optional `frames` (list of ints). Each output row holds `id` and `dump`
(scene_dump.py's JSON, or {"error": ...} on a timeout or a Blender crash).
"""

import json
import pathlib
import subprocess
import tempfile

import modal

BLENDER_VERSION = "5.3.1"
BLENDER_URL = f"https://download.blender.org/release/Blender5.3/blender-{BLENDER_VERSION}-linux-x64.tar.xz"
SCRIPT_TIMEOUT_S = 60
HERE = pathlib.Path(__file__).parent

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("wget", "xz-utils", "libxi6", "libxrender1", "libxkbcommon0", "libsm6", "libgl1", "libegl1",
                 "libxfixes3", "libxxf86vm1", "libx11-6", "libxext6", "libglib2.0-0")
    .run_commands(f"wget -q {BLENDER_URL} -O /tmp/b.tar.xz && mkdir -p /opt/blender && "
                  "tar -xJf /tmp/b.tar.xz -C /opt/blender --strip-components=1 && rm /tmp/b.tar.xz",
                  "/opt/blender/blender -b --factory-startup --python-expr 'import bpy; print(bpy.app.version_string)'")
    .add_local_file(HERE / "scene_dump.py", "/opt/scene_dump.py")
)
app = modal.App("halo-blender-bpy", image=image)


def run_one(code: str, frames: list[int]) -> dict:
    with tempfile.TemporaryDirectory() as d:
        script, out = pathlib.Path(d, "gen.py"), pathlib.Path(d, "out.json")
        script.write_text(code, encoding="utf-8")
        cmd = ["/opt/blender/blender", "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1",
               "--python", "/opt/scene_dump.py", "--", str(script), str(out), ",".join(map(str, frames))]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=SCRIPT_TIMEOUT_S, cwd=d)
        except subprocess.TimeoutExpired:
            return {"error": f"timeout after {SCRIPT_TIMEOUT_S}s", "objects": {}}
        if not out.exists():
            return {"error": "blender exited without a dump: " + (p.stderr or p.stdout)[-600:], "objects": {}}
        text = out.read_text(encoding="utf-8")
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            return {"error": f"unreadable dump ({e}): {text[max(0, e.pos - 200):e.pos + 100]}", "objects": {}}


@app.function(cpu=2.0, memory=4096, timeout=1800, max_containers=40)
def run_batch(rows: list[dict]) -> list[dict]:
    return [{"id": r["id"], "dump": run_one(r["code"], r.get("frames", []))} for r in rows]


@app.local_entrypoint()
def main(inp: str, out: str, batch: int = 8):
    rows = [json.loads(line) for line in open(inp, encoding="utf-8") if line.strip()]
    batches = [rows[i:i + batch] for i in range(0, len(rows), batch)]
    with open(out, "w", encoding="utf-8") as fh:
        for res in run_batch.map(batches):
            for r in res:
                fh.write(json.dumps(r) + "\n")
    print(f"ran {len(rows)} scripts -> {out}")
