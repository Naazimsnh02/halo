"""Training/test overlap: drop training rows that duplicate or nearly duplicate a test request, and report.

    python overlap.py --train data/train.jsonl --test data/test_tasks.jsonl data/test_para.jsonl [--drop 0.8]

Similarity is the Jaccard index of word 3-gram sets, numbers included, between a training request as trained and
every test request. A training row whose wording, as trained or as first generated, equals a test request is
always dropped. Rows at or above --drop are removed from the training file in
place; the report goes to data/overlap_report.json.
"""

import argparse
import json
import re

TOKEN = re.compile(r"[a-z]+|-?\d+(?:\.\d+)?|'[^']+'")


def shingles(text: str) -> frozenset:
    words = TOKEN.findall(text.lower())
    return frozenset(zip(words, words[1:], words[2:]))


def jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--train-tasks", default="runs/data/train_para.jsonl", help="holds each row's original wording")
    ap.add_argument("--test", nargs="+", required=True)
    ap.add_argument("--drop", type=float, default=0.8)
    a = ap.parse_args()
    test = []
    for path in a.test:
        for line in open(path, encoding="utf-8"):
            r = json.loads(line)
            test.append(shingles(r["prompt"]))
    exact_test = set()
    for path in a.test:
        exact_test |= {json.loads(line)["prompt"].strip() for line in open(path, encoding="utf-8")}
    original = {json.loads(l)["id"]: json.loads(l).get("original_prompt", "") for l in open(a.train_tasks, encoding="utf-8")}
    rows = [json.loads(line) for line in open(a.train, encoding="utf-8")]
    kept, dropped, worst = [], 0, []
    buckets = {"<0.3": 0, "0.3-0.5": 0, "0.5-0.7": 0, "0.7-0.8": 0, ">=0.8": 0}
    for r in rows:
        texts = [r["messages"][1]["content"], original.get(r["id"], "")]
        if any(t.strip() in exact_test for t in texts if t):
            dropped += 1
            continue
        trained = shingles(texts[0])
        best = max(jaccard(trained, t) for t in test)
        key = "<0.3" if best < 0.3 else "0.3-0.5" if best < 0.5 else "0.5-0.7" if best < 0.7 else "0.7-0.8" if best < 0.8 else ">=0.8"
        buckets[key] += 1
        worst.append((best, r["id"]))
        if best >= a.drop:
            dropped += 1
        else:
            kept.append(r)
    with open(a.train, "w", encoding="utf-8") as fh:
        for r in kept:
            fh.write(json.dumps(r) + "\n")
    report = {"train_rows_in": len(rows), "dropped": dropped, "kept": len(kept), "drop_threshold": a.drop,
              "max_similarity_buckets": buckets, "test_requests": len(test),
              "most_similar": sorted(worst, reverse=True)[:10]}
    with open("data/overlap_report.json", "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
