# Hotel dialogue state tracking on MultiWOZ 2.2: rules vs LLM, and how reliable the LLM is

## 1. Task and setup

After every user turn, predict 10 hotel slots (area, pricerange, type, stars, parking, internet, name,
bookday, bookpeople, bookstay) on the 71 hotel-only test dialogues of MultiWOZ 2.2 (399 user turns; the
count is asserted in code). A slot is correct if the prediction matches **any** listed gold value, or both
are empty; joint goal accuracy (JGA) needs all 10 right. Gold and predictions go through the same
normaliser ("guest house" → "guesthouse", "center" → "centre", "two" → "2", leading "the" dropped from
names). Per-slot accuracy is reported with F1 beside it because accuracy is inflated by the many turns
where a slot is empty on both sides.

**No test-set tuning.** I loaded the MultiWOZ **dev** split (61 hotel-only dialogues) and used it for every
design decision: writing the rules, choosing between rule variants, and the worked example in the prompt.
Each system was frozen before it saw test data.

## 2. Approach

**Rule baseline.** Regexes per slot over the current user utterance, merged into the carried-over state
(new values overwrite). Hotel names come from the public MultiWOZ hotel database (33 hotels plus aliases),
not from test labels. Two pieces of context: a bare number answers the system's last question ("How many
nights?" → "3"), and "doesn't matter" is attached to the slot the user or the system just mentioned. A
system-proposed hotel is adopted when the user accepts it or the system confirms a booking. Two choices were
decided on dev: a narrow "type=hotel" rule beat a broad one (42.8% vs 40.6% JGA) because the labels for the
generic word "hotel" are inconsistent (Section 5), and the "accept the offer" name rule beat stricter
variants (42.8% vs 39.9%).

**LLM tracker.** One call per user turn, **stateless**: the whole conversation so far goes in and the complete
state comes out. The alternative (previous state + latest turn → updated state) is cheaper, but it
propagates mistakes, and carry-over was the baseline's biggest failure mode (Section 5). The prompt holds
short value rules (when to use "dontcare", when a proposed hotel counts as chosen, "do not copy facts the
assistant merely mentioned") and one worked 3-turn example taken from dev. Output is **constrained by a JSON
schema** with an enum per categorical slot, so every reply parses and uses canonical values. Two models:
**Gemini 3.5 Flash-Lite** (hosted API, free tier) and **Qwen 2.5 7B** run locally with Ollama on an Apple M5 laptop
(24 GB). Every response is cached to disk with token counts and latency.

## 3. Results (Part 1, all 399 test turns)

<!--P1-->
| System | n | JGA | Mean slot acc | Latency p50 / p95 (ms) | Tokens in / out | $/turn (paid rates) | Unmentioned-fill turns |
|---|---|---|---|---|---|---|---|
| rules | 399 | 0.401 | 0.910 | 0.0 / 0.0 | n/a | 0.00000 | 0.231 |
| llm:main (gemini-3.5-flash-lite) | 399 | 0.481 | 0.918 | 3769.0 / 26455.0 | 744 / 77 | 0.00042 | 0.376 |
| llm:main (qwen2.5:7b) | 399 | 0.321 | 0.877 | 3156.5 / 5063.0 | 719 / 56 | 0.00000 | 0.496 |

Per-slot accuracy (F1 in brackets):

| Slot | rules | llm:main (gemini-3.5-flash-lite) | llm:main (qwen2.5:7b) |
|---|---|---|---|
| hotel-area | 0.860 (0.86) | 0.860 (0.87) | 0.777 (0.78) |
| hotel-pricerange | 0.937 (0.95) | 0.945 (0.95) | 0.832 (0.84) |
| hotel-type | 0.732 (0.72) | 0.759 (0.81) | 0.677 (0.76) |
| hotel-stars | 0.905 (0.90) | 0.960 (0.96) | 0.872 (0.87) |
| hotel-parking | 0.945 (0.90) | 0.960 (0.96) | 0.910 (0.91) |
| hotel-internet | 0.967 (0.96) | 0.952 (0.95) | 0.930 (0.93) |
| hotel-name | 0.835 (0.80) | 0.872 (0.83) | 0.852 (0.81) |
| hotel-bookday | 0.985 (0.97) | 0.957 (0.94) | 0.962 (0.93) |
| hotel-bookpeople | 0.947 (0.91) | 0.967 (0.95) | 0.985 (0.97) |
| hotel-bookstay | 0.987 (0.98) | 0.947 (0.93) | 0.972 (0.96) |

Latency for the LLMs is wall-clock per call (Gemini: free-tier API over the internet; Ollama: local, one request at a time). $/turn is at paid list prices where known; the free tier and the local model cost $0. Gemini $/turn uses gemini-3.5-flash-lite paid Standard rates of $0.30 / $2.50 per 1M input / output tokens (output includes thinking), taken from third-party price trackers because Google's pricing page did not list the model yet (checked 2026-12-08). gemini-2.5-flash, the model first planned, is no longer served to new API keys.
<!--/P1-->

<!--P1_NOTES-->

## 4. Reliability (Part 2, 200 fixed turns × 5 runs)

The 200 turns were sampled once (seed 0) and saved (`results/reliability_sample.json`). Each configuration
ran 5 times. I report the share of turns whose normalised state is not identical across all 5 runs, the
per-(turn, slot) flip rate, the average disagreement between pairs of runs, and JGA mean ± std across runs.
The configurations add one fix at a time:

* **plain**: "reply with JSON only", model-default sampling. This is the naive starting point.
* **main (fix 1)**: schema-constrained decoding with enum values. Removes formatting and synonym
  variation ("guest house" / "guesthouse", "4" / "four"), plus parse failures.
* **temp0 (fix 2)**: main + temperature 0 + fixed seed. Removes sampling variation.

Side note: the newest Claude models no longer accept a temperature setting, so "set temperature
to 0" is not a universal lever. Gemini and local models still allow it, which is one reason they were
used here.

<!--P2-->
Model: ollama_qwen2.5-7b

| Config | Calls/turn | Turns with any change (5 runs) | Slot flip rate | Pairwise turn disagreement | JGA mean ± std (200 turns) | Parse errors | Tokens/turn | Latency p50 (ms) |
|---|---|---|---|---|---|---|---|---|
| plain | 1 | 0.315 | 0.0450 | 0.185 | 0.311 ± 0.011 | 0 | 780 | 3368 |
| main | 1 | 0.305 | 0.0395 | 0.161 | 0.317 ± 0.018 | 0 | 775 | 3305 |
| temp0 | 1 | 0.000 | 0.0000 | 0.000 | 0.330 ± 0.000 | 0 | 773 | 3389 |

Part 2 reliability was run on the local model only. Gemini's free tier allows 500 requests per model per day, which covers Part 1 (399 calls) but not the ~3,000 calls of the 5-run reliability study.
<!--/P2-->

<!--P2_NOTES-->

**Unmentioned fills.** I count a fill as "unmentioned" when the model sets a slot whose gold value is empty
(the user has not expressed it yet). Proposed catch: `src/grounding.py` is a model-free check that flags a
value with no evidence in the user's own words (synonyms allowed; hotel names may come from the system,
since users accept proposals). It costs nothing and runs on every turn. A flagged slot should be confirmed
with the user before any booking action, not silently dropped.

