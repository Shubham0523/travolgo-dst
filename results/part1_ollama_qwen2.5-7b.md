| System | n | JGA | Mean slot acc | Latency p50 / p95 (ms) | Tokens in / out | $/turn (paid rates) | Unmentioned-fill turns |
|---|---|---|---|---|---|---|---|
| rules | 399 | 0.401 | 0.910 | 0.0 / 0.0 | n/a | 0.00000 | 0.231 |
| llm:main (qwen2.5:7b) | 399 | 0.321 | 0.877 | 3156.5 / 5063.0 | 719 / 56 | 0.00000 | 0.496 |

Per-slot accuracy (F1 in brackets):

| Slot | rules | llm:main (qwen2.5:7b) |
|---|---|---|
| hotel-area | 0.860 (0.86) | 0.777 (0.78) |
| hotel-pricerange | 0.937 (0.95) | 0.832 (0.84) |
| hotel-type | 0.732 (0.72) | 0.677 (0.76) |
| hotel-stars | 0.905 (0.90) | 0.872 (0.87) |
| hotel-parking | 0.945 (0.90) | 0.910 (0.91) |
| hotel-internet | 0.967 (0.96) | 0.930 (0.93) |
| hotel-name | 0.835 (0.80) | 0.852 (0.81) |
| hotel-bookday | 0.985 (0.97) | 0.962 (0.93) |
| hotel-bookpeople | 0.947 (0.91) | 0.985 (0.97) |
| hotel-bookstay | 0.987 (0.98) | 0.972 (0.96) |
