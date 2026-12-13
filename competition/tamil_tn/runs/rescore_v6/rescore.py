"""Rescore the stored predictions on the committed gold and the v6 gold, with the old and the v6 metrics.

    python runs/rescore_v6/rescore.py            (from competition/tamil_tn; writes runs/rescore_v6/scores.json)

No model is run: every number comes from prediction files already under runs/.
"""
import difflib, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from score import score_row_v6  # noqa: E402
from verifier import verify  # noqa: E402

REAL = ("wild", "wildtest", "wild3", "wild4")
RUNS = {"base": ("base4eval/base", "base"), "v2": ("v2eval_b/ckpt_v2_checkpoint-792", "adapter"),
        "v3": ("v3eval/ckpt_v3_checkpoint-792", "adapter"), "v5": ("v5eval/ckpt_v5_checkpoint-804", "adapter")}
KIMI = {"wild": "wild_kimi_style2.jsonl", "wildtest": "wildtest_Kimi-K3.1-Pro_style.jsonl", "wild4": "wild4_Kimi-K3.1-Pro_style.jsonl"}
METRICS = ("match", "match_v6", "faithful", "digits_left", "values", "unconverted", "copy", "verifier_flag")


def read(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def preds_of(path):
    return {r["id"]: r["prediction"] for r in read(path)}


def gold(name, which):
    path = os.path.join(HERE, "old_gold", f"{name}.jsonl") if which == "old" else os.path.join(ROOT, "data", f"{name}.jsonl")
    return read(path)


def flags(g, pred):
    return {**score_row_v6(g, pred), "verifier_flag": not verify(g["input"], pred)}


def rate(rows, preds):
    have = [g for g in rows if g["id"] in preds]
    if not have:
        return None
    sums = {k: 0 for k in METRICS}
    for g in have:
        f = flags(g, preds[g["id"]])
        for k in METRICS:
            sums[k] += bool(f[k])
    return {"n": len(have), **sums}


def diff(a, b):
    """The words of prediction `b` that differ from reading `a`, with one word of context."""
    x, y = a.split(), b.split()
    ops = [o for o in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if o[0] != "equal"]
    return [(" ".join(x[max(0, i1 - 1):i2 + 1]), " ".join(y[max(0, j1 - 1):j2 + 1])) for _, i1, i2, j1, j2 in ops]


def nearest(g, pred):
    readings = [g["output"], *g["accept"]]
    return min(readings, key=lambda r: sum(len(a.split()) + len(b.split()) for a, b in diff(r, pred)))


def main():
    systems = {}
    for name, (run, tag) in RUNS.items():
        run_dir = os.path.join(ROOT, "runs", run)
        seeds = sorted(int(p[:-6].rsplit("seed", 1)[1]) for p in glob.glob(os.path.join(run_dir, f"preds_{tag}_seed*.jsonl")))
        per_seed = {s: preds_of(os.path.join(run_dir, f"preds_{tag}_seed{s}.jsonl")) for s in seeds}
        systems[name] = {"real": per_seed[seeds[0]], "seeds": per_seed, "dir": run_dir}
    kimi = {}
    for f in KIMI.values():
        kimi |= preds_of(os.path.join(ROOT, "runs", f))
    systems["kimi"] = {"real": kimi, "seeds": {}, "dir": None}

    out = {"real": {}, "real_by_seed": {}, "synthetic": {}, "misses": {}, "match_but_flagged": {}}
    for name, s in systems.items():
        for seed, preds in s["seeds"].items():
            for which in ("old", "new"):
                for set_name in REAL:
                    r = rate(gold(set_name, which), preds)
                    if r:
                        out["real_by_seed"][f"{name}|{set_name}|{which}|{seed}"] = r
        hits = [(g, s["real"][g["id"]]) for n in REAL for g in gold(n, "new") if g["id"] in s["real"]]
        hits = [(g, p) for g, p in hits if score_row_v6(g, p)["match_v6"]]
        out["match_but_flagged"][name] = {"n": len(hits), "flagged": [g["id"] for g, p in hits if not verify(g["input"], p)]}
        for which in ("old", "new"):
            for set_name in REAL:
                r = rate(gold(set_name, which), s["real"])
                if r:
                    out["real"][f"{name}|{set_name}|{which}"] = r
        splits = {}
        for seed, preds in s["seeds"].items():
            for g in read(os.path.join(s["dir"], f"eval_seed{seed}.jsonl")):
                f = flags(g, preds[g["id"]])
                for key in ("synthetic", "split:" + g.get("split", "eval")):
                    acc = splits.setdefault(key, {"n": 0, **{k: 0 for k in METRICS}})
                    acc["n"] += 1
                    for k in METRICS:
                        acc[k] += bool(f[k])
        out["synthetic"][name] = splits
    for name in ("v5", "kimi"):
        for set_name in ("wildtest", "wild4"):
            old = {g["id"]: g for g in gold(set_name, "old")}
            rows = []
            for g in gold(set_name, "new"):
                pred = systems[name]["real"][g["id"]]
                f, f_old = flags(g, pred), flags(old[g["id"]], pred)
                if f["match_v6"] and f_old["match"]:
                    continue
                ref = nearest(g, pred)
                rows.append({"id": g["id"], "class": g["class"], "old_match": bool(f_old["match"]), "new_match": bool(f["match_v6"]), "new_match_old_canonical": bool(f["match"]),
                             "values": bool(f["values"]), "unconverted": bool(f["unconverted"]), "copy": bool(f["copy"]),
                             "verifier_flag": f["verifier_flag"], "input": g["input"], "gold": ref, "pred": pred, "diff": diff(ref, pred)})
            out["misses"][f"{name}|{set_name}"] = rows
    json.dump(out, open(os.path.join(HERE, "scores.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for key, r in out["real"].items():
        print(f"{key:22}", " ".join(f"{k[:9]} {r[k]:3}" for k in ("n", *METRICS)))
    print({k: (v["n"], v["flagged"]) for k, v in out["match_but_flagged"].items()})
    for name, sp in out["synthetic"].items():
        if "synthetic" in sp:
            print(name, sp["synthetic"])


if __name__ == "__main__":
    main()
