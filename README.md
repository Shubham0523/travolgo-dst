# TravolGo take-home: hotel dialogue state tracking on MultiWOZ 2.2

Predict the user's hotel booking constraints (10 slots) after every user turn, on the 71 hotel-only test
dialogues of MultiWOZ 2.2 (399 user turns). Compares a rule baseline with an LLM tracker, then measures
and reduces run-to-run variation and "unmentioned" slot fills.

**Report:** [`REPORT.md`](REPORT.md) (approach, results, error analysis, written answers).

## Results at a glance

<!--SUMMARY-->
| System | JGA | Mean slot acc | Latency p50 |
|---|---|---|---|
| rules | 40.1% | 91.0% | 0.0 ms |
| llm:main (gemini-3.5-flash-lite) | 48.1% | 91.8% | 3769.0 ms |
| llm:main (qwen2.5:7b) | 32.1% | 87.7% | 3156.5 ms |
<!--/SUMMARY-->

## Repository layout

```
src/
  data.py          load MultiWOZ 2.2, keep hotel-only dialogues, one example per user turn (71 / 399 check)
  metrics.py       value normalisation, joint goal accuracy, per-slot accuracy + F1, unmentioned fills
  baseline.py      rule-based tracker (regex + public hotel DB names + state carry-over)
  llm.py           LLM tracker: Gemini API or local Ollama, schema-constrained JSON, disk cache
  grounding.py     model-free detector for slot values with no evidence in the conversation
  run_eval.py      Part 1: evaluate rules + LLM on all 399 turns, cost and latency per turn
  reliability.py   Part 2: 5 runs x 200 fixed turns, variation metrics, mitigations, unmentioned fills
  analysis.py      error buckets (missed / extra / wrong, grounded or not, carried-over errors)
scripts/
  download_data.sh            fetch test + dev splits and hotel DB from the official MultiWOZ repo
  run_llm_experiments.sh      one command for every LLM result (resumable)
results/
  part1_*.md / .json          Part 1 tables per model
  part2_*.md / .json          Part 2 tables per model
  error_analysis.md           error buckets + sampled examples
  label_audit.md              manual audit of 30 baseline errors
  reliability_sample.json     the fixed 200 turn ids used in Part 2
  cache/                      every raw LLM response (gitignored; recreated by the scripts)
```

## Reproduce

Requirements: Python 3.10+, internet access for the dataset. For the LLM: [Ollama](https://ollama.com)
(local, free) and/or a free Gemini API key from Google AI Studio.

```bash
pip install -r requirements.txt
./scripts/download_data.sh

# Rule baseline only (instant, no API)
python src/run_eval.py --no-llm
python src/analysis.py results/preds_rules.json

# Everything, local model (about 3,200 calls; on an Apple-silicon Mac roughly 2-4 hours)
./scripts/run_llm_experiments.sh

# Everything, plus Gemini (free tier; the script paces requests and resumes after quota resets)
GEMINI_API_KEY=... ./scripts/run_llm_experiments.sh
```

Model choices are environment variables: `OLLAMA_MODEL` (default `qwen2.5:7b`), `GEMINI_MODEL`
(default `gemini-3.5-flash-lite`), `GEMINI_RPM` (default 10). Individual steps:

```bash
DST_PROVIDER=ollama DST_MODEL=qwen2.5:7b python src/run_eval.py --configs main
DST_PROVIDER=ollama DST_MODEL=qwen2.5:7b python src/reliability.py [--vote]
```

Every LLM response is cached in `results/cache/<provider_model>/<config>/`, so reruns cost nothing and an
interrupted run resumes. Delete the cache folder to re-query.

## Key decisions (details in the report)

- **Dev split for all tuning.** Rules and the prompt example were written from MultiWOZ dev dialogues; the
  test split was scored once per frozen system. Baseline: 42.8% JGA on dev, 40.1% on test.
- **Hotel names from the public hotel DB**, not from test labels.
- **Stateless LLM tracking:** the full conversation goes in each turn and the full state comes out, so an
  early mistake can be corrected later instead of being carried forward (carried-over errors are 68% of the
  baseline's slot errors).
- **Schema-constrained JSON** with enum values per slot, so output is always parseable and canonical.
- **Scoring:** a slot is correct if the normalised prediction matches any listed gold value, or both are
  empty; JGA needs all 10 slots right. The same normaliser is applied to gold and predictions.
- **Two LLMs:** a hosted API model (Gemini) and a small local model (Qwen 7B via Ollama) to ground the
  "fine-tune small vs prompt large" discussion in measured numbers.
