# Step 2283 — rows for lane 1 to fold

**Five-line summary for the top of `notes/IDEAS.md` (two sentences as instructed, plain English).**
I read seven documents to see what real message systems put at the end of a message outside the
American and Japanese services: the 1943 combined British–American radiotelegraph procedure, a 1945
War Department publication list, a British wartime intercept instruction, a Canadian Army signalling
pamphlet, the Royal Air Force's 1939 signal manual, the French Army's 1925 course in cryptography and an
Italian 1928 cryptology text. The combined procedure ends a message with a repeat of the time and an end
signal and keeps the group count in the heading, the Royal Air Force puts the time of origin at the end
and counts it as the last group while adding a time of receipt that it never counts, the Italian
practice ends with the group count itself, the French close carries only the time and date, and every
procedure declares which fields its count covers, so the "declared subset" rule of I2280-7 holds but a
declared subset may include a clear field standing outside the cipher.

## New Tier 1 row

| ID | Hypothesis | Expected observation | Test | Result | One numerical line |
|---|---|---|---|---|---|
| I2283-1 | A checked field can contain a clear external (the RAF counts the clear time of origin as the last group), so "what the check covers" is a declared list that may include an external; a constant head run therefore cannot be a surviving count over nine differing bodies, because a count is a function of its list. | The head run contains no field that would have to differ between bodies of different length, and its length matches no natural count field in the five notations read here. | One naming-free pass over the published head positions: positions and lengths only, ~20 min, unrun. | not run | extends I2280-7; no Eye parameter used |

## Note on I2280-7

I2280-7 is accepted; this step **adds** one sentence to it (a declared subset may contain a clear
external field, so "the check covers the ciphertext" is a special case) and records one **scope limit**
(the RAF treats the count's preface as changeable in transit while the combined procedure forbids
altering it, so a missing or altered count is weaker evidence than 2280 assumed). The scope limit is
not an idea.

## Struck by this step (no credit)

- "No British procedure with a closing check exists in the open corpus" (2280's dated negative) is now
  narrower: a British **procedure** with a closing *field* exists and was read (AP 1713, June 1939), and
  its closing field is the time of origin, counted as the last group; what remains unfound is a War
  Office pamphlet copy, and that is a library-access negative, not a corpus negative.
