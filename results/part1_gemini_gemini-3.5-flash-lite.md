| System | n | JGA | Mean slot acc | Latency p50 / p95 (ms) | Tokens in / out | $/turn (paid rates) | Unmentioned-fill turns |
|---|---|---|---|---|---|---|---|
| rules | 399 | 0.401 | 0.910 | 0.0 / 0.0 | n/a | 0.00000 | 0.231 |
| llm:main (gemini-3.5-flash-lite) | 399 | 0.481 | 0.918 | 3769.0 / 26455.0 | 744 / 77 | 0.00042 | 0.376 |

Per-slot accuracy (F1 in brackets):

| Slot | rules | llm:main (gemini-3.5-flash-lite) |
|---|---|---|
| hotel-area | 0.860 (0.86) | 0.860 (0.87) |
| hotel-pricerange | 0.937 (0.95) | 0.945 (0.95) |
| hotel-type | 0.732 (0.72) | 0.759 (0.81) |
| hotel-stars | 0.905 (0.90) | 0.960 (0.96) |
| hotel-parking | 0.945 (0.90) | 0.960 (0.96) |
| hotel-internet | 0.967 (0.96) | 0.952 (0.95) |
| hotel-name | 0.835 (0.80) | 0.872 (0.83) |
| hotel-bookday | 0.985 (0.97) | 0.957 (0.94) |
| hotel-bookpeople | 0.947 (0.91) | 0.967 (0.95) |
| hotel-bookstay | 0.987 (0.98) | 0.947 (0.93) |
