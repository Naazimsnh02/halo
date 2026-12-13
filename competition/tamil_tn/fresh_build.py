"""Build fresh real-text candidates (data/fresh_candidates.jsonl) and a pseudo-label pool (data/pool_real.jsonl).

    python fresh_build.py

Sources: ai4bharat/sangraha verified/tam (web rows) and wikimedia/wikipedia 20231101.ta (titles unseen in data/).
Writes data/fresh_manifest.md; prints counts and 15 random dev items (never test items).
"""

from __future__ import annotations

import glob
import hashlib
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict

import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem

SEED = 20261212
SANGRAHA = ("ai4bharat/sangraha", "8b813c3f62d37b2fa174d68c31e8b35ae2fe85e8", 53)
WIKI = ("wikimedia/wikipedia", "b04c8d1ceb2f5cd4588862100d08de323dccfbaa",
        ["20231101.ta/train-00000-of-00002.parquet", "20231101.ta/train-00001-of-00002.parquet"])
SANGRAHA_SHARDS = 2
N_FRESH, N_DEV, N_POOL = 1300, 500, 25000
SANGRAHA_SHARE = 0.65
DOC_CAP_FRESH, DOC_CAP_POOL, UNITS_KEPT_PER_DOC = 2, 3, 12

MONTHS = ("ஜனவரி|சனவரி|பிப்ரவரி|பெப்ரவரி|பெப்ருவரி|மார்ச்|ஏப்ரல்|ஏப்பிரல்|மே|ஜூன்|சூன்|ஜூலை|சூலை|ஆகஸ்ட்|ஆகஸ்டு|ஆகத்து|"
          "செப்டம்பர்|செப்டெம்பர்|அக்டோபர்|அக்டோபர்|நவம்பர்|டிசம்பர்|திசம்பர்")
UNITS = ("கி\\.?\\s?மீ|கிமீ|கிலோ\\s?மீட்டர்|கிலோமீட்டர்|மீட்டர்|மீ\\.|செ\\.?\\s?மீ|சென்டிமீட்டர்|மி\\.?\\s?மீ|மில்லிமீட்டர்|"
         "கிலோ|கி\\.?\\s?கி|கிராம்|மில்லிகிராம்|டன்|லிட்டர்|மில்லி(?!யன்)|ஏக்கர்|ஹெக்டேர்|எக்டேர்|சதுர|அடி|அங்குல|மைல்|°|டிகிரி|"
         "செல்சியஸ்|மெகாவாட்|கிலோவாட்|வாட்|வோல்ட்|மணி\\s?நேர|நிமிட|வினாடி|விநாடி|டிஎம்சி|கன\\s?அடி|அலகு|யூனிட்|"
         "(?:km|kg|cm|mm|ml|mAh|MW|kW|GB|MB|TB|Hz|MP|TMC|m)(?![A-Za-z])")
