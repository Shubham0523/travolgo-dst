## Error analysis: gemini_gemini-3.5-flash-lite_main

Slot errors that first appear on a turn: 155; errors carried over from the previous turn: 172

| Slot | missed | missed (gold not in user text) | extra | extra (ungrounded) | wrong value | total |
|---|---|---|---|---|---|---|
| hotel-area | 0 | 2 | 27 | 24 | 3 | 56 |
| hotel-pricerange | 1 | 4 | 0 | 14 | 3 | 22 |
| hotel-type | 8 | 5 | 60 | 16 | 7 | 96 |
| hotel-stars | 5 | 4 | 0 | 7 | 0 | 16 |
| hotel-parking | 6 | 1 | 5 | 4 | 0 | 16 |
| hotel-internet | 6 | 1 | 8 | 4 | 0 | 19 |
| hotel-name | 14 | 0 | 24 | 0 | 13 | 51 |
| hotel-bookday | 13 | 0 | 2 | 0 | 2 | 17 |
| hotel-bookpeople | 8 | 0 | 3 | 0 | 2 | 13 |
| hotel-bookstay | 17 | 0 | 2 | 0 | 2 | 21 |
| **all** | 78 | 17 | 131 | 69 | 32 | 327 |

Sampled examples (system turn / user turn / prediction vs gold):

- **hotel-type / extra** (60 errors)
  - `SNG0775.json#0` SYS: "" USER: "Do you know of any 3 star hotels to stay in?" → pred `hotel`, gold `∅`
  - `SNG0927.json#2` SYS: "The Lensfield has been booked according to your specifications. Your reference number is: OSP4TRB9 . Is there anything e" USER: "No, that's everything. Thank you so much for your help. Have a great day!" → pred `hotel`, gold `∅`
  - `PMUL1804.json#2` SYS: "Booking was successful. Reference number is : IV8NUJOU . anything else?" USER: "No, that should be it. Thanks so much." → pred `hotel`, gold `∅`
- **hotel-area / extra** (27 errors)
  - `SNG0898.json#2` SYS: "Unfortunately, I don't show any cheap hotels that have a 3-star rating. Can I look in a different price range or star ra" USER: "Can you see if there are any in the moderate range?" → pred `dontcare`, gold `∅`
  - `SNG02172.json#1` SYS: "There are two such hotels in the north area. The first is the ashley hotel and the second is the lovell lodge. Do you ha" USER: "I don't have a preference, actually. Which one do you recommend?" → pred `dontcare`, gold `∅`
  - `SNG01936.json#2` SYS: "Your booking was successful. The reference number is : BE1VD9EH ." USER: "Great, thank you so much." → pred `north`, gold `∅`
- **hotel-area / extra (ungrounded)** (24 errors)
  - `SNG0979.json#2` SYS: "I'm afraid we don't have any guesthouses in that price range, can I offer you something else instead?" USER: "Ok, well I guess a cheap one would work just as well. I need a place to stay. I would just still need free wifi." → pred `dontcare`, gold `∅`
  - `SNG0979.json#1` SYS: "I have about 5 different ones all spread out over town. Do you have a certain preference on the area to stay in?" USER: "Not really on the area. But I would like an expensive guesthouse." → pred `dontcare`, gold `∅`
  - `SNG0908.json#4` SYS: "Your booking at the Alexander for 2 nights was successful. Your reference number is X7VU6Y8Y . Is there anything else I " USER: "That will be all, thanks." → pred `dontcare`, gold `∅`
- **hotel-name / extra** (24 errors)
  - `SNG0897.json#4` SYS: "The phone number is 01223575314 and it is in the north area of town." USER: "Great! Thanks for all the info. I'm all set. Bye!" → pred `archway house`, gold `∅`
  - `SNG0779.json#3` SYS: "Of course! It's 01480446000. May I help with anything else?" USER: "No that's all I needed. Thank you!" → pred `huntingdon marriott`, gold `∅`
  - `PMUL3171.json#1` SYS: "express by holiday inn cambridge is on the east side and expensive." USER: "That sounds good, but can you tell me if it includes free wifi?" → pred `express by holiday inn cambridge`, gold `∅`
