"""Rule-based dialogue state tracker (baseline).

Design: per user turn, extract slot values with regexes + the public hotel DB (name list),
then merge into the carried-over state (new values overwrite old ones).
Rules were written while looking at the DEV split only.
"""
import re

from data import load_hotel_db

NUM = r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
NUM_MAP = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
           "seven": "7", "eight": "8", "nine": "9", "ten": "10"}
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
DONTCARE_RE = re.compile(
    r"(doesn'?t matter|does not matter|don'?t care|do not care|no preference|not picky|"
    r"either is fine|any (area|part|price|type|star|of them)|whatever|not particular|don'?t mind|"
    r"not important|no particular)")


def _n(x):
    return NUM_MAP.get(x, x)


def _name_aliases(db):
    """Map surface strings -> canonical DB name (lowercase)."""
    aliases = {}
    for h in db:
        n = h["name"].lower()
        aliases[n] = n
        short = re.sub(r"^the ", "", n)
        aliases[short] = n
        for suf in (" hotel", " guest house", " guesthouse", " bed and breakfast", " lodge"):
            if short.endswith(suf) and len(short) > len(suf) + 3:
                aliases[short[: -len(suf)]] = n
    aliases.pop("express by holiday inn", None)
    aliases["holiday inn"] = "express by holiday inn cambridge"
    return dict(sorted(aliases.items(), key=lambda kv: -len(kv[0])))


class RuleTracker:
    def __init__(self):
        self.aliases = _name_aliases(load_hotel_db())

    def find_names(self, text):
        t = " " + re.sub(r"[^a-z0-9' -]", " ", text.lower()) + " "
        found = []
        for a, n in self.aliases.items():
            if f" {a} " in t and n not in found:
                found.append(n)
                t = t.replace(f" {a} ", " ")
        return found

    def extract(self, user, system):
        u = user.lower()
        s = (system or "").lower()
        out = {}

        # --- area
        m = re.search(r"\b(north|south|east|west|centre|center|central|city centre)\b", u)
        if m:
            out["hotel-area"] = {"center": "centre", "central": "centre", "city centre": "centre"}.get(m.group(1), m.group(1))
        # --- price
        m = re.search(r"\b(cheap|inexpensive|budget|moderate|moderately|mid-range|expensive|upscale|luxury)\b", u)
        if m:
            w = m.group(1)
            out["hotel-pricerange"] = ("cheap" if w in ("cheap", "inexpensive", "budget") else
                                       "moderate" if w in ("moderate", "moderately", "mid-range") else "expensive")
        # --- type
        if re.search(r"guest ?houses?\b", u) and not re.search(r"(not|n't|no) (want |need |like )?(a )?guest ?house", u):
            out["hotel-type"] = "guesthouse"
        elif re.search(r"(star|cheap|expensive|moderate\w*|priced) hotel\b|\b(be|is|prefer|want|rather) a hotel\b|hotel (rather|not|instead)|not a guest ?house|n't want a guest ?house", u):
            out["hotel-type"] = "hotel"
        # --- stars
        m = re.search(rf"\b{NUM}[- ]?stars?\b|\bstar rating of {NUM}\b|\brated {NUM}\b", u)
        if m:
            out["hotel-stars"] = _n(next(g for g in m.groups() if g))
        elif re.search(r"\b(zero|0)[- ]?star", u):
            out["hotel-stars"] = "0"
        # --- parking / internet
        if "parking" in u:
            out["hotel-parking"] = "no" if re.search(r"(no|n't|not|without) (need )?(free )?parking|parking (is not|isn't) (needed|necessary|required)|don'?t need parking", u) else "yes"
        if re.search(r"wi-?fi|internet", u) and not re.search(r"(n't|not|no) (need |care about )?(the )?(free )?(wi-?fi|internet)", u):
            out["hotel-internet"] = "yes"
        # --- day
        m = re.search(r"\b(" + "|".join(DAYS) + r")\b", u)
        if m:
            out["hotel-bookday"] = m.group(1)
        # --- people
        m = re.search(rf"\b{NUM} (people|persons|guests|adults|of us|ppl)\b|\bparty of {NUM}\b|\bgroup of {NUM}\b|\bfor {NUM} (?!nights?|days?)", u)
        if m:
            out["hotel-bookpeople"] = _n(next(g for g in m.groups() if g and g not in ("people", "persons", "guests", "adults", "of us", "ppl")))
        elif re.search(r"\b(just me|just myself|only me|1 person|one person|myself only|for myself)\b", u):
            out["hotel-bookpeople"] = "1"
        # --- stay
        m = re.search(rf"\b{NUM} (nights?|days?)\b", u)
        if m:
            out["hotel-bookstay"] = _n(m.group(1))

        # --- context: bare answers to a system question
        bare = re.fullmatch(rf"\s*(just |only )?{NUM}( please| thanks| thank you)?\W*", u)
        if bare:
            v = _n(bare.group(2))
            if re.search(r"how many (people|guests|persons)", s):
                out.setdefault("hotel-bookpeople", v)
            elif re.search(r"how many (nights|days)|how long", s):
                out.setdefault("hotel-bookstay", v)

        # --- dontcare: attach to the slot asked about (system) or named (user)
        if DONTCARE_RE.search(u):
            target = None
            for slot, kw in (("hotel-area", r"area|part of town|location|side of town"),
                             ("hotel-pricerange", r"price"), ("hotel-stars", r"star"),
                             ("hotel-type", r"type|guesthouse or|hotel or")):
                if re.search(kw, u):
                    target = slot; break
            if target is None:
                for slot, kw in (("hotel-area", r"area|part of town|location|side of town|where"),
                                 ("hotel-pricerange", r"price"), ("hotel-stars", r"star"),
                                 ("hotel-type", r"type|guesthouse or|hotel or")):
                    if re.search(kw, s):
                        target = slot; break
            if target and target not in out:
                out[target] = "dontcare"

        # --- name: mentioned by user, or offered by system and accepted / booked
        names = self.find_names(user)
        if names:
            out["hotel-name"] = names[0]
        else:
            sys_names = self.find_names(system or "")
            if len(sys_names) == 1:
                accept = re.search(r"\b(yes|yeah|sure|sounds (good|great)|book|reserve|reservation|that one|perfect|great)\b", u)
                booked = re.search(r"(booked|booking was successful|reference number|reservation (is|was) made)", s)
                if accept or booked:
                    out["hotel-name"] = sys_names[0]
        return out

    def track_dialogue(self, turns):
        """turns: list[Turn] of ONE dialogue in order. Returns {uid: state}."""
        state, preds = {}, {}
        for t in turns:
            system = t.history[-2][1] if len(t.history) > 1 else ""
            state = {**state, **self.extract(t.user_utt, system)}
            preds[t.uid] = dict(state)
        return preds


def run(turns):
    rt = RuleTracker()
    by_dial = {}
    for t in turns:
        by_dial.setdefault(t.dialogue_id, []).append(t)
    preds = {}
    for ts in by_dial.values():
        preds.update(rt.track_dialogue(sorted(ts, key=lambda x: x.turn_idx)))
    return preds