# First match wins; order puts specific classes before generic ones.
KINDS = [
    ("time", re.compile(r"\d{1,2}[:.]\s?\d{2}\s*(?:மணி|[AaPp]\.?[Mm]\b|IST)|"
                        r"(?:காலை|மாலை|இரவு|மதியம்|அதிகாலை|பிற்பகல்|முற்பகல்)\s*\d{1,2}(?:[.:]\d{2})?\s*மணி|"
                        r"\d{1,2}\s*மணி(?:க்கு|யளவில்|அளவில்|யில்)")),
    ("cricket", re.compile(r"\d+\s*(?:ரன்|ஓட்ட|விக்கெட்|ஓவர்|பந்துகளில்)|\d+/\d+.{0,40}(?:ஓவர்|ரன்|விக்கெட்)|"
                           r"(?:ஓவர்|ரன்|விக்கெட்|இன்னிங்ஸ்|கிரிக்கெட்).{0,40}\d+/\d+")),
    ("score", re.compile(r"\d+\s*[-–:]\s*\d+\s*(?:என்ற|என)\s*(?:கணக்கில்|புள்ளி|கோல்|செட்)|"
                         r"(?:கோல்|செட்).{0,20}\d+\s*[-–]\s*\d+|\d+\s*[-–]\s*\d+.{0,20}(?:கோல்|செட்)")),
    ("phone", re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)|(?<!\d)0\d{2,4}[-\s]\d{6,8}(?!\d)|"
                         r"(?<!\d)[6-9]\d{4}\s\d{5}(?!\d)|\+\d{1,3}[\s-]\d")),
    ("trainno", re.compile(r"(?:ரயில்\s*எண்|வண்டி\s?எண்|எக்ஸ்பிரஸ்\s*\(?)\s*[:.]?\s*(?<!\d)\d{5}(?!\d)|"
                           r"(?<!\d)\d{5}(?!\d)\s*(?:எண்\s*)?(?:ரயில்(?!வே)|எக்ஸ்பிரஸ்|விரைவு|வண்டி)")),
    ("money", re.compile(r"₹|Rs\.?\s?\d|ரூ\.?\s?\d|\$\s?\d|[€£]\s?\d|\d\s*(?:ரூபாய்|ரூ(?=[\s.])|டாலர்|யூரோ|பவுண்ட்|பைசா|"
                         r"(?:லட்சம்|இலட்சம்|கோடி|ஆயிரம்|மில்லியன்|பில்லியன்)\s*(?:ரூ|டாலர்))")),
    ("percent", re.compile(r"\d\s*(?:%|சதவீத|சதவிகித|சதவிகித|விழுக்காடு|வீதம்)")),
    ("date", re.compile(rf"(?<!\d)\d{{1,2}}[./-]\d{{1,2}}[./-]\d{{2,4}}(?!\d)|(?<!\d)\d{{1,2}}\s*(?:-?\s*(?:ஆம்|ம்)\s*)?(?:தேதி\s*)?(?:{MONTHS})|"
                        rf"(?:{MONTHS})\s*\d{{1,2}}(?![\d,])|\d{{1,2}}\s*(?:-?\s*(?:ஆம்|ம்|ந்)\s*)?தேதி")),
    ("negative", re.compile(r"−\s?\d|மைனஸ்\s*\d|(?:^|[\s(=])-\d+(?:\.\d+)?\s*(?:°|டிகிரி|செல்சியஸ்|பாகை)|"
                            r"(?:வெப்பநிலை|=)\s*-\d")),
    ("fraction", re.compile(r"(?<![\d/.])\d+/\d+(?![\d/])|[½¼¾⅓⅔⅛]")),
    ("range", re.compile(r"\d\s*[-–—]\s*\d|\d+\s*(?:முதல்|இலிருந்து|லிருந்து|இல்\s?இருந்து)\s*\d+\s*(?:வரை|க்குள்)")),
    ("unit", re.compile(rf"\d(?:[\d,.]*\d)?\s*(?:{UNITS})")),
    ("year", re.compile(r"(?<![\d,.])(?:1[0-9]\d\d|20[0-4]\d)\s*-?\s*(?:ஆம்|ம்)?\s*ஆண்ட")),
    ("ordinal", re.compile(r"\d+\s*-?\s*(?:வது|ஆவது|ஆம்|ம்)(?=[\s,.)]|$)|\d+(?:st|nd|rd|th)\b")),
    ("alnum", re.compile(r"[A-Za-z஀-௿]+-\d+|[A-Za-z]\d|\d[A-Za-z]")),
    ("hyphen_slash", re.compile(r"\d\s*[-/]\s*[^\d\s]|[^\d\s]\s*[-/]\s*\d")),
    ("latin", re.compile(r"[A-Za-z]{2,}")),
    ("year", re.compile(r"(?<![\d,.])(?:1[0-9]\d\d|20[0-4]\d)(?![\d,])")),
    ("cardinal", re.compile(r"\d")),
]
KIND_NAMES = list(dict.fromkeys(k for k, _ in KINDS))

