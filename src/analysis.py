"""Error analysis for any prediction file (uid -> state).

Every slot error is put in one bucket:
  missed     : gold has a value, prediction empty
  extra      : prediction has a value, gold empty ("unmentioned fill")
  wrong      : both set, different values
and missed/extra errors are further tagged with whether the gold value is visible in the USER's words
(grounding check). A gold value that the user never said is a sign of annotation conventions
(e.g. the annotator copied a system offer) rather than a model failure.

usage: python src/analysis.py results/preds_rules.json [more files...]
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

from data import ROOT, SLOTS, load_hotel_turns
from grounding import grounded
from metrics import norm, slot_correct

OUT = ROOT / "results"


def analyse(turns, preds):
    buckets = defaultdict(Counter)
    examples = defaultdict(list)
    first_error_turn = Counter()
    for t in turns:
        if t.uid not in preds:
            continue
        p = preds[t.uid]
        for s in SLOTS:
            if slot_correct(s, p.get(s), t.gold.get(s)):
                continue
            pv = norm(s, p.get(s))
            gv = [norm(s, g) for g in t.gold.get(s, [])]
            if not pv:
                kind = "missed" + ("" if any(grounded(t, s, g) for g in gv) else " (gold not in user text)")
            elif not gv:
                kind = "extra" + ("" if grounded(t, s, pv) else " (ungrounded)")
            else:
                kind = "wrong value"
            buckets[s][kind] += 1
            examples[(s, kind)].append((t.uid, pv, gv, t.history[-2][1] if len(t.history) > 1 else "", t.user_utt))
    # error persistence: how many dialogue errors are carried forward from an earlier turn
    by_d = defaultdict(list)
    for t in turns:
        if t.uid in preds:
            by_d[t.dialogue_id].append(t)
    carried = fresh = 0
    for ts in by_d.values():
        ts.sort(key=lambda x: x.turn_idx)
        prev_bad = set()
        for t in ts:
            bad = {s for s in SLOTS if not slot_correct(s, preds[t.uid].get(s), t.gold.get(s))}
            carried += len(bad & prev_bad)
            fresh += len(bad - prev_bad)
            prev_bad = bad
    return buckets, examples, {"new_errors": fresh, "carried_errors": carried}


def report(name, turns, preds, k=3, seed=0):
    buckets, examples, pers = analyse(turns, preds)
    L = [f"## Error analysis: {name}", "",
         f"Slot errors that first appear on a turn: {pers['new_errors']}; errors carried over from the previous turn: {pers['carried_errors']}", "",
         "| Slot | " + " | ".join(["missed", "missed (gold not in user text)", "extra", "extra (ungrounded)", "wrong value"]) + " | total |",
         "|---|---|---|---|---|---|---|"]
    tot = Counter()
    for s in SLOTS:
        b = buckets[s]
        cols = [b[x] for x in ["missed", "missed (gold not in user text)", "extra", "extra (ungrounded)", "wrong value"]]
        tot.update(b)
        L.append(f"| {s} | " + " | ".join(map(str, cols)) + f" | {sum(cols)} |")
    L.append("| **all** | " + " | ".join(str(tot[x]) for x in ["missed", "missed (gold not in user text)", "extra", "extra (ungrounded)", "wrong value"]) + f" | {sum(tot.values())} |")
    L += ["", "Sampled examples (system turn / user turn / prediction vs gold):", ""]
    rng = random.Random(seed)
    top = sorted(examples, key=lambda kk: -len(examples[kk]))[:8]
    for key in top:
        ex = rng.sample(examples[key], min(k, len(examples[key])))
        L.append(f"- **{key[0]} / {key[1]}** ({len(examples[key])} errors)")
        for uid, pv, gv, sys_u, usr_u in ex:
            L.append(f"  - `{uid}` SYS: \"{sys_u[:120]}\" USER: \"{usr_u[:120]}\" → pred `{pv or '∅'}`, gold `{gv or '∅'}`")
    return "\n".join(L)


if __name__ == "__main__":
    turns = load_hotel_turns("test")
    parts = []
    files = [f for f in sys.argv[1:] if Path(f).exists()] or [str(OUT / "preds_rules.json")]
    for f in files:
        preds = json.load(open(f))
        parts.append(report(Path(f).stem.replace("preds_", ""), turns, preds))
    md = "\n\n".join(parts)
    (OUT / "error_analysis.md").write_text(md + "\n")
    print(md)
