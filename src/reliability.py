"""Part 2: run-to-run variation on a fixed 200-turn sample, two mitigations, unmentioned fills.

Configs compared (5 runs each on the same 200 turns), each adding one fix to the previous:
  plain  : naive prompting ("reply with JSON"), model-default temperature
  main   : mitigation 1 - schema-constrained decoding with enum values (the Part 1 system)
  temp0  : mitigation 2 - main + temperature 0 + fixed seed
  vote3  : optional (--vote) - per-slot majority vote over 3 samples of `main`
           (vote run i uses main runs {i, 5+2i, 6+2i}, so main needs runs 0..14)

usage: python src/reliability.py [--rpm 10] [--vote]
"""
import argparse
import asyncio
import itertools
import json
import random
import statistics as st
from collections import Counter

import llm
from data import ROOT, SLOTS, load_hotel_turns
from grounding import evaluate_detector
from metrics import norm, score, unmentioned_fills

OUT = ROOT / "results"
RUNS = 5


def sample_200(turns, seed=0):
    p = OUT / "reliability_sample.json"
    if p.exists():
        ids = json.load(open(p))
    else:
        ids = sorted(random.Random(seed).sample([t.uid for t in turns], 200))
        json.dump(ids, open(p, "w"), indent=0)
    keep = set(ids)
    return [t for t in turns if t.uid in keep]


def canon(state):
    return tuple(norm(s, state.get(s)) for s in SLOTS)


def vote(states):
    out = {}
    for s in SLOTS:
        vals = [norm(s, x.get(s)) for x in states]
        c = Counter(vals).most_common()
        best = c[0][0] if c[0][1] > 1 or len(c) == 1 else vals[0]  # no majority -> first sample
        if best:
            out[s] = best
    return out


def variation(turns, runs):
    """runs: list of dicts uid -> state (one per run)."""
    uids = [t.uid for t in turns if all(t.uid in r for r in runs)]
    unstable_turns = sum(1 for u in uids if len({canon(r[u]) for r in runs}) > 1)
    slot_flips = sum(1 for u in uids for i, s in enumerate(SLOTS) if len({canon(r[u])[i] for r in runs}) > 1)
    pair = [sum(canon(a[u]) != canon(b[u]) for u in uids) / len(uids) for a, b in itertools.combinations(runs, 2)]
    jgas = [score(turns, r)["jga"] for r in runs]
    per_slot_flip = {s: sum(1 for u in uids if len({canon(r[u])[i] for r in runs}) > 1) / len(uids)
                     for i, s in enumerate(SLOTS)}
    return {"n_turns": len(uids), "turns_any_change": unstable_turns / len(uids),
            "slot_flip_rate": slot_flips / (len(uids) * len(SLOTS)),
            "pairwise_turn_disagreement": st.mean(pair), "jga_mean": st.mean(jgas),
            "jga_std": st.pstdev(jgas), "jga_min": min(jgas), "jga_max": max(jgas), "per_slot_flip": per_slot_flip}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rpm", type=int, default=10)
    ap.add_argument("--vote", action="store_true", help="also run majority-vote-of-3 (10 extra main runs)")
    a = ap.parse_args()

    all_turns = load_hotel_turns("test")
    turns = sample_200(all_turns)
    names = ["plain", "main", "temp0"]
    trs = {k: llm.LLMTracker(llm.CONFIGS[k], rpm=a.rpm) for k in names}
    tag = llm.model_tag(trs["main"].cfg)
    ok = True
    for k in names:
        runs = range(RUNS + 2 * RUNS) if (k == "main" and a.vote) else range(RUNS)
        ok &= await trs[k].run_many(turns, runs=tuple(runs))

    def states(tr, r):
        return {u: rec["state"] for u, rec in tr.load(turns, r).items()}

    def cost(tr, runs):
        recs = [rec for r in runs for rec in tr.load(turns, r).values()]
        if not recs:
            return {"latency_ms_p50": 0, "tokens_per_turn": 0, "cost_paid_per_turn": 0, "parse_errors": 0}
        return {"latency_ms_p50": st.median(x["latency_s"] * 1000 for x in recs),
                "tokens_per_turn": st.mean(x["input_tokens"] + x["output_tokens"] for x in recs),
                "cost_paid_per_turn": st.mean(x.get("cost_usd_paid_rates", 0) for x in recs),
                "parse_errors": sum(1 for x in recs if x["error"])}

    res = {"model": tag}
    for k in names:
        res[k] = {**variation(turns, [states(trs[k], r) for r in range(RUNS)]), **cost(trs[k], range(RUNS)), "calls_per_turn": 1}
    if a.vote:
        v_runs = []
        for i in range(RUNS):
            group = [states(trs["main"], r) for r in (i, 5 + 2 * i, 6 + 2 * i)]
            v_runs.append({u: vote([g[u] for g in group]) for u in group[0] if all(u in g for g in group)})
        c = cost(trs["main"], range(15))
        res["vote3"] = {**variation(turns, v_runs), "latency_ms_p50": c["latency_ms_p50"], "parse_errors": c["parse_errors"],
                        "tokens_per_turn": 3 * c["tokens_per_turn"], "cost_paid_per_turn": 3 * c["cost_paid_per_turn"],
                        "calls_per_turn": 3}

    # Unmentioned fills + detector on the full 399-turn main run 0 (from Part 1).
    full = {u: r["state"] for u, r in trs["main"].load(all_turns, 0).items()}
    if full:
        sub = [t for t in all_turns if t.uid in full]
        h = unmentioned_fills(sub, full)
        res["unmentioned_fills_main_full_test"] = {k: v for k, v in h.items() if k != "examples"}
        res["unmentioned_fill_examples"] = h["examples"][:60]
        res["grounding_detector_main"] = evaluate_detector(sub, full)
    rules = json.load(open(OUT / "preds_rules.json"))
    res["unmentioned_fills_rules"] = {k: v for k, v in unmentioned_fills(all_turns, rules).items() if k != "examples"}
    res["grounding_detector_rules"] = evaluate_detector(all_turns, rules)

    res["complete"] = bool(ok)
    json.dump(res, open(OUT / f"part2_{tag}.json", "w"), indent=1)
    L = [f"Model: {tag}", "",
         "| Config | Calls/turn | Turns with any change (5 runs) | Slot flip rate | Pairwise turn disagreement | JGA mean ± std (200 turns) | Parse errors | Tokens/turn | Latency p50 (ms) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for k in names + ["vote3"]:
        if k in res:
            r = res[k]
            L.append(f"| {k} | {r['calls_per_turn']} | {r['turns_any_change']:.3f} | {r['slot_flip_rate']:.4f} | "
                     f"{r['pairwise_turn_disagreement']:.3f} | {r['jga_mean']:.3f} ± {r['jga_std']:.3f} | {r['parse_errors']} | "
                     f"{r['tokens_per_turn']:.0f} | {r['latency_ms_p50']:.0f} |")
    (OUT / f"part2_{tag}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    for k in ("unmentioned_fills_main_full_test", "grounding_detector_main", "unmentioned_fills_rules", "grounding_detector_rules"):
        if k in res:
            print(k, json.dumps(res[k]))


if __name__ == "__main__":
    asyncio.run(main())
