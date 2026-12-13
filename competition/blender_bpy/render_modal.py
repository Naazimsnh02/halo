"""Render preview images of generated scripts' scenes on Modal (Blender 5.3.1, Cycles on CPU).

    modal run render_modal.py --gen runs/eval/r2/handwritten_s1.jsonl --ids hw-01,hw-02 --outdir renders/r2

Writes <outdir>/<id>.png and <outdir>/<id>.json ({"error": ...}). See render_scene.py for what is added to a
scene for the preview (a framing camera, and a light only when the script made none).
"""

import json
import pathlib
import subprocess
import tempfile

import modal

from blender_modal import image as blender_image

HERE = pathlib.Path(__file__).parent
image = blender_image.add_local_file(HERE / "render_scene.py", "/opt/render_scene.py").add_local_python_source("blender_modal")
app = modal.App("halo-blender-render", image=image)


@app.function(cpu=8.0, memory=8192, timeout=900, max_containers=20)
def render(row: dict) -> dict:
    with tempfile.TemporaryDirectory() as d:
        script, out = pathlib.Path(d, "gen.py"), pathlib.Path(d, "out.png")
        script.write_text(row["code"], encoding="utf-8")
        cmd = ["/opt/blender/blender", "-b", "--factory-startup", "-noaudio", "--python", "/opt/render_scene.py",
               "--", str(script), str(out), str(row.get("frame") or ""), row.get("quality", "")]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=840, cwd=d)
        except subprocess.TimeoutExpired:
            return {"id": row["id"], "png": None, "error": "render timed out"}
        meta = pathlib.Path(str(out) + ".json")
        error = json.loads(meta.read_text())["error"] if meta.exists() else (p.stdout + p.stderr)[-3000:]
        return {"id": row["id"], "png": out.read_bytes() if out.exists() else None, "error": error}


@app.local_entrypoint()
def main(gen: str, outdir: str, ids: str = "", frame: str = "", quality: str = ""):
    rows = [json.loads(line) for line in open(gen, encoding="utf-8") if line.strip()]
    wanted = set(filter(None, ids.split(",")))
    rows = [{"id": r["id"], "code": r.get("code", ""), "frame": frame, "quality": quality} for r in rows if not wanted or r["id"] in wanted]
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    for res in render.map(rows):
        if res["png"]:
            (out / f"{res['id']}.png").write_bytes(res["png"])
        (out / f"{res['id']}.json").write_text(json.dumps({"error": res["error"]}), encoding="utf-8")
        print(res["id"], "ok" if res["png"] else "no image", (res["error"] or "").splitlines()[-1:] )
