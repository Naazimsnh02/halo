"""Verifier false alarms on generator output (every generated row is a correct reading by construction).

    python runs/rescore_v6/generated_check.py [--n 100000] [--seed 123] [--show 40]     (from competition/tamil_tn)

Draws the rows selfcheck.py draws (same classes, same seed) plus the contrast pairs, runs verifier.verify on each
and records the count per seed in generated_check.json.
"""
import argparse, collections, json, os, random, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import build_sets  # noqa: E402
import generator as g  # noqa: E402
from verifier import verify  # noqa: E402


def rows(n, seed, templates):
    pools, _, _ = build_sets.load_pools(templates, random.Random(7))
    rng = random.Random(seed)
    classes = [c for c in pools if c in g.FIGURE_CLASSES and c != "multi"]
    for i in range(n):
        cls = classes[i % len(classes)]
        if cls != "contrast":
            yield g.to_row(g.generate(rng, cls, pools), i, seed)
    for i in range(n // 20):
        for item in g.make_contrast(rng, pools):
            yield g.to_row(item, i, seed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=123)
    ap.add_argument("--show", type=int, default=40)
    ap.add_argument("--templates", default=os.path.join(ROOT, "data", "templates.jsonl"))
    args = ap.parse_args()
    total, flagged, shown = 0, collections.Counter(), collections.Counter()
    for row in rows(args.n, args.seed, args.templates):
        total += 1
        verdict = verify(row["input"], row["output"])
        if not verdict:
            flagged[row["class"]] += 1
            kind = re.sub(r"[\d.]+", "N", verdict.reason)[:60]
            shown[kind] += 1
            if sum(flagged.values()) <= args.show:
                sys.stdout.buffer.write(f"[{row['class']}] {row['input']}\n   => {row['output']}\n   {verdict.reason}\n".encode("utf-8"))
    n = sum(flagged.values())
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generated_check.json")
    results = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    results[f"{args.seed}"] = {"rows": total, "flagged": n, "by_class": dict(flagged)}
    json.dump(results, open(path, "w", encoding="utf-8"), indent=1, sort_keys=True)
    print(f"seed {args.seed}: rows {total}, verifier flags {n} ({100 * n / total:.3f}%) {dict(flagged)}")


if __name__ == "__main__":
    main()
