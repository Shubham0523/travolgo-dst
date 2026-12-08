"""Normalisation + scoring. The same normaliser is applied to gold and predictions."""
import re
from collections import defaultdict

from data import SLOTS

NUM_WORDS = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
             "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}
DONTCARE = {"dontcare", "don't care", "dont care", "any", "doesn't matter", "no preference", "not mentioned_dontcare"}
EMPTY = {"", "none", "null", "not mentioned", "unknown", "n/a"}


def norm(slot, v):
    """Map a raw value to a canonical string; '' means 'not set'."""
    if v is None:
        return ""
    v = str(v).strip().lower()
    v = re.sub(r"\s+", " ", v)
    if v in EMPTY:
        return ""
    if v in DONTCARE:
        return "dontcare"
    if slot in ("hotel-stars", "hotel-bookpeople", "hotel-bookstay"):
        v = NUM_WORDS.get(v, v)
        m = re.match(r"^(\d+)", v)
        if m:
            v = m.group(1)
    if slot in ("hotel-parking", "hotel-internet"):
        v = {"free": "yes", "true": "yes", "false": "no"}.get(v, v)
    if slot == "hotel-type":
        v = {"guest house": "guesthouse", "guesthouses": "guesthouse", "hotels": "hotel"}.get(v, v)
    if slot == "hotel-pricerange":
        v = {"moderately priced": "moderate", "mid": "moderate", "inexpensive": "cheap"}.get(v, v)
    if slot == "hotel-area":
        v = {"center": "centre", "city centre": "centre", "central": "centre"}.get(v, v)
    if slot == "hotel-name":
        v = re.sub(r"^the ", "", v)
        v = v.replace("&", "and").replace("guest house", "guesthouse")
    return v


def slot_correct(slot, pred_val, gold_vals):
    p = norm(slot, pred_val)
    golds = {norm(slot, g) for g in (gold_vals or [])} - {""}
    if not golds:
        return p == ""
    return p in golds


def score(turns, preds):
    """turns: list[Turn]; preds: dict uid -> {slot: value}. Returns metrics dict."""
    n = 0
    joint = 0
    slot_ok = defaultdict(int)
    tp, fp, fn = defaultdict(int), defaultdict(int), defaultdict(int)
    for t in turns:
        if t.uid not in preds:
            continue
        p = preds[t.uid]
        n += 1
        all_ok = True
        for s in SLOTS:
            ok = slot_correct(s, p.get(s), t.gold.get(s))
            slot_ok[s] += ok
            all_ok &= ok
            pv = norm(s, p.get(s))
            gset = {norm(s, g) for g in t.gold.get(s, [])} - {""}
            if pv and gset:
                if pv in gset:
                    tp[s] += 1
                else:
                    fp[s] += 1; fn[s] += 1
            elif pv:
                fp[s] += 1
            elif gset:
                fn[s] += 1
        joint += all_ok
    per_slot = {}
    for s in SLOTS:
        prec = tp[s] / (tp[s] + fp[s]) if tp[s] + fp[s] else 0.0
        rec = tp[s] / (tp[s] + fn[s]) if tp[s] + fn[s] else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        per_slot[s] = {"acc": slot_ok[s] / n, "f1": f1}
    return {"n": n, "jga": joint / n, "per_slot": per_slot,
            "mean_slot_acc": sum(v["acc"] for v in per_slot.values()) / len(SLOTS)}


def unmentioned_fills(turns, preds):
    """A 'hallucinated fill': model sets a slot for which gold is empty
    (i.e. the user has not expressed that constraint so far)."""
    total_empty, fills = 0, 0
    by_slot = defaultdict(int)
    examples = []
    for t in turns:
        if t.uid not in preds:
            continue
        for s in SLOTS:
            if t.gold.get(s):
                continue
            total_empty += 1
            pv = norm(s, preds[t.uid].get(s))
            if pv:
                fills += 1
                by_slot[s] += 1
                examples.append((t.uid, s, pv))
    turns_with = len({u for u, _, _ in examples})
    n = sum(1 for t in turns if t.uid in preds)
    return {"rate_per_empty_slot": fills / max(total_empty, 1), "fills": fills,
            "turns_with_fill": turns_with, "turn_rate": turns_with / max(n, 1),
            "by_slot": dict(by_slot), "examples": examples}
