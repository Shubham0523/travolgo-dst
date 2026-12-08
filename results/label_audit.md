# Manual audit of 30 baseline errors (test split)

Sample: 30 slot errors drawn at random (seed 1) from the 114 errors that *first appear* on a turn
(carried-over copies excluded so one mistake is not counted many times). Each was judged by reading the
dialogue context. Script to regenerate the sample: see `src/analysis.py` / README.

| Verdict | Count | Share |
|---|---|---|
| Real tracker mistake | 10 | 33% |
| Gold label clearly wrong or late | 7 | 23% |
| Annotation convention the user's words do not determine | 13 | 43% |

**Real tracker mistakes (10):** typo "five starts"; "a star of 3"; "dont need free parking" (no apostrophe);
"doesn't have free parking" mapped to yes; "I don't have a preference" / "don't really have a price range"
not recognised as dontcare (x3); "looking for one with 0 stars" parsed as 1 person; user switched from
guesthouse to hotel but the old type was kept; implicit acceptance "that will be nice" of an offered hotel.

**Gold wrong (7):** "Area does not matter" labelled empty; "Can you book it for 3 people?" labelled empty;
"book 4 nights" labelled 3; user asks for free parking, parking labelled empty (x2); "pretty cheap room"
labelled type=hotel; hotel name labelled one turn after the user booked it.

**Conventions (13):** annotators copy attributes the *system* stated about a named hotel into the user state
(area/price of El Shaddai, Archway House: x4); generic "hotel" sometimes means type=hotel and sometimes
nothing (x5); a hotel name the system proposed counts once the user engages with it, even without
explicit acceptance (x2); "hotel called a and b guest house" -> type left empty; "just book me something"
-> pricerange=dontcare.

Takeaway: only about a third of measured baseline errors are clear model failures. JGA on MultiWOZ has a
noise ceiling well below 100%, and the highest-scoring system is partly the one that best imitates
annotator habits. This matters when reading LLM vs rules differences of a few points.
