"""Proof that the old metrics are unchanged by the v6 scorer edits.

    python runs/rescore_v6/prove_identity.py            (from competition/tamil_tn)

For every stored prediction file under runs/v5eval, runs/v3eval, runs/v2eval_b and runs/base4eval it
(1) scores each item with the scorer as committed (runs/rescore_v6/old_code, taken with `git show HEAD:`) and with
    the working-tree scorer, and compares the four old flags item by item;
(2) rebuilds eval.report() with the working-tree scorer on the old gold and compares it, value for value, with the
    scores_*.json the eval run wrote;
(3) recomputes the 3-seed means and compares them with runs/final_v5/summary.json.
"""
import glob, hashlib, json, os, statistics, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OLD_KEYS = ("match", "strict", "faithful", "digits_left")
REAL = ("wild", "wildtest", "wild3", "wild4")


def load_run(run_dir, tag, seed):
    preds = {}
    for line in open(os.path.join(run_dir, f"preds_{tag}_seed{seed}.jsonl"), encoding="utf-8"):
        r = json.loads(line)
        preds[r["id"]] = r["prediction"]
    rows = [json.loads(line) for line in open(os.path.join(run_dir, f"eval_seed{seed}.jsonl"), encoding="utf-8")]
    for name in REAL:
        real = [{**json.loads(line), "split": f"real:{name}"}
                for line in open(os.path.join(HERE, "old_gold", f"{name}.jsonl"), encoding="utf-8")]
        if any(r["id"] in preds for r in real):
            rows += real
    return rows, preds


def flags(code_dir, jobs):
    """Run in a child process so the old and new modules never share an interpreter."""
    child = ("import json,sys\nsys.path.insert(0, sys.argv[1])\nimport score\n"
             "sys.path.insert(0, sys.argv[2])\nimport prove_identity as P\nout = {}\n"
             "for run_dir, tag, seed in json.loads(sys.argv[3]):\n"
             "    rows, preds = P.load_run(run_dir, tag, seed)\n"
             "    out[f'{run_dir}|{tag}|{seed}'] = {r['id']: [bool(score.score_row(r, preds.get(r['id'], ''))[k]) for k in P.OLD_KEYS] for r in rows}\n"
             "sys.stdout.write(json.dumps(out))\n")
    res = subprocess.run([sys.executable, "-c", child, code_dir, HERE, json.dumps(jobs)], capture_output=True,
                         text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, check=True)
    return json.loads(res.stdout)


def main():
    sys.path.insert(0, ROOT)
    from eval import report  # working-tree eval.report -> working-tree score.score
    jobs = []
    for run_dir in sorted(glob.glob(os.path.join(ROOT, "runs", "*eval*", "*"))):
        for path in sorted(glob.glob(os.path.join(run_dir, "preds_*_seed*.jsonl"))):
            tag, seed = os.path.basename(path)[6:-6].rsplit("_seed", 1)
            jobs.append((run_dir, tag, int(seed)))
    old, new = flags(os.path.join(HERE, "old_code"), jobs), flags(ROOT, jobs)
    ok, lines, means = True, [], {}
    for run_dir, tag, seed in jobs:
        key = f"{run_dir}|{tag}|{seed}"
        diff = [i for i in old[key] if old[key][i] != new[key][i]]
        rows, preds = load_run(run_dir, tag, seed)
        mine = report(rows, preds)
        mine["synthetic"] = report([r for r in rows if not r["split"].startswith("real:")], preds)["ALL"]
        stored = json.load(open(os.path.join(run_dir, f"scores_{tag}_seed{seed}.json"), encoding="utf-8"))
        same = mine == stored
        digest = hashlib.sha256(json.dumps(mine, ensure_ascii=False, indent=1).encode()).hexdigest()[:12]
        sdigest = hashlib.sha256(json.dumps(stored, ensure_ascii=False, indent=1).encode()).hexdigest()[:12]
        ok &= not diff and same
        name = os.path.relpath(run_dir, os.path.join(ROOT, "runs")).replace(os.sep, "/")
        lines.append(f"| {name} | {tag} seed {seed} | {len(old[key])} | {len(diff)} | {digest} | {sdigest} | {'yes' if same else 'NO'} |")
        means.setdefault(name, []).append(mine)
    summary = json.load(open(os.path.join(ROOT, "runs", "final_v5", "summary.json"), encoding="utf-8"))
    checks = []
    for label, name in (("base", "base4eval/base"), ("v5", "v5eval/ckpt_v5_checkpoint-804")):
        bad = 0
        for k, want in summary[label].items():
            for metric in ("match", "faithful"):
                xs = [m[k][metric] * 100 for m in means[name]]
                got = [round(statistics.mean(xs), 2), round(statistics.pstdev(xs), 2)]
                bad += got != want[metric]
        checks.append(f"- summary.json `{label}`: {len(summary[label])} keys x 2 metrics, mismatches: {bad}")
        ok &= bad == 0
    out = ["| run | file | items | items whose old flags differ (HEAD scorer vs working tree) | sha256[:12] recomputed report | sha256[:12] stored scores json | equal |",
           "|---|---|---|---|---|---|---|", *lines, "", *checks, "", f"RESULT: {'IDENTICAL' if ok else 'DIFFERENT'}"]
    print("\n".join(out))
    open(os.path.join(HERE, "identity_proof.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
