"""Score prediction files once on the frozen test sets (fresh_test, wildtest), after the model choice is made.

    python final_test.py --primary v6=<fresh_preds>,<wild_preds> --other v5=<fresh>,<wild> ... --out runs/final_test.json

Refuses to run if fresh_test.jsonl no longer has its frozen SHA-256. Reports match_v6, values, copy and unconverted
with 95% Wilson intervals, and McNemar's exact test of each other system against the primary on match_v6.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math

from compare import load, mcnemar
from score import copy_kept, match_v6, unconverted, values_match

FROZEN = "89cc27ad624897ba030d378eb58da5a36287e46f03ad4e20318c812d8212075c"
METRICS = {"match": match_v6, "values": values_match, "copy": copy_kept, "unconverted": unconverted}


def wilson(k: int, n: int) -> tuple[float, float]:
    z, p = 1.96, k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--primary", required=True)
    ap.add_argument("--other", action="append", default=[])
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    raw = open("data/fresh_test.jsonl", "rb").read().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != FROZEN:
        raise SystemExit("data/fresh_test.jsonl differs from the frozen set; restore it from git before scoring")
    gold = {"fresh_test": [json.loads(x) for x in raw.decode("utf-8").splitlines()],
            "wildtest": list(map(json.loads, open("data/wildtest.jsonl", encoding="utf-8")))}
    systems = {}
    for spec in [args.primary, *args.other]:
        name, paths = spec.split("=", 1)
        preds: dict[str, str] = {}
        for p in paths.split(","):
            preds |= load(p)
        systems[name] = preds
    primary = args.primary.split("=", 1)[0]
    report = {}
    for set_name, rows in gold.items():
        report[set_name] = {}
        hits = {name: [match_v6(g, preds.get(g["id"], "")) for g in rows] for name, preds in systems.items()}
        for name, preds in systems.items():
            entry = {}
            for metric, fn in METRICS.items():
                k = sum(fn(g, preds.get(g["id"], "")) for g in rows)
                lo, hi = wilson(k, len(rows))
                entry[metric] = {"k": k, "n": len(rows), "pct": round(100 * k / len(rows), 1), "ci95": [round(100 * lo, 1), round(100 * hi, 1)]}
            if name != primary:
                won = sum(a and not b for a, b in zip(hits[primary], hits[name]))
                lost = sum(b and not a for a, b in zip(hits[primary], hits[name]))
                entry["vs_primary"] = {"primary_only": won, "other_only": lost, "p": mcnemar(won, lost)}
            entry["missing_predictions"] = sum(g["id"] not in preds for g in rows)
            report[set_name][name] = entry
            m = entry["match"]
            print(f"{set_name:10} {name:28} match {m['pct']:5.1f} [{m['ci95'][0]}, {m['ci95'][1]}]  values {entry['values']['pct']:5.1f}"
                  f"  copy {entry['copy']['pct']:5.1f}  unconverted {entry['unconverted']['pct']:4.1f}"
                  + (f"  vs {primary}: {entry['vs_primary']}" if name != primary else ""))
    json.dump(report, open(args.out, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
