"""Load MultiWOZ 2.2 test split, keep hotel-only dialogues, flatten to one example per user turn."""
import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

SLOTS = [
    "hotel-area", "hotel-pricerange", "hotel-type", "hotel-stars", "hotel-parking",
    "hotel-internet", "hotel-name", "hotel-bookday", "hotel-bookpeople", "hotel-bookstay",
]


@dataclass
class Turn:
    dialogue_id: str
    turn_idx: int                 # index of this user turn within the dialogue (0-based)
    history: list                 # [(speaker, utterance), ...] up to and including this user turn
    gold: dict = field(default_factory=dict)  # slot -> list of acceptable values (absent = not set)

    @property
    def uid(self):
        return f"{self.dialogue_id}#{self.turn_idx}"

    @property
    def user_utt(self):
        return self.history[-1][1]


def load_hotel_turns(split="test"):
    d_dir = RAW if split == "test" else RAW / split
    dialogues = []
    for f in sorted(d_dir.glob("dialogues_*.json")):
        dialogues += json.load(open(f))
    hotel = [d for d in dialogues if d["services"] == ["hotel"]]
    turns = []
    for d in hotel:
        hist, k = [], 0
        for t in d["turns"]:
            hist.append((t["speaker"], t["utterance"]))
            if t["speaker"] != "USER":
                continue
            gold = {}
            for fr in t["frames"]:
                if fr["service"] == "hotel":
                    gold = {s: v for s, v in fr["state"]["slot_values"].items() if s in SLOTS}
            turns.append(Turn(d["dialogue_id"], k, list(hist), gold))
            k += 1
    return turns


def load_hotel_db():
    return json.load(open(RAW / "hotel_db.json"))


if __name__ == "__main__":
    for sp in ("test", "dev"):
        ts = load_hotel_turns(sp)
        print(sp, len({t.dialogue_id for t in ts}), "dialogues,", len(ts), "user turns")
