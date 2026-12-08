Model: ollama_qwen2.5-7b

| Config | Calls/turn | Turns with any change (5 runs) | Slot flip rate | Pairwise turn disagreement | JGA mean ± std (200 turns) | Parse errors | Tokens/turn | Latency p50 (ms) |
|---|---|---|---|---|---|---|---|---|
| plain | 1 | 0.315 | 0.0450 | 0.185 | 0.311 ± 0.011 | 0 | 780 | 3368 |
| main | 1 | 0.305 | 0.0395 | 0.161 | 0.317 ± 0.018 | 0 | 775 | 3305 |
| temp0 | 1 | 0.000 | 0.0000 | 0.000 | 0.330 ± 0.000 | 0 | 773 | 3389 |
