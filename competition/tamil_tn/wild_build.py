"""Turn the reviewed real-text file (data/wild_review.txt) into eval rows (data/wild.jsonl).

    python wild_build.py data/wild_review.txt data/wild.jsonl

An item whose GOLD is SKIP is dropped; ALT lines become accepted readings.
"""

from __future__ import annotations

import json
import re
import sys

from generator import INSTRUCTION

HEADER = re.compile(r"^\[(?P<id>wild(?:test|3|4)?-\d+)\] (?P<kind>\w+)")


def main() -> None:
    items, cur = [], None
    for line in open(sys.argv[1], encoding="utf-8"):
        line = line.rstrip("\n")
        if m := HEADER.match(line):
            cur = {"id": m["id"], "class": m["kind"], "accept": []}
            items.append(cur)
        elif cur and line.startswith("SRC:"):
            cur["input"] = line[4:].strip()
        elif cur and line.startswith("GOLD:"):
            cur["output"] = line[5:].strip()
        elif cur and line.startswith("ALT:"):
            cur["accept"].append(line[4:].strip())
    kept = [i for i in items if i.get("output") and i["output"].upper() != "SKIP"]
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        for i in kept:
            row = {**i, "split": "wild", "values": [],
                   "messages": [{"role": "system", "content": INSTRUCTION}, {"role": "user", "content": i["input"]},
                                {"role": "assistant", "content": i["output"]}]}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{len(kept)} of {len(items)} items kept")


if __name__ == "__main__":
    main()
