import json,sys,os,collections
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,ROOT)
from verifier import verify, extract
def rows(p): return [json.loads(l) for l in open(os.path.join(ROOT,p),encoding="utf-8")]
sets={n:rows(f"data/{n}.jsonl") for n in ("wild","wildtest","wild3","wild4")}
sets["eval.jsonl"]=rows("data/eval.jsonl")
for s in (1,2,3): sets[f"eval_seed{s}"]=rows(f"runs/v5eval/ckpt_v5_checkpoint-804/eval_seed{s}.jsonl")
show=len(sys.argv)>1
for n,rs in sets.items():
    bad=[(g,verify(g["input"],g["output"])) for g in rs]; bad=[(g,v) for g,v in bad if not v]
    print(f"{n:12} gold rows {len(rs):5}  false alarms {len(bad):3} ({len(bad)/len(rs):.2%})")
    if show:
        for g,v in bad[:int(sys.argv[1])]:
            print("  ",g["id"],g["class"],"|",g["input"][:150]); print("     G:",g["output"][:170]); print("     ",v.reason)
