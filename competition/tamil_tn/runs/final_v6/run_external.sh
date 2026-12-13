#!/usr/bin/env bash
# External models on the frozen test inputs through the Hugging Face router, short instruction and full style guide.
cd "$(dirname "$0")/../.."
PY=${PY:-python}
for model in moonshotai/Kimi-K3.1-Pro Qwen/Qwen3.8-2.4T-A95B zai-org/GLM-5.3 \
             openai/gpt-oss-120b google/gemma-4-31B-it; do
  tag=${model#*/}
  (
    $PY predict.py runs/final_v6/test_inputs.jsonl runs/final_v6/ext_${tag}_short.jsonl --model "$model" \
        --base-url https://router.huggingface.co/v1 --api-key-env HF_TOKEN --workers 8 --max-tokens 16000 --timeout 900 \
        > runs/final_v6/ext_${tag}_short.log 2>&1
    $PY predict.py runs/final_v6/test_inputs.jsonl runs/final_v6/ext_${tag}_style.jsonl --model "$model" --style \
        --base-url https://router.huggingface.co/v1 --api-key-env HF_TOKEN --workers 8 --max-tokens 16000 --timeout 900 \
        > runs/final_v6/ext_${tag}_style.log 2>&1
  ) &
done
wait
