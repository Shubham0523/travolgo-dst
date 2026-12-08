"""Cheap, model-free check for 'unmentioned' slot fills.

A predicted value is flagged as UNGROUNDED if no evidence for it appears in the conversation:
categorical values / numbers / days must appear in a USER utterance (synonyms allowed),
'dontcare' needs a no-preference phrase from the user, and a hotel name must appear somewhere
(user or system, since users often accept a name the system proposed).
"""
import re

from metrics import norm

NUM_WORDS = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
             "8": "eight", "9": "nine", "10": "ten"}
SYN = {
    ("hotel-area", "centre"): r"centre|center|central|downtown",
    ("hotel-pricerange", "cheap"): r"cheap|inexpensive|budget|low[- ]cost|affordable",
    ("hotel-pricerange", "moderate"): r"moderate|mid[- ]?range|reasonabl|average",
    ("hotel-pricerange", "expensive"): r"expensive|upscale|luxur|high[- ]end|pricey",
    ("hotel-type", "guesthouse"): r"guest ?house",
    ("hotel-type", "hotel"): r"hotel",
    ("hotel-parking", "yes"): r"parking|park",
    ("hotel-parking", "no"): r"parking|park",
    ("hotel-internet", "yes"): r"wi-?fi|internet",
    ("hotel-internet", "no"): r"wi-?fi|internet",
}
DONTCARE = r"matter|care|preference|any|whatever|either|not picky|mind|fine|flexible|open"


def user_text(turn):
    return " ".join(u for sp, u in turn.history if sp == "USER").lower()


def all_text(turn):
    return " ".join(u for _, u in turn.history).lower()


def grounded(turn, slot, value):
    v = norm(slot, value)
    if not v:
        return True
    ut = user_text(turn)
    if v == "dontcare":
        return re.search(DONTCARE, ut) is not None
    if slot == "hotel-name":
        toks = [w for w in re.sub(r"[^a-z0-9 ]", " ", v).split() if w not in ("the", "hotel", "guesthouse", "guest", "house", "and", "bed", "breakfast")]
        txt = re.sub(r"[^a-z0-9 ]", " ", all_text(turn))
        return any(re.search(rf"\b{re.escape(w)}", txt) for w in toks) if toks else True
    if slot in ("hotel-stars", "hotel-bookpeople", "hotel-bookstay"):
        pat = rf"\b({v}|{NUM_WORDS.get(v, v)})\b"
        if slot == "hotel-bookpeople" and v == "1":
            pat += r"|\bjust me\b|\bmyself\b|\bonly me\b|\bi will be alone\b"
        if slot == "hotel-bookpeople" and v == "2":
            pat += r"|\bcouple\b|\bmy (wife|husband|partner)\b"
        return re.search(pat, ut) is not None
    if slot == "hotel-bookday":
        return v in ut or v[:3] in ut
    pat = SYN.get((slot, v), re.escape(v))
    return re.search(pat, ut) is not None


def evaluate_detector(turns, preds):
    """preds: uid -> state. Positive class = 'unmentioned fill' (gold empty, prediction non-empty)."""
    tp = fp = fn = tn = 0
    for t in turns:
        if t.uid not in preds:
            continue
        for s, val in preds[t.uid].items():
            if not norm(s, val):
                continue
            is_fill = not t.gold.get(s)
            flagged = not grounded(t, s, val)
            tp += flagged and is_fill
            fp += flagged and not is_fill
            fn += (not flagged) and is_fill
            tn += (not flagged) and not is_fill
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": prec, "recall": rec,
            "flag_rate": (tp + fp) / max(tp + fp + fn + tn, 1)}
