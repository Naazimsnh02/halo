"""Add copy-only rows with Latin tokens (and digit-free dashes and slashes) to data/wiki_identity.jsonl.

    python identity_latin.py [--n 1200]
    python identity_latin.py --clean      # drop rows any rule below now rejects, and exact repeats, from the file

Source: one ai4bharat/sangraha verified/tam shard that fresh_build.py never reads (it samples shards 17 and 19
with its seed), so no fresh dev/test document can share text with these rows. A kept sentence holds no digit
and no currency or percent sign, so it never equals a real-set item (every real item carries a figure).
Rows already in the file stay first and unchanged; the new rows carry `"source": "sangraha"`.
"""

from __future__ import annotations

import argparse
import json
import random
import re

import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem

SANGRAHA = ("ai4bharat/sangraha", "8b813c3f62d37b2fa174d68c31e8b35ae2fe85e8")
SHARD = "verified/tam/data-3.parquet"  # fresh_build.py reads data-17 and data-19 only
OUT = "data/wiki_identity.jsonl"
SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
LATIN = re.compile(r"(?<![A-Za-z])(?:[A-Za-z]\.){2,}|(?<![A-Za-z])[A-Za-z][A-Za-z&'.-]*[A-Za-z](?![A-Za-z])")
BANNED = re.compile(r"[0-9௦-௯₹$%€£¥@#|<>{}\[\]=_*~^\\]|https?|www\.|\.com|\.in\b|XNUMX|(?i:sex|porn|read more|next:)")
# A Roman numeral is read as a number (style_guide.CONVENTIONS) and no class trains it, so a copy row must hold none.
ROMAN = re.compile(r"(?<![A-Za-z0-9])(?=[IVXLC])(?:X{0,3}|L|LX{0,3}|XL|XC|C{1,3})(?:IX|IV|V?I{0,3})(?![A-Za-z0-9])")
FRAGMENT = re.compile(r"(?:ரூ|மா|டாக்டர்|திரு|எ)\.$|^மேற்கோள்கள்")  # a split after an abbreviation, a heading
NONFIG_SEP = re.compile(r"[஀-௿A-Za-z] ?[-–/] ?[஀-௿A-Za-z]")


def tamil_share(s: str) -> float:
    letters = [c for c in s if c.isalpha()]
    return sum("஀" <= c <= "௿" for c in letters) / max(1, len(letters))


def keep(s: str) -> str | None:
    """'latin' or 'sep' for a usable sentence, else None."""
    if not 40 <= len(s) <= 260 or BANNED.search(s) or tamil_share(s) < 0.6 or not "\u0b80" <= s[0] <= "\u0bff":
        return None
    if ROMAN.search(s) or FRAGMENT.search(s):
        return None
    lat = LATIN.findall(s)
    if 1 <= len(lat) <= 4 and all(len(t) <= 14 for t in lat):
        return "latin"
    if not lat and NONFIG_SEP.search(s):
        return "sep"
    return None


def clean() -> None:
    """Drop rows with a Roman numeral or a fragment ending, and exact repeats; every other row keeps its place."""
    rows, seen, dropped = [], set(), 0
    for line in open(OUT, encoding="utf-8"):
        r = json.loads(line)
        if r["text"] in seen or ROMAN.search(r["text"]) or FRAGMENT.search(r["text"]):
            dropped += 1
            continue
        seen.add(r["text"])
        rows.append(line)
    open(OUT, "w", encoding="utf-8").writelines(rows)
    print(f"kept {len(rows)}, dropped {dropped}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1200, help="Latin rows to add (plus a quarter as many dash/slash rows)")
    ap.add_argument("--clean", action="store_true", help="rewrite the file without Roman numerals, fragments, repeats")
    args = ap.parse_args()
    if args.clean:
        clean()
        return
    existing = [json.loads(line) for line in open(OUT, encoding="utf-8")]
    if any(r.get("source") == "sangraha" for r in existing):
        raise SystemExit("sangraha rows already present; restore the file before rerunning")
    seen = {r["text"] for r in existing}
    real = {json.loads(line)["input"] for n in ("wild", "wild3", "wild4") for line in open(f"data/{n}.jsonl", encoding="utf-8")}

    repo, rev = SANGRAHA
    with HfFileSystem().open(f"datasets/{repo}@{rev}/{SHARD}", "rb", block_size=64 << 20) as f:
        table = pq.read_table(f, columns=["doc_id", "text", "type"])
    pools: dict[str, list[dict]] = {"latin": [], "sep": []}
    per_doc: dict[str, int] = {}
    for doc_id, text, typ in zip(*(table.column(c).to_pylist() for c in ("doc_id", "text", "type"))):
        for s in SPLIT.split(text or ""):
            s = " ".join(s.split())
            kind = keep(s)
            if not kind or s in seen or s in real or per_doc.get(doc_id, 0) >= 2:
                continue
            seen.add(s)
            per_doc[doc_id] = per_doc.get(doc_id, 0) + 1
            pools[kind].append({"text": s, "title": f"sangraha:{doc_id}", "source": "sangraha", "kind": kind})
    rng = random.Random(606)
    picked = rng.sample(pools["latin"], min(args.n, len(pools["latin"])))
    picked += rng.sample(pools["sep"], min(args.n // 4, len(pools["sep"])))
    with open(OUT, "a", encoding="utf-8") as f:
        for r in picked:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{table.num_rows} docs; candidates latin {len(pools['latin'])}, sep {len(pools['sep'])}; added {len(picked)}")


if __name__ == "__main__":
    main()