- **hotel-bookstay / missed** (17 errors)
  - `SNG0755.json#5` SYS: "Unfortunately that's the only hotel that suits your criteria." USER: "I will try and restate so you can look again, I need free wifi and parking, cheap place, type of room does not matter." → pred `∅`, gold `['3']`
  - `SNG01538.json#3` SYS: "Booking was not successful. Perhaps another day or shorter stay?" USER: "advice me please of a better duration" → pred `∅`, gold `['5']`
  - `SNG01957.json#5` SYS: "Yes, there i the worth house and also city centre north b and b. Would you like me to book you a room at either one?" USER: "Please book a guesthouse. Can i also get the star rating and the postcode?" → pred `∅`, gold `['1']`
- **hotel-type / extra (ungrounded)** (16 errors)
  - `SNG0898.json#3` SYS: "We have 3 moderately priced 3 star guesthouses." USER: "Great! Which of those three would you recommend?" → pred `guesthouse`, gold `∅`
  - `SNG1036.json#2` SYS: "The Cambridge Belfry is cheap and includes free parking and wifi. Would you like to book a room?" USER: "How many stars does it have? I'd like a cheap place in the west with 4 stars and free parking." → pred `hotel`, gold `∅`
  - `SNG01936.json#1` SYS: "I have found the guesthouse you were wanting. Would you like me to book this for you?" USER: "Yes, please book it for 1 person and for 5 nights starting Friday." → pred `guesthouse`, gold `∅`
- **hotel-name / missed** (14 errors)
  - `SNG0781.json#3` SYS: "You're very welcome. Can I find you a restaurant, or help in any other way today?" USER: "No, but thank you!" → pred `∅`, gold `['warkworth house']`
  - `SNG1036.json#3` SYS: "Yes, the Cambridge Belfry is a cheap 4 star hotel that includes free parking." USER: "Do they have internet there?" → pred `∅`, gold `['cambridge belfry']`
  - `SNG01936.json#0` SYS: "" USER: "I am looking for city centre north b and b" → pred `∅`, gold `['city centre north b and b']`
- **hotel-pricerange / extra (ungrounded)** (14 errors)
  - `SNG01551.json#7` SYS: "I'm sorry, Booking was unsuccessful. Would you like to try a shorter stay?" USER: "Yes, could you try for one night?" → pred `expensive`, gold `∅`
  - `SNG0768.json#3` SYS: "We have one 4 star hotel that is in the centre, University Arms Hotel, it has internet and parking and is expensive, wou" USER: "That will be fine. Can you book me a room for Saturday, please?" → pred `expensive`, gold `∅`
  - `SNG01551.json#8` SYS: "Very good, sir. That worked and I have a reference number for you: PU74EXCQ ." USER: "That's all I need. Thanks ever so much!" → pred `expensive`, gold `∅`

## Error analysis: ollama_qwen2.5-7b_main

Slot errors that first appear on a turn: 192; errors carried over from the previous turn: 299

| Slot | missed | missed (gold not in user text) | extra | extra (ungrounded) | wrong value | total |
|---|---|---|---|---|---|---|
| hotel-area | 16 | 9 | 15 | 42 | 7 | 89 |
| hotel-pricerange | 18 | 3 | 0 | 35 | 11 | 67 |
| hotel-type | 21 | 4 | 57 | 45 | 2 | 129 |
| hotel-stars | 20 | 6 | 5 | 16 | 4 | 51 |
| hotel-parking | 2 | 0 | 5 | 29 | 0 | 36 |
| hotel-internet | 0 | 0 | 9 | 19 | 0 | 28 |
| hotel-name | 7 | 0 | 35 | 0 | 17 | 59 |
| hotel-bookday | 7 | 0 | 2 | 0 | 6 | 15 |
| hotel-bookpeople | 0 | 0 | 3 | 0 | 3 | 6 |
| hotel-bookstay | 6 | 0 | 2 | 0 | 3 | 11 |
| **all** | 97 | 22 | 133 | 186 | 53 | 491 |

Sampled examples (system turn / user turn / prediction vs gold):

- **hotel-type / extra** (57 errors)
  - `SNG0775.json#1` SYS: "Yes, there are 6 I can recommend to you. Do you have other specifications, or shall I select one for you?" USER: "I would like for the hotel to be located in the south and include free wifi." → pred `hotel`, gold `∅`
  - `SNG01538.json#3` SYS: "Booking was not successful. Perhaps another day or shorter stay?" USER: "advice me please of a better duration" → pred `hotel`, gold `∅`
  - `SNG01797.json#3` SYS: "For how many guests please, sir?" USER: "one guest for three nights" → pred `hotel`, gold `∅`