ABBREV = {"ரூ", "Dr", "Mr", "Mrs", "Ms", "St", "No", "Rs", "திரு", "டாக்டர்", "எண்", "ஸ்ரீ", "Prof", "Jr", "Sr", "vs", "Vs", "etc"}
SPLIT = re.compile(r"(?<=[.!?])\s+(?=\S)")
TAMIL = re.compile(r"[஀-௿]")
LATIN = re.compile(r"[A-Za-z]")
DIGIT = re.compile(r"[0-9]")
NUMTOK = re.compile(r"\d+(?:[.,:/-]\d+)*")
MOJIBAKE = re.compile(r"�|à®|à¯|Ã.|Â.|â€")
GARBAGE = re.compile(r"https?:|www\.|\.com\b|@|\||\t|\s{3,}|<[a-z/]|&[a-z]+;|\{\{|\}\}|\[\[|==")
END = re.compile(r"[.!?][\"'”’)]*$")


def normalize(text: str) -> str:
    text = text.replace("\\n", "\n").replace("\\t", "\t").replace("​", "").replace("\xa0", " ")
    return unicodedata.normalize("NFC", text)


def exact_key(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def masked_key(text: str) -> str:
    text = re.sub(r"\{[^}]*\}", "0", unicodedata.normalize("NFC", text))
    text = NUMTOK.sub("0", text)
    return re.sub(r"[\W_]+", "", text).lower()


def split_sentences(paragraph: str) -> list[str]:
    out: list[str] = []
    for piece in SPLIT.split(paragraph.strip()):
        if out:
            last = out[-1].rsplit(" ", 1)[-1].rstrip(".")
            if len(last) <= 2 or "." in last or last in ABBREV or out[-1].rstrip(".").isdigit():
                out[-1] = out[-1] + " " + piece
                continue
        out.append(piece)
    return [s.strip() for s in out if s.strip()]


def units_of(text: str) -> list[str]:
    """Digit-bearing units of 1-3 consecutive sentences (short sentences absorb their followers)."""
    units = []
    for para in normalize(text).split("\n"):
        sents = split_sentences(para)
        i = 0
        while i < len(sents):
            unit, j = sents[i], i + 1
            while len(unit) < 40 and j < len(sents) and j - i < 3:
                unit, j = unit + " " + sents[j], j + 1
            if DIGIT.search(unit):
                units.append(unit)
            i = j
    return units


def reject_reason(unit: str) -> str | None:
    if not 30 <= len(unit) <= 600:
        return "length"
    if MOJIBAKE.search(unit):
        return "encoding"
    if GARBAGE.search(unit):
        return "markup_or_table"
    if not END.search(unit):
        return "no_sentence_end"
    nonspace = re.sub(r"\s", "", unit)
    tamil, latin = len(TAMIL.findall(unit)), len(LATIN.findall(unit))
    if latin > 0.30 * len(nonspace):
        return "latin_heavy"
    if tamil < 0.5 * (tamil + latin) or tamil < 15:
        return "not_tamil"
    if len(DIGIT.findall(unit)) > 0.30 * len(nonspace):
        return "number_list"
    toks = unit.split()
    if sum(bool(NUMTOK.fullmatch(t.strip(".,;:()"))) for t in toks) > 0.4 * len(toks):
        return "number_list"
    if unit[0] in ",.;:)]}-–" or unit.count("(") != unit.count(")"):
        return "fragment"
    return None


def kind_of(unit: str) -> str:
    return next(name for name, rx in KINDS if rx.search(unit))


def load_existing(data_dir: str) -> tuple[set[str], set[str], set[str], dict[str, int]]:
    """Exact keys, masked keys (whole texts and their sentences), and titles already used under data/."""
    exact, masked, titles, per_file = set(), set(), set(), {}

    def strings(row):
        for key in ("input", "text", "template", "output"):
            if isinstance(row.get(key), str):
                yield row[key]
        for msg in row.get("messages") or []:
            if msg.get("role") == "user" and isinstance(msg.get("content"), str):
                yield msg["content"]
        for alt in row.get("accept") or []:
            if isinstance(alt, str):
                yield alt

    for path in sorted(glob.glob(f"{data_dir}/*.jsonl")):
        name = path.replace("\\", "/").rsplit("/", 1)[-1]
        if name in ("fresh_candidates.jsonl", "pool_real.jsonl"):
            continue
        n = 0
        for line in open(path, encoding="utf-8"):
            row = json.loads(line)
            n += 1
            if name.endswith("_candidates.jsonl") or name == "wiki_identity.jsonl":
                if row.get("title"):
                    titles.add(unicodedata.normalize("NFC", row["title"]).strip())
            for s in strings(row):
                exact.add(exact_key(s))
                masked.add(masked_key(s))
                for sent in split_sentences(s.replace("\n", " ")):
                    if len(mk := masked_key(sent)) >= 20:
                        masked.add(mk)
        per_file[name] = n
    return exact, masked, titles, per_file


class Collector:
    """Applies filters and dedup; keeps up to UNITS_KEPT_PER_DOC eligible units per document."""

    def __init__(self, exact: set[str], masked: set[str], rng: random.Random):
        self.exact, self.masked, self.rng = exact, masked, rng
        self.seen: set[str] = set()
        self.stats: Counter = Counter()
        self.docs: dict[tuple[str, str], list[tuple[str, str]]] = {}

    def add_doc(self, source: str, doc: str, text: str) -> None:
        kept = []
        for unit in units_of(text):
            self.stats["units_seen"] += 1
            if reason := reject_reason(unit):
                self.stats[f"filter_{reason}"] += 1
                continue
            mk = masked_key(unit)
            sent_keys = [k for s in split_sentences(unit) if len(k := masked_key(s)) >= 20]
            if exact_key(unit) in self.exact:
                self.stats["dedup_exact_existing"] += 1
            elif mk in self.masked or any(k in self.masked for k in sent_keys):
                self.stats["dedup_masked_existing"] += 1
            elif mk in self.seen:
                self.stats["dedup_within_new"] += 1
            else:
                self.seen.add(mk)
                kept.append((unit, kind_of(unit)))
        if kept:
            self.rng.shuffle(kept)
            self.docs[(source, doc)] = kept[:UNITS_KEPT_PER_DOC]
            self.stats[f"eligible_units_{source}"] += len(kept[:UNITS_KEPT_PER_DOC])
            self.stats[f"eligible_docs_{source}"] += 1


def read_sangraha(col: Collector, fs: HfFileSystem, rng: random.Random) -> list[str]:
    repo, rev, n = SANGRAHA
    shards = [f"verified/tam/data-{i}.parquet" for i in sorted(rng.sample(range(n), SANGRAHA_SHARDS))]
    for shard in shards:
        with fs.open(f"datasets/{repo}@{rev}/{shard}", "rb", block_size=64 << 20) as f:
            table = pq.read_table(f, columns=["doc_id", "text", "type"])
        for doc_id, text, typ in zip(*(table.column(c).to_pylist() for c in ("doc_id", "text", "type"))):
            col.stats[f"sangraha_docs_{typ}"] += 1
            if typ == "web":
                col.add_doc("sangraha", doc_id, text)
        print(f"read {shard}: {table.num_rows} docs", flush=True)
    return shards


def read_wiki(col: Collector, fs: HfFileSystem, used_titles: set[str]) -> None:
    repo, rev, files = WIKI
    for path in files:
        with fs.open(f"datasets/{repo}@{rev}/{path}", "rb", block_size=64 << 20) as f:
            table = pq.read_table(f, columns=["title", "text"])
        for title, text in zip(table.column("title").to_pylist(), table.column("text").to_pylist()):
            col.stats["wiki_articles"] += 1
            if unicodedata.normalize("NFC", title).strip() in used_titles:
                col.stats["wiki_articles_title_excluded"] += 1
                continue
            col.add_doc("wikipedia", title, text)
        print(f"read {path}: {table.num_rows} articles", flush=True)


def pick_natural(docs: dict, n: int, rng: random.Random, used: set) -> list[dict]:
    pairs = [(key, u) for key, units in docs.items() for u in units]
    rng.shuffle(pairs)
    per_doc, out = Counter(), []
    for key, (unit, kind) in pairs:
        if len(out) == n:
            break
        if key in used or per_doc[key] >= DOC_CAP_FRESH:
            continue
        per_doc[key] += 1
        out.append({"key": key, "kind": kind, "input": unit, "sample": "natural"})
    used.update(per_doc)
    return out


def pick_stratified(docs: dict, n: int, rng: random.Random, used: set) -> list[dict]:
    by_kind: dict[str, list] = defaultdict(list)
    for key, units in docs.items():
        if key in used:
            continue
        for unit, kind in units:
            by_kind[kind].append((key, unit))
    for lst in by_kind.values():
        rng.shuffle(lst)
    kinds = sorted(by_kind, key=lambda k: len({key for key, _ in by_kind[k]}))
    out, remaining = [], n
    for i, kind in enumerate(kinds):
        quota = remaining // (len(kinds) - i) + (remaining % (len(kinds) - i) > 0)
        taken = 0
        for key, unit in by_kind[kind]:
            if taken == quota:
                break
            if key in used:
                continue
            used.add(key)
            out.append({"key": key, "kind": kind, "input": unit, "sample": "stratified"})
            taken += 1
        remaining -= taken
    return out


def assign_splits(items: list[dict], rng: random.Random) -> None:
    strata: dict[tuple, list] = defaultdict(list)
    for it in items:
        strata[(it["key"][0], it["sample"])].append(it)
    for _, rows in sorted(strata.items()):
        by_doc: dict = defaultdict(list)
        for it in rows:
            by_doc[it["key"]].append(it)
        keys = sorted(by_doc)
        rng.shuffle(keys)
        target, dev = round(len(rows) * N_DEV / N_FRESH), 0
        for key in keys:
            split = "dev" if dev + len(by_doc[key]) <= target else "test"
            dev += len(by_doc[key]) if split == "dev" else 0
            for it in by_doc[key]:
                it["split"] = split


def pick_pool(docs: dict, n_by_source: dict[str, int], rng: random.Random, fresh_keys: set) -> list[dict]:
    out = []
    shortfall = 0
    for source in ("wikipedia", "sangraha"):
        pairs = [(key, u) for key, units in docs.items() if key[0] == source and key not in fresh_keys for u in units]
        rng.shuffle(pairs)
        want, per_doc, got = n_by_source[source] + shortfall, Counter(), []
        for key, (unit, kind) in pairs:
            if len(got) == want:
                break
            if per_doc[key] < DOC_CAP_POOL:
                per_doc[key] += 1
                got.append({"source": source, "doc": key[1], "kind": kind, "input": unit})
        shortfall = want - len(got)
        out.extend(got)
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(SEED)
    exact, masked, titles, per_file = load_existing("data")
    print(f"existing: {len(exact)} exact keys, {len(masked)} masked keys, {len(titles)} titles", flush=True)
    fs = HfFileSystem()
    col = Collector(exact, masked, rng)
    shards = read_sangraha(col, fs, rng)
    read_wiki(col, fs, titles)

    n_sg = round(N_FRESH * SANGRAHA_SHARE)
    items, used = [], set()
    for source, n in (("sangraha", n_sg), ("wikipedia", N_FRESH - n_sg)):
        docs = {k: v for k, v in col.docs.items() if k[0] == source}
        items += pick_natural(docs, n // 2 + n % 2, rng, used)
        items += pick_stratified(docs, n // 2, rng, used)
    assign_splits(items, rng)
    rng.shuffle(items)
    items.sort(key=lambda it: (it["split"] != "dev",))
    fresh_rows = [{"id": f"fresh-{i:04d}", "source": it["key"][0], "doc": it["key"][1], "kind": it["kind"],
                   "sample": it["sample"], "split": it["split"], "input": it["input"]} for i, it in enumerate(items)]
    with open("data/fresh_candidates.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for row in fresh_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    fresh_keys = {it["key"] for it in items}
    pool_sg = round(N_POOL * SANGRAHA_SHARE)
    pool = pick_pool(col.docs, {"sangraha": pool_sg, "wikipedia": N_POOL - pool_sg}, rng, fresh_keys)
    rng.shuffle(pool)
    with open("data/pool_real.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for i, row in enumerate(pool):
            f.write(json.dumps({"id": f"pool-{i:05d}", **row}, ensure_ascii=False) + "\n")

    sha = hashlib.sha256(open("data/fresh_candidates.jsonl", "rb").read()).hexdigest()
    write_manifest(fresh_rows, pool, col.stats, per_file, titles, shards, sha)
    print(f"fresh: {len(fresh_rows)}  pool: {len(pool)}  sha256: {sha}")
    print(json.dumps(Counter((r["source"], r["sample"], r["split"]) for r in fresh_rows).most_common(), ensure_ascii=False))
    print(json.dumps(Counter(r["kind"] for r in fresh_rows).most_common(), ensure_ascii=False))
    dev = [r for r in fresh_rows if r["split"] == "dev"]
    for r in random.Random(SEED + 1).sample(dev, 15):
        print(f"[{r['id']}] {r['source']} {r['sample']} {r['kind']} | {r['doc'][:50]}\n    {r['input']}")


def table(counter: Counter, cols: list[str]) -> str:
    lines = ["| " + " | ".join(cols + ["count"]) + " |", "|" + "---|" * (len(cols) + 1)]
    for key, n in sorted(counter.items()):
        key = key if isinstance(key, tuple) else (key,)
        lines.append("| " + " | ".join(map(str, key)) + f" | {n} |")
    return "\n".join(lines)


def write_manifest(rows, pool, stats, per_file, titles, shards, sha) -> None:
    sg_repo, sg_rev, _ = SANGRAHA
    wk_repo, wk_rev, wk_files = WIKI
    docs = Counter(r["split"] for r in {(r["source"], r["doc"]): r for r in rows}.values())
    md = f"""# Fresh real-text candidates

Built by `fresh_build.py` with seed `{SEED}`. `data/fresh_candidates.jsonl` SHA-256: `{sha}`

## Sources

| source | dataset | revision | files read | licence |
|---|---|---|---|---|
| sangraha | `{sg_repo}` | `{sg_rev}` | {", ".join(f"`{s}`" for s in shards)} (rows with `type == web` only) | CC-BY-4.0 |
| wikipedia | `{wk_repo}` | `{wk_rev}` | {", ".join(f"`{s}`" for s in wk_files)} | CC-BY-SA-3.0 / GFDL (Wikipedia text) |

Sangraha rows carry `doc_id` and `type` only (no URL or site field); `doc` is the `doc_id`. Wikipedia `doc` is the title.
Wikipedia titles used before ({len(titles)} titles in `data/*_candidates.jsonl` and `data/wiki_identity.jsonl`) were excluded.

## Rules

- Units: 1-3 consecutive sentences from one paragraph (a sentence under 40 chars absorbs the next), 30-600 chars, containing an ASCII digit.
- Filters: broken encoding, markup/table/URL characters, no sentence-final punctuation, >30% Latin letters, under half Tamil letters, number lists (>30% digits or >40% numeric tokens), fragments.
- `kind`: first matching class regex in this order: {", ".join(KIND_NAMES)}.
- Dedup against every `data/*.jsonl` (inputs, texts, templates, outputs, accepted readings, user messages): exact whitespace-normalized text, digit-masked text (numbers and `{{X}}` slots -> 0, punctuation and spaces dropped), and digit-masked single sentences of 20+ chars; then masked-unique among the new units.
- Fresh: per source, half `natural` (uniform over eligible units, max {DOC_CAP_FRESH} per document) and half `stratified` (equal quota per kind, water-filled, 1 per document, documents unused by `natural`).
- Split by document within each (source, sample) stratum, dev target {N_DEV}/{N_FRESH}.
- Pool: documents disjoint from every fresh document, max {DOC_CAP_POOL} units per document, {SANGRAHA_SHARE:.0%} Sangraha.

## Fresh counts

Items: {len(rows)}; documents: dev {docs['dev']}, test {docs['test']}.

{table(Counter((r["source"], r["sample"], r["split"]) for r in rows), ["source", "sample", "split"])}

{table(Counter((r["kind"], r["source"]) for r in rows), ["kind", "source"])}

{table(Counter((r["kind"], r["split"]) for r in rows), ["kind", "split"])}

## Pool counts

Items: {len(pool)}; documents: {len({(r["source"], r["doc"]) for r in pool})}.

{table(Counter(r["source"] for r in pool), ["source"])}

{table(Counter(r["kind"] for r in pool), ["kind"])}

## Filter and dedup counts (all units read)

{table(stats, ["stat"])}

## De-duplication reference files

{table(Counter(per_file), ["file (rows)"])}
"""
    with open("data/fresh_manifest.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(md)


if __name__ == "__main__":
    main()
