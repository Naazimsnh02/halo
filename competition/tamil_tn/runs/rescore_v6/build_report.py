"""Write runs/rescore_v6/report.md from scores.json (rescore.py) and the hand labels below.

    python runs/rescore_v6/rescore.py && python runs/rescore_v6/build_report.py     (from competition/tamil_tn)
"""
import collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from verifier import verify  # noqa: E402

REAL = ("wild", "wildtest", "wild3", "wild4")
NAMES = {"base": "base (Ministral 8B, no adapter)", "v2": "v2", "v3": "v3", "v5": "v5", "kimi": "Kimi K3.1 Pro (style prompt)"}
M, G, B = "model error", "gold gap", "undecided"
# Every remaining miss on wildtest and wild4 under the v6 gold, read one by one.
LABELS = {
    "v5": {
        "wildtest-0013": (M, "keeps the source hyphen in `2016-வரை` (`பதினாறு-வரை`); the style guide drops a hyphen before a postposition"),
        "wildtest-0022": (M, "C8: moves the currency word (`ரூபாய் 5000` read `ஐந்தாயிரம் ரூபாய்`)"),
        "wildtest-0113": (M, "wrong unit word for °F (`பைரன்சாயஸ்`)"),
        "wildtest-0139": (M, "copy: rewrites a Latin letter inside a Tamil word (`மதங்கrள்`)"),
        "wildtest-0143": (M, "C3d: leaves the digit of `CO2` unread"),
        "wildtest-0145": (M, "C9: reads the dash in `நெடுஞ்சாலை -7` as `மைனஸ்`"),
        "wild4-0000": (M, "form: `1-3/8` read `ஒன்று எட்டில் மூன்று`; the style guide reads `ஒன்றே எட்டில் மூன்று` and accepts `ஒன்று மற்றும் …`"),
        "wild4-0004": (M, "C3: transliterates `NME`"),
        "wild4-0006": (M, "C10: address `49/1` read as a fraction (`நாற்பத்தொன்பதில் ஒன்று`)"),
        "wild4-0009": (M, "C10: `9/11` read as a score (`ஒன்பதுக்கு பதினொன்று`)"),
        "wild4-0011": (M, "C10: `9/11` read as a score"),
        "wild4-0012": (M, "C3d: transliterates the letter of `E6`; reads the name `8-17` as a range"),
        "wild4-0016": (M, "copy: drops a letter of a name and merges a detached `இல்` onto a noun"),
        "wild4-0019": (M, "C10: score `13-21` read as a range with `முதல்`"),
        "wild4-0027": (M, "value: `எக்ஸ்11ஆர்6.8` glued into a non-word (`பதினொன்றார்`)"),
        "wild4-0033": (M, "form: misspelt suffix (`ஒன்பதலிருந்து`)"),
        "wild4-0035": (M, "form: changes the written particle (`க்களைப்` to `களைப்`)"),
        "wild4-0041": (M, "unconverted: `±` and `:` left in the output"),
        "wild4-0053": (M, "C2 and form: merges `ஆக` before `இருப்பதுதான்` and writes `சென்டிகிரேடாக` (the accepted merged form is `சென்டிகிரேட்டாக`; numwords.sandhi builds the undoubled form)"),
        "wild4-0055": (M, "C3: expands `GE`"),
        "wild4-0056": (M, "C3: transliterates `GE`"),
        "wild4-0057": (M, "C8: `யுஎஸ்$` read `யுஎஸ் டாலர்`"),
        "wild4-0058": (M, "C8: `யுஎஸ்$` read `யுஎஸ் … டாலர்`"),
        "wild4-0059": (M, "C3: transliterates `BNSF`"),
        "wild4-0064": (M, "unconverted: `யுஎஸ்$` left in the output"),
        "wild4-0068": (M, "C8: `யுஎஸ் $` read `யுஎஸ் … டாலர்`"),
        "wild4-0072": (M, "C3: transliterates `X`"),
        "wild4-0073": (M, "C3: transliterates `HP`"),
        "wild4-0077": (M, "C3: expands `MG` to a unit"),
        "wild4-0109": (M, "C10: range dash between two dates left unread"),
        "wild4-0115": (M, "C3: transliterates `N.J.`"),
        "wild4-0127": (M, "value: 920 read 9200"),
        "wild4-0128": (M, "value: 1960 read 1900"),
        "wild4-0170": (M, "value: `20,1954` read as one number"),
        "wild4-0178": (M, "form: `2ற்கான` read `இரண்டற்கான`"),
        "wild4-0179": (M, "C9: reads the dash in `பஜனை - 45` as `மைனஸ்`"),
        "wild4-0186": (M, "form: `அறுநூற்றாம்` for `அறுநூறாம்`"),
    },
    "kimi": {
        "wildtest-0022": (M, "C8: moves the currency word"),
        "wildtest-0044": (M, "D3: train number `12674` read as a cardinal; digit by digit is the only reading"),
        "wildtest-0051": (M, "D3: train number `12112` read as a cardinal"),
        "wildtest-0077": (B, "ordinal `ஆம்` kept apart as the source writes it; C1 names case suffixes only"),
        "wildtest-0126": (B, "ordinal `ஆம்` kept apart as the source writes it (`இரண்டாயிரம் ஆம்`)"),
        "wildtest-0081": (B, "score `1–0` read `ஒன்று–பூஜ்ஜியம்` with the dash left between the words; values right"),
        "wildtest-0083": (B, "score `1-0` read `ஒன்று-பூஜ்ஜியம்` with the hyphen left between the words"),
        "wildtest-0084": (M, "form: non-standard number words (`பதின்நான்கில்`, `இருபத்துமூன்றில்`)"),
        "wildtest-0113": (G, "unit spelt `ஃபாரன்ஹீட்`; gold has only `பாரன்ஹீட்`"),
        "wild4-0006": (B, "address `49/1` read with the slash left between the words; C10 drops the slash"),
        "wild4-0027": (M, "form: code glued into one word (`எக்ஸ்பதினொன்றுஆர்ஆறு`)"),
        "wild4-0030": (M, "form: code glued into one word"),
        "wild4-0041": (G, "`±` read `பிளஸ் அல்லது மைனஸ்`; gold has only `பிளஸ் மைனஸ்`"),
        "wild4-0044": (M, "C4: inserts `மணி` (accepted by the old gold, not by the v6 gold)"),
        "wild4-0061": (M, "form: `ஏழுநூற்றிருபது` for `எழுநூற்றிருபது`"),
        "wild4-0079": (M, "form: `இரண்டாயிராம்` for `இரண்டாயிரமாம்`"),
        "wild4-0134": (M, "copy: corrects a source spelling (`இசைக்குழுகளில்`)"),
        "wild4-0150": (G, "dative `ஓமிற்கும்`; gold has only `ஓமுக்கும்`"),
        "wild4-0164": (M, "form: `எட்டுநூற்று` for `எண்ணூற்று`"),
    },
}
KNOWN_VALUE_ERRORS = ("wild-0047", "wild-0095", "wild-0125", "wild3-0016", "wild3-0043", "wild3-0051", "wild3-0071",
                      "wild4-0041", "wild4-0127", "wild4-0128", "wild4-0170")


