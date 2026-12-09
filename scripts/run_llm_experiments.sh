#!/usr/bin/env bash
# One command to reproduce every LLM result (Part 1 + Part 2) on a Mac/Linux box.
#
#   ./scripts/run_llm_experiments.sh                 # local model via Ollama (default qwen2.5:7b)
#   GEMINI_API_KEY=... ./scripts/run_llm_experiments.sh   # also runs Gemini (free AI Studio key)
#
# Every call is cached under results/cache/, so it is safe to stop (Ctrl-C) and rerun: it resumes.
# Ollama: ~3,200 calls. Gemini: ~3,200 calls (free tier is rate limited; the script paces itself
# and stops cleanly if the daily quota runs out - just rerun the next day).
set -euo pipefail
cd "$(dirname "$0")/.."

OLLAMA_MODEL=${OLLAMA_MODEL:-qwen2.5:7b}
GEMINI_MODEL=${GEMINI_MODEL:-gemini-3.5-flash-lite}
GEMINI_RPM=${GEMINI_RPM:-10}

if [ ! -d .venv ]; then python3 -m venv .venv; fi
. .venv/bin/activate
pip install -q -r requirements.txt
[ -f data/raw/dialogues_001.json ] || ./scripts/download_data.sh

KEEP_AWAKE=""
command -v caffeinate >/dev/null && KEEP_AWAKE="caffeinate -i"   # stop the Mac sleeping mid-run

python src/run_eval.py --no-llm          # rule baseline (instant)

if command -v ollama >/dev/null && [ "${SKIP_OLLAMA:-0}" != "1" ]; then
  ollama pull "$OLLAMA_MODEL"
  export DST_PROVIDER=ollama DST_MODEL="$OLLAMA_MODEL"
  $KEEP_AWAKE python src/run_eval.py --configs main
  $KEEP_AWAKE python src/reliability.py
fi

if [ -n "${GEMINI_API_KEY:-}" ]; then
  export DST_PROVIDER=gemini DST_MODEL="$GEMINI_MODEL"
  $KEEP_AWAKE python src/run_eval.py --configs main --rpm "$GEMINI_RPM"
  $KEEP_AWAKE python src/reliability.py --rpm "$GEMINI_RPM"
fi

python src/analysis.py results/preds_*_main.json results/preds_rules.json
python src/make_report.py
echo "All done. Tables: results/part1_*.md, results/part2_*.md, results/error_analysis.md"
