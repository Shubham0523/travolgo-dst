"""Part 1: evaluate the rule baseline and the LLM tracker on all 399 hotel-only test turns.

usage: python src/run_eval.py [--configs main plain] [--no-llm]
"""
import argparse
import asyncio
import json
import statistics as st
import time

import baseline
import llm
from data import ROOT, SLOTS, load_hotel_turns
from metrics import score, unmentioned_fills

OUT = ROOT / "results"


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))] if xs else 0.0


def summarize(name, turns, preds, recs=None, latency_ms=None):
    m = score(turns, preds)
    h = unmentioned_fills(turns, preds)
    row = {"system": name, "n": m["n"], "jga": m["jga"], "mean_slot_acc": m["mean_slot_acc"],
           "per_slot": m["per_slot"], "unmentioned_fill_turn_rate": h["turn_rate"],
           "unmentioned_fill_slot_rate": h["rate_per_empty_slot"], "unmentioned_by_slot": h["by_slot"]}
    if recs:
        lat = [r["latency_s"] * 1000 for r in recs]
        row.update(latency_ms_mean=st.mean(lat), latency_ms_p50=pct(lat, .5), latency_ms_p95=pct(lat, .95),
                   input_tokens_mean=st.mean(r["input_tokens"] for r in recs),
                   output_tokens_mean=st.mean(r["output_tokens"] for r in recs),
                   thinking_tokens_mean=st.mean(r.get("thinking_tokens", 0) for r in recs),
                   cost_usd_per_turn_paid=st.mean(r.get("cost_usd_paid_rates", 0) for r in recs),
                   parse_errors=sum(1 for r in recs if r["error"]), model=recs[0]["model"])
    else:
        row.update(latency_ms_mean=latency_ms, latency_ms_p50=latency_ms, latency_ms_p95=latency_ms,
                   cost_usd_per_turn_paid=0.0)
    return row


def to_md(rows):
    L = ["| System | n | JGA | Mean slot acc | Latency p50 / p95 (ms) | Tokens in / out | $/turn (paid rates) | Unmentioned-fill turns |",
         "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        tok = f"{r.get('input_tokens_mean', 0):.0f} / {r.get('output_tokens_mean', 0):.0f}" if "input_tokens_mean" in r else "n/a"
        L.append(f"| {r['system']} | {r['n']} | {r['jga']:.3f} | {r['mean_slot_acc']:.3f} | "
                 f"{r['latency_ms_p50']:.1f} / {r['latency_ms_p95']:.1f} | {tok} | {r['cost_usd_per_turn_paid']:.5f} | "
                 f"{r['unmentioned_fill_turn_rate']:.3f} |")
    L += ["", "Per-slot accuracy (F1 in brackets):", "",
          "| Slot | " + " | ".join(r["system"] for r in rows) + " |", "|---|" + "---|" * len(rows)]
    for s in SLOTS:
        L.append(f"| {s} | " + " | ".join(f"{r['per_slot'][s]['acc']:.3f} ({r['per_slot'][s]['f1']:.2f})" for r in rows) + " |")
    return "\n".join(L)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", nargs="*", default=["main"])
    ap.add_argument("--no-llm", action="store_true")
    ap.add_argument("--rpm", type=int, default=10)
    a = ap.parse_args()

    turns = load_hotel_turns("test")
    assert len(turns) == 399
    rows = []
    t0 = time.perf_counter()
    bp = baseline.run(turns)
    rows.append(summarize("rules", turns, bp, latency_ms=(time.perf_counter() - t0) * 1000 / len(turns)))
    json.dump(bp, open(OUT / "preds_rules.json", "w"), indent=0)

    if not a.no_llm:
        for c in a.configs:
            tr = llm.LLMTracker(llm.CONFIGS[c], rpm=a.rpm)
            complete = await tr.run_many(turns, runs=(0,))
            recs = tr.load(turns, 0)
            preds = {u: r["state"] for u, r in recs.items()}
            json.dump(preds, open(OUT / f"preds_{llm.model_tag(tr.cfg)}_{c}.json", "w"), indent=0)
            name = f"llm:{c} ({llm.CONFIGS[c].model})" + ("" if complete else " PARTIAL")
            rows.append(summarize(name, [t for t in turns if t.uid in preds], preds, list(recs.values())))

    tag = "rules" if a.no_llm else llm.model_tag(llm.CONFIGS[a.configs[0]])
    json.dump(rows, open(OUT / f"part1_{tag}.json", "w"), indent=1)
    md = to_md(rows)
    (OUT / f"part1_{tag}.md").write_text(md + "\n")
    print(md)


if __name__ == "__main__":
    asyncio.run(main())