def pct(k, n):
    return f"{k}/{n} ({100 * k / n:.1f}%)"


def main():
    o = json.load(open(os.path.join(HERE, "scores.json"), encoding="utf-8"))
    changes = collections.defaultdict(set)
    for line in open(os.path.join(ROOT, "data", "v6_gold_changes.md"), encoding="utf-8"):
        m = re.match(r"\| (wild\S*) \| (C\w+) \|", line)
        if m:
            changes[m[1]].add(m[2])
    L = ["# P0 rescore: old and v6 gold, old and v6 metrics", "",
         "Built by `rescore.py` and `build_report.py` from prediction files already under `runs/`; no model was run.",
         "Gold changes are listed in `data/v6_gold_changes.md`; the old gold is kept in `runs/rescore_v6/old_gold/`.", "",
         "The v6 gold includes rulings D1 (ordinal `ஆம்` / `ஆவது` kept apart is an ALT) and D2 (the written dash or slash left between",
         "two spoken numbers is an ALT wherever the plain two-number reading is accepted). D3 adds nothing (a train number is read",
         "digit by digit only). D4 is in the v6 canonical form only (`roundtrip.canonical_v6`, metric `match v6`): `யிற்கு` = `ய்க்கு`,",
         "`ிற்கு` = `ுக்கு` (so `த்திற்கு` = `த்துக்கு`, `ஓமிற்கும்` = `ஓமுக்கும்`), `ிற்கான` = `ுக்கான`, `ஃபாரன்ஹீட்` = `பாரன்ஹீட்`.", "",
         "Metrics. `match`, `faithful`, `digits left` are the old ones, unchanged (`identity_proof.md`). New in `score.py`:",
         "`values` (the multiset of spoken number values equals that of an accepted reading), `unconverted` (a digit, currency",
         "sign, `%` or sign symbol is left that no accepted reading keeps), `copy` (every source word an accepted reading keeps is",
         "kept, in order). `flagged` is `verifier.verify(input, prediction)` failing; it sees the input and the prediction only.", "",
         "Model runs (base, v2, v3, v5) have three seeds; the real-text rows below are seed 1."]
    same = []
    for name in ("base", "v2", "v3", "v5"):
        keys = [k for k in o["real_by_seed"] if k.startswith(name + "|")]
        groups = collections.defaultdict(set)
        for k in keys:
            groups[k.rsplit("|", 1)[0]].add(o["real_by_seed"][k]["match"])
        same.append(f"{name}: {'same match count on every seed' if all(len(v) == 1 for v in groups.values()) else 'match differs by seed: ' + '; '.join(f'{k} {sorted(v)}' for k, v in groups.items() if len(v) > 1)}")
    L += ["Across seeds: " + ". ".join(same) + ".",
          "No v4 prediction files exist under `runs/` (only the text summary `runs/final_v5/eval3_v4.txt`), so v4 is not rescored.",
          "v2 and v3 have no wild4 predictions; Kimi has none for wild3.", ""]
    for set_name in REAL:
        n_new = len([1 for line in open(os.path.join(ROOT, "data", f"{set_name}.jsonl"), encoding="utf-8")])
        L += [f"## {set_name} ({n_new} items)", "",
              "| system | match, old gold | match, v6 gold | match v6, v6 gold | faithful, old | faithful, v6 | values, v6 | unconverted, v6 | copy, v6 | digits left | flagged |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for name in NAMES:
            a, b = o["real"].get(f"{name}|{set_name}|old"), o["real"].get(f"{name}|{set_name}|new")
            if not a:
                continue
            n = a["n"]
            L.append(f"| {NAMES[name]} | {pct(a['match'], n)} | {pct(b['match'], n)} | {pct(b['match_v6'], n)} | {a['faithful']} | {b['faithful']} | "
                     f"{pct(b['values'], n)} | {b['unconverted']} | {pct(b['copy'], n)} | {b['digits_left']} | {b['verifier_flag']} |")
        L.append("")
    L += ["## Four real sets together (v6 gold)", "", "| system | sets | match, old gold | match, v6 gold | match v6, v6 gold | values | copy | unconverted |", "|---|---|---|---|---|---|---|---|"]
    for name in NAMES:
        sets = [s for s in REAL if f"{name}|{s}|new" in o["real"]]
        tot = lambda which, k: sum(o["real"][f"{name}|{s}|{which}"][k] for s in sets)  # noqa: E731
        n = tot("new", "n")
        L.append(f"| {NAMES[name]} | {', '.join(sets)} | {pct(tot('old', 'match'), n)} | {pct(tot('new', 'match'), n)} | {pct(tot('new', 'match_v6'), n)} | {pct(tot('new', 'values'), n)} | {pct(tot('new', 'copy'), n)} | {tot('new', 'unconverted')} |")
    L += ["", "On the three sets both have predictions for (wild, wildtest, wild4; 594 items):", "",
          "| system | match, old gold | match, v6 gold | match v6, v6 gold | values | copy |", "|---|---|---|---|---|---|"]
    for name in ("v5", "kimi"):
        tot = lambda which, k: sum(o["real"][f"{name}|{s}|{which}"][k] for s in ("wild", "wildtest", "wild4"))  # noqa: E731
        L.append(f"| {NAMES[name]} | {pct(tot('old', 'match'), 594)} | {pct(tot('new', 'match'), 594)} | {pct(tot('new', 'match_v6'), 594)} | {pct(tot('new', 'values'), 594)} | {pct(tot('new', 'copy'), 594)} |")
    L += ["", "## Synthetic eval (gold unchanged; three seeds pooled, 1,300 items each)", "",
          "| system | split | n | match | faithful | values | copy | unconverted | flagged |", "|---|---|---|---|---|---|---|---|---|"]
    for name in ("base", "v2", "v3", "v5"):
        for split, r in o["synthetic"][name].items():
            n = r["n"]
            L.append(f"| {name} | {split.replace('split:', '')} | {n} | {100 * r['match'] / n:.1f}% | {100 * r['faithful'] / n:.1f}% | "
                     f"{100 * r['values'] / n:.1f}% | {100 * r['copy'] / n:.1f}% | {r['unconverted']} | {r['verifier_flag']} |")
    counts = []
    for name, path in [(s, os.path.join(ROOT, "data", f"{s}.jsonl")) for s in REAL] + [("data/eval.jsonl", os.path.join(ROOT, "data", "eval.jsonl"))]:
        rows = [json.loads(line) for line in open(path, encoding="utf-8")]
        counts.append(f"{name} {sum(not verify(r['input'], r['output']) for r in rows)}/{len(rows)}")
    GOLD_LINE = "False alarms on gold primaries: " + ", ".join(counts) + " (rows it was developed on)."
    gen = json.load(open(os.path.join(HERE, "generated_check.json"), encoding="utf-8"))
    GENERATED_LINE = ("On generator output (`generated_check.py`, 100,000 rows plus 10,000 contrast rows per seed; every row is a correct reading): "
                      + ", ".join(f"seed {k} {v['flagged']}/{v['rows']}" for k, v in sorted(gen.items(), key=lambda kv: int(kv[0])))
                      + ". Seed 123 is the sample the 311 false alarms were reported on (0.28% before the fix); the other seeds were not looked at while fixing.")
    L += ["", "## Verifier (`verifier.py`)", "",
          GOLD_LINE, GENERATED_LINE,
          "Regenerated ALTs pass it by construction (`regold.py` drops a generated ALT that fails)."]
    alts = [(json.loads(line)) for s in REAL for line in open(os.path.join(ROOT, "data", f"{s}.jsonl"), encoding="utf-8")]
    flagged_alts = [(g["id"]) for g in alts for a in g["accept"] if not verify(g["input"], a)]
    L += [f"Reviewed ALTs kept from the old gold that it flags: {len(flagged_alts)} of {sum(len(g['accept']) for g in alts)} "
          f"({', '.join(sorted(set(flagged_alts)))}): short second years (`2001-2011` read `… முதல் பதினொன்று`), `இ20` read `இருபது இருபது`, "
          "`94/95` read with the century added, and the unparsed spelling `எழுநூறில்`.", "",
          "On predictions the v6 gold accepts (false alarms on correct output):", "", "| system | accepted predictions | flagged |", "|---|---|---|"]
    for name, r in o["match_but_flagged"].items():
        L.append(f"| {name} | {r['n']} | {len(r['flagged'])}{' (' + ', '.join(r['flagged']) + ')' if r['flagged'] else ''} |")
    v5 = {}
    for path in ("runs/v5eval/ckpt_v5_checkpoint-804/preds_adapter_seed1.jsonl",):
        for line in open(os.path.join(ROOT, path), encoding="utf-8"):
            r = json.loads(line)
            v5[r["id"]] = r["prediction"]
    by_id = {g["id"]: g for g in alts}
    caught = [i for i in KNOWN_VALUE_ERRORS if not verify(by_id[i]["input"], v5[i])]
    L += ["", f"Known v5 wrong-value cases: {len(caught)} of {len(KNOWN_VALUE_ERRORS)} flagged. Missed: "
          f"{', '.join(i for i in KNOWN_VALUE_ERRORS if i not in caught) or 'none'}."]
    L += ["", "## Remaining misses on wildtest and wild4 under the v6 gold (`match v6`)", "",
          "`model error`: the output breaks a convention, a value or the copy rule. `gold gap`: an acceptable reading the gold still",
          "lacks and no convention or ruling generates. `undecided`: values right, and the conventions do not say whether the form is accepted.", "",
          "| system | set | misses, old gold | misses, v6 gold | model error | gold gap | undecided |", "|---|---|---|---|---|---|---|"]
    detail = []
    for name in ("v5", "kimi"):
        for set_name in ("wildtest", "wild4"):
            rows = o["misses"][f"{name}|{set_name}"]
            still = [r for r in rows if not r["new_match"]]
            missing = [r["id"] for r in still if r["id"] not in LABELS[name]]
            assert not missing, missing
            c = collections.Counter(LABELS[name][r["id"]][0] for r in still)
            L.append(f"| {NAMES[name]} | {set_name} | {sum(not r['old_match'] for r in rows)} | {len(still)} | {c[M]} | {c[G]} | {c[B]} |")
            detail += [f"### {NAMES[name]}, {set_name}", "", "| id | class | verdict | values | copy | flagged | what |", "|---|---|---|---|---|---|---|"]
            for r in still:
                verdict, why = LABELS[name][r["id"]]
                detail.append(f"| {r['id']} | {r['class']} | {verdict} | {'ok' if r['values'] else 'wrong'} | {'ok' if r['copy'] else 'changed'} | {'yes' if r['verifier_flag'] else 'no'} | {why} |")
            fixed = [r for r in rows if r["new_match"]]
            detail += ["", "Old-gold misses the v6 gold now accepts (gold errors, fixed): "
                       + (", ".join(f"{r['id']} ({'/'.join(sorted(changes[r['id']])) or 'rule ALT'})" for r in fixed) or "none") + ".", ""]
    L += [""] + detail
    L += ["## Gold against style_guide.py", "",
          "Readings where the documented convention and the gold primary differ. The documented reading is now an ALT in every",
          "case (rule `SG` in `data/v6_gold_changes.md`, or an ALT that was already there); no primary was changed.", "",
          "| id | written | gold primary | style_guide.py | status |", "|---|---|---|---|---|",
          "| wild3-0032 | `22671/22672` | digits `/` digits | digits, comma, digits | comma form added as ALT |",
          "| wild3-0053 | second `+06:30` | `பிளஸ் பூஜ்ஜியம் ஆறு முப்பதின்` | hour without the leading zero | ALT added; the first offset in the same primary already drops the zero |",
          "| wild4-0044 | `10:00:00க்கு` | `பத்துக்கு` | all three parts: `பத்து பூஜ்ஜியம் பூஜ்ஜியத்துக்கு` | already an ALT; the primary could be swapped |",
          "| wild3-0012 | `4/9` (bowling) | `… நான்கு விக்கெட்டுகள்` | `… நான்கு விக்கெட்` | ALT added |",
          "| wild3-0151 | `94 கி.கி` | `கிலோகிராம்` | `கிலோ` (unit table) | ALT added |",
          "| wild3-0007, wild3-0010 | `தளம் 1/5` | `ஒன்று ஐந்து` | same; `பை` accepted | `ஒன்று பை ஐந்து` added as ALT |",
          "| 20 rows with `Nவது` / `N ஆவது` | ordinal | `…ாவது` | same; `…ாம்` accepted | `…ாம்` added as ALT by rule (`alts.py`, rule SG) |",
          "| wild4-0053 | `-39° சென்டிகிரேட் ஆக இருப்பதுதான்` | `சென்டிகிரேட் ஆக` (C2) | merged `சென்டிகிரேட்டாக` | already an ALT since round 1 |", "",
          "Checked and found in agreement: mixed fraction `1-3/8`, name `8-17`, ratings `3/5`, door number `49/1`, seasons, `9/11`, times",
          "(`:30` up to 12, `:00` before `மணி`, 24-hour), offsets, verses, ratios, century ranges, scaled money, letter-digit codes, glued Tamil letters.", "",
          "## Still open", "",
          "- wild4-0041 (Kimi): `±` read `பிளஸ் அல்லது மைனஸ்`; the gold and the style guide have only `பிளஸ் மைனஸ்`."]
    open(os.path.join(HERE, "report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:14]))
    print("\n".join(l for l in L if l.startswith(("| v5", "| Kimi", "Known", "Reviewed", "Across"))))


if __name__ == "__main__":
    main()