How often it happens, and how well the check catches it (all 399 test turns; a positive is a filled slot whose gold is empty):

| System | Unmentioned fills | Detector precision | Detector recall | Slots flagged |
|---|---|---|---|---|
| rules | 106 | 0.56 | 0.05 | 0.5% |
| Qwen 2.5 7B | 319 | 0.76 | 0.58 | 11.6% |
| Gemini 3.5 Flash-Lite | 200 | 0.59 | 0.35 | 5.8% |

The rules rarely invent values they have no text for, so their fills are mostly annotation-timing issues the
check cannot see. For Qwen the check catches more than half of the fills, and three of every four flags are
real. Many of the misses are values the user did say but that gold records late or not at all, so measured
recall understates how much the check protects a booking.

## 5. Error analysis

**Errors are sticky.** For the rule baseline, 245 of 359 slot errors (68%) are carried over from the
previous turn. One missed "dontcare" or one wrong hotel name keeps every later turn of that dialogue wrong
under JGA. That is why JGA (40%) and mean slot accuracy (91%) tell such different stories.

**The labels set a low ceiling.** I hand-checked 30 random errors that first appear on a turn
(`results/label_audit.md`). Only **33%** were clear tracker mistakes (typos like "five starts", "dont need
parking" without the apostrophe, unrecognised "I don't have a preference"). **23%** were wrong or late gold labels
("book 4 nights" labelled 3, "Area does not matter" left empty, the hotel name labelled one turn after the
booking). **43%** were annotation habits the user's words do not settle. Annotators copy attributes the
*system* stated about a named hotel into the user's state ("El Shaddai is a cheap guesthouse in the
centre" → area=centre, price=cheap), and they label the generic word "hotel" as type=hotel in about half the
cases. A tracker is rewarded for imitating these habits, and an instruction like "do not copy facts the
assistant merely mentioned" costs points on this benchmark even when it is the right product behaviour.

**Per slot.** `type` is the worst slot for the rules (73%) because of the "hotel" ambiguity above. `name`
(84%) suffers from both habits: names count once the user engages with an offer, and they are often
labelled late. The booking slots (day, people, stay) are near-solved by both systems, because users state
them explicitly.

<!--ERR_LLM-->

## 6. Written questions

**Q1. 92% offline, 70% in production: three likely causes and how to confirm each.**

*(a) The data shifted.* MultiWOZ is crowd-written from a goal sheet: polite, complete sentences, one domain
at a time. Real users write short fragments, make typos, change their minds mid-sentence, mix requests
("hotel and a taxi"), and if the channel is voice, add ASR errors. Our own errors show the sensitivity: "five
starts" and "dont" broke rules that worked on clean text. *Confirm:* label a few hundred production turns
with the same guideline and compare slot-value distributions, utterance length and typo rate; train a
quick classifier to tell offline from production turns (high AUC means real shift); score the model per
segment (channel, length, multi-domain) to find where the 22 points go.

*(b) The 92% was not an honest number.* The prompt or rules may have been tuned on the test set; the model
may have seen MultiWOZ during pre-training (it is public and widely copied); or production is scored
against a different definition of "correct" (for example a booking-outcome metric, or human raters who do
not share MultiWOZ's annotation habits, which are about 43% of our error sample). *Confirm:* re-score on a
fresh, never-tuned split and on a small set of new dialogues written in-house; have the production
raters re-label a slice of the offline set and measure agreement with the original gold.

*(c) The serving pipeline differs from the offline harness.* Offline, the model sees gold system turns and
the full history. In production it sees its own bot's replies (which may be wrong and compound), possibly
truncated history, a different prompt template, a different model version, timeouts or parse failures that
default to an empty state, and sampling settings nobody pinned. *Confirm:* replay logged production
conversations through the offline harness with identical inputs. If replay also scores about 70%, the
cause is the data; if it scores about 92%, diff the two pipelines (prompt, model id, history length,
error/timeout rate) and bisect.

**Q2. When would I fine-tune a small model instead of prompting a large one?**

When the task is narrow and stable, the volume is high, and latency matters. Dialogue state tracking is a
good fit: ten slots, closed vocabularies, and the schema changes rarely. *Data:* fine-tuning needs a few
thousand labelled turns. MultiWOZ has about 8k training dialogues, and when no labels exist I would use the
large prompted model to pre-label production traffic, review a sample by hand, and distill. *Cost:* the
prompt is about 700 input tokens per turn, re-sent on every turn; at millions of turns a month, a
self-hosted 1-8B model costs a fraction of a frontier API. *Latency:* a booking assistant (and especially a
voice agent) needs state in well under a second; a small model on our own hardware gives stable, low
latency without rate limits. <!--Q2_DATA--> *Maintenance* is the cost on the other side: a fine-tuned model
needs a training pipeline, a versioned eval set, drift monitoring and retraining whenever slots change,
whereas a prompt changes in minutes. Providers also deprecate or silently update hosted models, so a
self-hosted model pinned to a version is more reproducible. I would prompt a large model while the schema
is still moving or traffic is low, and switch to a distilled small model once the schema is stable and
the volume justifies the pipeline. A useful middle ground is routing: the small model by default, and the
large model only for turns where the grounding check or low confidence flags a problem.

**Q3. A regression test so a prompt or model change cannot silently make things worse.**

(1) A frozen, versioned **gate set** that is never used for prompt iteration (iteration uses dev). It is
stratified by slot, by turn depth, and by known hard patterns (dontcare, corrections, accepted offers,
negation, typos), and it grows with every production failure we fix. (2) A small set of **must-pass
cases** as unit tests, for example "I don't need parking" → parking=no. One failure blocks the change
whatever the averages say. (3) The **noise floor is measured first.** Part 2 shows the same configuration
moves JGA between runs, so each candidate runs several times, and the gate compares candidate vs
current with a *paired* test on the same turns (McNemar or paired bootstrap on turn correctness). It does
not compare two single numbers. (4) Gate on **several metrics**, not only JGA: per-slot accuracy, the
unmentioned-fill rate, parse errors, p95 latency and cost per turn, each with an allowed tolerance. A
change that gains 1 point of JGA but doubles invented hotel names should fail. (5) The CI job prints a
**diff of flipped turns** (newly wrong and newly right) for a human to read, pins model ids and decoding
settings in config, and saves every raw response so any regression can be replayed. After the offline
gate, ship to a shadow or canary slice and compare live metrics before full rollout.

**Q4. A "missing information" flag: precision or recall?**

Recall, with a floor on precision. The two errors have very different costs. A missed flag (false
negative) lets the system book with a slot the user never gave, or one the model invented: the wrong
night, the wrong number of guests, a hotel they did not choose. That costs money, cancellations and trust.
An unnecessary flag (false positive) costs one extra question, "Just to confirm, 3 nights from Friday for
2 people?". Users tolerate that, and it is the same confirmation step a human agent would take before
charging a card. The floor matters because a bot that keeps asking for things the user already said feels
broken and drives abandonment. So I would tune per slot: high recall on booking-critical slots (day,
people, stay, hotel name) right before a booking action, and higher precision on soft preferences
(area, stars), where guessing wrong only changes which options are shown. Our measurements support this:
the cheap grounding check flags 11.6% of Qwen's slots with 0.76 precision and 0.58 recall. That is one
confirmation question on a minority of turns, which is a good trade before a booking. Raising its recall
(for example a second LLM judge on booking-critical slots) is worth more than raising its precision.
