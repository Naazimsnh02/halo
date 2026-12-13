# Rebuild the training files: data/train.jsonl, data/train_free.jsonl and data/replay.jsonl.
# Needs an HF token (HF Inference, DeepInfra provider) and a Modal account (Blender and vLLM). Run from this folder:
#     bash build_data.sh
# Model sampling is not bit-exact, so a rebuild gives different rows of the same kind. The published files are on
# https://huggingface.co/datasets/naazimsnh02/blender-bpy-scripts.
set -euo pipefail
cd "$(dirname "$0")"
WRITER="Qwen/Qwen4-35B-A3B:deepinfra"
mkdir -p runs/data runs/free

retry_failed() {  # tasks file, scored file, out file: the tasks whose first script failed
  python - "$1" "$2" "$3" <<'PY'
import json, sys
failed = {json.loads(l)["id"] for l in open(sys.argv[2], encoding="utf-8") if not json.loads(l)["passed"]}
open(sys.argv[3], "w", encoding="utf-8").writelines(
    l for l in open(sys.argv[1], encoding="utf-8") if json.loads(l)["id"] in failed)
PY
}

# Test sets: generator seed 7, 25 requests per task type, and the same requests reworded. A rewording that
# changes a number or a quoted name is not kept in test_para.
python tasks.py --seed 7 --per-family 25 --out data/test_tasks.jsonl
python paraphrase.py --tasks data/test_tasks.jsonl --out runs/data/test_para_all.jsonl --workers 16
python -c "
import json
rows = [l for l in open('runs/data/test_para_all.jsonl', encoding='utf-8') if json.loads(l).get('paraphrased')]
open('data/test_para.jsonl', 'w', encoding='utf-8').writelines(rows)"

# Generator requests: 600 per task type, reworded, one script each by the writer model, kept if it passes in
# Blender; failures get a second attempt at temperature 0.7.
python tasks.py --seed 100 --per-family 600 --out runs/data/train_tasks.jsonl
python paraphrase.py --tasks runs/data/train_tasks.jsonl --out runs/data/train_para.jsonl --workers 64
python generate.py --tasks runs/data/train_para.jsonl --model "$WRITER" --out runs/data/train_gen.jsonl --workers 64 --max-tokens 8192
python score_run.py --tasks runs/data/train_para.jsonl --gen runs/data/train_gen.jsonl
retry_failed runs/data/train_para.jsonl runs/data/train_gen.scored.jsonl runs/data/retry_tasks.jsonl
python generate.py --tasks runs/data/retry_tasks.jsonl --model "$WRITER" --out runs/data/retry_gen.jsonl --workers 64 --max-tokens 12000 --temperature 0.7
python score_run.py --tasks runs/data/retry_tasks.jsonl --gen runs/data/retry_gen.jsonl
python build_sft.py --tasks runs/data/train_para.jsonl --gen runs/data/train_gen.jsonl runs/data/retry_gen.jsonl --out data/train.jsonl
python overlap.py --train data/train.jsonl --train-tasks runs/data/train_para.jsonl \
  --test data/test_tasks.jsonl data/test_para.jsonl data/handwritten.jsonl data/handwritten2.jsonl --drop 0.7

# Free-form requests: the writer model authors a request with its checks; a separate call writes a script from
# the request text alone; the row is kept only if that script passes the authored checks in Blender.
python author.py --seed 500 --n 4500 --out runs/free/tasks.jsonl --workers 96
python generate.py --tasks runs/free/tasks.jsonl --model "$WRITER" --out runs/free/gen.jsonl --workers 96 --max-tokens 12000
python score_run.py --tasks runs/free/tasks.jsonl --gen runs/free/gen.jsonl
retry_failed runs/free/tasks.jsonl runs/free/gen.scored.jsonl runs/free/retry_tasks.jsonl
python generate.py --tasks runs/free/retry_tasks.jsonl --model "$WRITER" --out runs/free/retry_gen.jsonl --workers 96 --max-tokens 12000 --temperature 0.7
python score_run.py --tasks runs/free/retry_tasks.jsonl --gen runs/free/retry_gen.jsonl
python build_sft.py --tasks runs/free/tasks.jsonl --gen runs/free/gen.jsonl runs/free/retry_gen.jsonl --out data/train_free.jsonl
mv data/overlap_report.json data/overlap_report_templated.json
python overlap.py --train data/train_free.jsonl --train-tasks runs/free/tasks.jsonl \
  --test data/test_tasks.jsonl data/test_para.jsonl data/handwritten.jsonl data/handwritten2.jsonl --drop 0.5
mv data/overlap_report.json data/overlap_report_free.json
mv data/overlap_report_templated.json data/overlap_report.json

# Self-replay: the base model's own answers to 1,200 UltraChat and 300 GSM8K-train prompts.
python general_check.py prompts
python -m modal run modal_vllm.py --tasks data/replay_prompts.jsonl --model Qwen/Qwen3-4B-Instruct-2507 --out runs/replay_base.jsonl --max-tokens 3500
python general_check.py replay data/replay_prompts.jsonl runs/replay_base.jsonl data/replay.jsonl
