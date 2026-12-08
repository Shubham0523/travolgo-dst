## Error analysis: rules

Slot errors that first appear on a turn: 114; errors carried over from the previous turn: 245

| Slot | missed | missed (gold not in user text) | extra | extra (ungrounded) | wrong value | total |
|---|---|---|---|---|---|---|
| hotel-area | 15 | 21 | 19 | 1 | 0 | 56 |
| hotel-pricerange | 15 | 10 | 0 | 0 | 0 | 25 |
| hotel-type | 57 | 5 | 31 | 0 | 14 | 107 |
| hotel-stars | 21 | 12 | 0 | 4 | 1 | 38 |
| hotel-parking | 0 | 3 | 5 | 0 | 14 | 22 |
| hotel-internet | 0 | 3 | 10 | 0 | 0 | 13 |
| hotel-name | 33 | 0 | 26 | 0 | 7 | 66 |
| hotel-bookday | 0 | 0 | 2 | 0 | 4 | 6 |
| hotel-bookpeople | 7 | 3 | 6 | 0 | 5 | 21 |
| hotel-bookstay | 0 | 0 | 2 | 0 | 3 | 5 |
| **all** | 148 | 57 | 101 | 5 | 48 | 359 |

Sampled examples (system turn / user turn / prediction vs gold):

- **hotel-type / missed** (57 errors)
  - `SNG01784.json#3` SYS: "I'm sorry but the booking was unsuccessful. Would you like to book starting another day? Or perhaps a shorter stay?" USER: "Can we try for it for wednesday instead?" → pred `∅`, gold `['hotel']`
  - `PMUL3171.json#2` SYS: "Yes it does would you like me to book that for you?" USER: "Yes for 1 person, staring Monday starting 2 days." → pred `∅`, gold `['hotel']`
  - `SNG0775.json#2` SYS: "I have two different choices. One is rather expensive and the other more moderately priced. Do you prefer one over the o" USER: "Either is fine. Can you see if one of them might have a room on Wednesday for 3 people and 3 nights?" → pred `∅`, gold `['hotel']`
- **hotel-name / missed** (33 errors)
  - `SNG1036.json#3` SYS: "Yes, the Cambridge Belfry is a cheap 4 star hotel that includes free parking." USER: "Do they have internet there?" → pred `∅`, gold `['cambridge belfry']`
  - `SNG02172.json#1` SYS: "There are two such hotels in the north area. The first is the ashley hotel and the second is the lovell lodge. Do you ha" USER: "I don't have a preference, actually. Which one do you recommend?" → pred `∅`, gold `['dontcare']`
  - `SNG0954.json#5` SYS: "Yes, there are 6 places that will meet your needs. I suggest the Kirkwood House. Would you like any more information abo" USER: "Just the postcode please." → pred `∅`, gold `['kirkwood house']`
- **hotel-type / extra** (31 errors)
  - `SNG0803.json#1` SYS: "The Alpha-Milton Guest House is a moderately priced 3 star guesthouse on the north end. The address is 63 milton road, p" USER: "Thank you very much for your help, goodbye." → pred `guesthouse`, gold `∅`
  - `SNG0832.json#4` SYS: "El Shaddai is a guesthouse, not a hotel." USER: "Are there any hotels that are cheap in the centre of town that include free parking with 0 stars?" → pred `guesthouse`, gold `∅`
  - `SNG0832.json#3` SYS: "Sure, the postcode is cb11eg. Is there anything else I can help you with?" USER: "I just want to confirm that it is actually a hotel, as opposed to a guesthouse?" → pred `guesthouse`, gold `∅`
- **hotel-name / extra** (26 errors)
  - `SNG0779.json#3` SYS: "Of course! It's 01480446000. May I help with anything else?" USER: "No that's all I needed. Thank you!" → pred `huntingdon marriott hotel`, gold `∅`
  - `SNG01957.json#6` SYS: "I have booked you at worth house. It is a 4 star accommodation, and the postcode is cb41da. Do you have any further ques" USER: "No, that will be all. Thank you for your assistance." → pred `worth house`, gold `∅`
  - `SNG0772.json#3` SYS: "We have 3 that match your criteria but Hamilton Lodge is very popular. Would you like to try there?" USER: "No, I'm not ready to book just yet. Thank you!" → pred `hamilton lodge`, gold `∅`
- **hotel-stars / missed** (21 errors)
  - `SNG0867.json#2` SYS: "Sure. I found 2 guesthouses. One with 4 stars and one with 0 stars. Do you have a preference?" USER: "No, I don't have a preference. Do those places have wi-fi?" → pred `∅`, gold `['dontcare']`
  - `SNG0799.json#3` SYS: "There are 9 locations that meet your requirements. Is there a particular star rating you'd prefer?" USER: "No not in particular." → pred `∅`, gold `['dontcare']`
  - `SNG1048.json#2` SYS: "Sorry, there are no guesthouse type expensive places with free parking. Perhaps you'd prefer a different type or price r" USER: "Cheap would be fine as well." → pred `∅`, gold `['dontcare']`
- **hotel-area / missed (gold not in user text)** (21 errors)
  - `SNG1012.json#1` SYS: "We have four such guesthouses. Do you have a preferred location?" USER: "No, I don't. I want one that includes free wifi." → pred `∅`, gold `['dontcare']`
  - `SNG01784.json#1` SYS: "I have three hotels. Two in the north and one in the centre. Do you have a preference?" USER: "No, but should come with free parking." → pred `∅`, gold `['dontcare']`
  - `SNG0755.json#4` SYS: "Unfortunately, that day doesn't work. Can we try booking another day or a shorter stay, perhaps?" USER: "Is there another hotel that matches that criteria?" → pred `∅`, gold `['west']`
- **hotel-area / extra** (19 errors)
  - `SNG0898.json#4` SYS: "Which are would you like to stay in?" USER: "Please just pick the best one and book it for Thursday." → pred `dontcare`, gold `∅`
  - `SNG0830.json#3` SYS: "How about the Acorn Guest House?" USER: "That sounds great! I need a reservation just for me for 5 nights starting on Thursday." → pred `dontcare`, gold `∅`
  - `SNG0830.json#2` SYS: "You're in luck, there are a great number of guesthouses that might work. Did you have an area in mind?" USER: "I don't care about the area. Which one do you suggest?" → pred `dontcare`, gold `∅`
- **hotel-area / missed** (15 errors)
  - `SNG0933.json#3` SYS: "How many people will be in your party and how long would you like to stay?" USER: "There are 3 of us and we'll be arriving on Saturday." → pred `∅`, gold `['dontcare']`
  - `SNG0933.json#6` SYS: "Sure, you're booked for one night. The reference number is AJUGHITG . May I help with anything else?" USER: "No. That'll be all, thanks. Bye!" → pred `∅`, gold `['dontcare']`
  - `SNG01353.json#6` SYS: "I can try for the Acorn Guest House, if you'd like. They're on Chesterton Road." USER: "Sounds good. Can you try and book that one please." → pred `∅`, gold `['dontcare']`