- **hotel-type / extra (ungrounded)** (45 errors)
  - `SNG0867.json#4` SYS: "You are very welcome! Is there anything else I can assist you with?" USER: "That is all! Thanks!" → pred `guesthouse`, gold `∅`
  - `SNG01353.json#3` SYS: "How about a and b guest house?" USER: "that will be nice. get me the reference numbers" → pred `guesthouse`, gold `∅`
  - `SNG0781.json#2` SYS: "Warkworth House falls in the moderate price range. Would you like me to book a room for you?" USER: "No, that's all the information I'll need for now. Thanks so much!" → pred `guesthouse`, gold `∅`
- **hotel-area / extra (ungrounded)** (42 errors)
  - `SNG0979.json#1` SYS: "I have about 5 different ones all spread out over town. Do you have a certain preference on the area to stay in?" USER: "Not really on the area. But I would like an expensive guesthouse." → pred `dontcare`, gold `∅`
  - `SNG0983.json#0` SYS: "" USER: "Can you help me find a hotel called Alpha-Milton Guest House?" → pred `south`, gold `∅`
  - `PMUL4044.json#2` SYS: "Done. The reference number is : FFE8ZDNV" USER: "Thanks for the help." → pred `north`, gold `∅`
- **hotel-pricerange / extra (ungrounded)** (35 errors)
  - `SNG01551.json#5` SYS: "I'm sorry for the confusion. There are two expensive hotels with 3 stars and parking. Do you prefer the centre or the so" USER: "The centre will be fine. Thank you." → pred `expensive`, gold `∅`
  - `SNG0768.json#7` SYS: "No, I'm sorry. I am searching for a 4 star hotel in the centre for 2 nights on Saturday. Is that correct?" USER: "I need the hotel for 3 nights starting on Saturday please." → pred `expensive`, gold `∅`
  - `SNG01551.json#8` SYS: "Very good, sir. That worked and I have a reference number for you: PU74EXCQ ." USER: "That's all I need. Thanks ever so much!" → pred `expensive`, gold `∅`
- **hotel-name / extra** (35 errors)
  - `SNG0897.json#4` SYS: "The phone number is 01223575314 and it is in the north area of town." USER: "Great! Thanks for all the info. I'm all set. Bye!" → pred `archway house`, gold `∅`
  - `SNG0768.json#7` SYS: "No, I'm sorry. I am searching for a 4 star hotel in the centre for 2 nights on Saturday. Is that correct?" USER: "I need the hotel for 3 nights starting on Saturday please." → pred `university arms hotel`, gold `∅`
  - `SNG01767.json#3` SYS: "Okay, how about the Acorn Guest House?" USER: "Do they have internet and what's the price range?" → pred `acorn guesthouse`, gold `∅`
- **hotel-parking / extra (ungrounded)** (29 errors)
  - `SNG0799.json#5` SYS: "Their phone number is 01223327978, would you like help booking a room?" USER: "That's not needed. Thank you!" → pred `yes`, gold `∅`
  - `SNG02172.json#4` SYS: "That hotel is located at 74 chesterton road." USER: "Ok thank you that is all I needed today." → pred `yes`, gold `∅`
  - `SNG0768.json#8` SYS: "Would you like to change the number of days you are staying. I was unable to find anything." USER: "No, please continue the search." → pred `yes`, gold `∅`
- **hotel-type / missed** (21 errors)
  - `SNG0994.json#2` SYS: "Do you have a preference for a hotel versus a guesthouse?" USER: "No, either will work just fine." → pred `∅`, gold `['dontcare']`
  - `SNG01784.json#4` SYS: "yes, that booking was successful for Wednesday. The reference number is J4Q4W07K . Anything else you need?" USER: "That's all, thanks." → pred `∅`, gold `['hotel']`
  - `PMUL2756.json#0` SYS: "" USER: "Hello, can you help me with some information on a particular hotel?" → pred `∅`, gold `['hotel']`
- **hotel-stars / missed** (20 errors)
  - `SNG01957.json#2` SYS: "I think the Worth House is your best bet!" USER: "alright. book that one for me" → pred `∅`, gold `['dontcare']`
  - `SNG1004.json#5` SYS: "I was able to get you 1 night at the Acorn Ref# E45FQB5O . Can I help you with anything else today?" USER: "That shall be all! Thank you!" → pred `∅`, gold `['4']`
  - `SNG0799.json#3` SYS: "There are 9 locations that meet your requirements. Is there a particular star rating you'd prefer?" USER: "No not in particular." → pred `∅`, gold `['dontcare']`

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
