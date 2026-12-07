# Step 2283 — rows for lane 1 to fold

**Two-sentence summary for the top of `notes/IDEAS.md` (plain English).**
I read ten documents to see what real message systems put at the end of a message outside the American
and Japanese services: the 1943 combined British–American radiotelegraph procedure, a 1945 War
Department publication list, a British wartime intercept instruction, a Canadian Army signalling
pamphlet, the Royal Air Force's 1939 signal manual, the French Army's 1925 cryptography course, an
Italian 1928 cryptology text, the French Army's 1935 signal manual for regimental signallers, the
Italian official print of the 1927 Washington radio regulations and a 1944 combined operating-signals
extract. The combined procedure ends with a repeat of the time and an end signal and keeps the group
count in the heading, the RAF puts the time of origin at the end and counts it as the last group while
adding an uncounted time of receipt, the French field service puts its word count in the preamble,
counts the text only, and checks it by having the receiver count again and read it back, the French
*radio* preamble carries neither count nor time and closes with a bare `BR`, the international
regulation ends with an end signal, the sender's own call sign and K and cuts cipher texts into
twenty-group sections with a query at each boundary, the Italian mark sits at the tail as a group count,
and every procedure that has a count declares which fields it covers.

## New Tier 1 row

| ID | Hypothesis | Expected observation | Test | Result | One numerical line |
|---|---|---|---|---|---|
| I2283-1 | A checked field can contain a clear external (the RAF counts the clear time of origin as the last group), so "what the check covers" is a declared list that may include an external; a constant head run therefore cannot be a surviving count over nine differing bodies, because a count is a function of its list. | The head run contains no field that would have to differ between bodies of different length, and its length matches no natural count field in the notations read here. | One naming-free pass over the published head positions: positions and lengths only, ~20 min, unrun. | not run | extends I2280-7; no Eye parameter used |

No new idea came out of session 2; three candidates collapsed into existing rows (I2277-4, I2278-7) or
into vocabulary. The reasons are in `notes/gather/GATHER_2283.md` under Ideas.

## What this step adds to I2280-7 (accepted) and to I2283-1 (accepted, unrun)

- **Amendment to I2280-7:** a declared subset may *include* a clear external field (RAF counts the time
  of origin as the last group; the combined procedure counts only the text between BT and BT).
- **Second amendment:** a count may be **self-referential** — a French sender's own group count printed
  in the body is counted with the text (F2283-37). So a declared subset can contain the declaration.
- **Sharpening of I2283-1:** the count can sit at the **head**, in the preamble (French field service,
  F2283-36), and can be checked by **read-back** rather than arithmetic (F2283-40). I2283-1's test is
  unchanged and still unrun.

## Corrections for lane 1 to record (not ideas)

- 2280's sentence "a terminal check is an external, outside the ciphertext by definition" is too strong
  as a general rule. The French field service computes a count over the text, carries it in the preamble
  inside the transmission, and has the receiver verify it by read-back. The narrow true statement is that
  the US and RAF checks are terminal and external; position and externality vary by procedure.
- 2280's "CCS-6" citation names nothing in the combined series; the series is CCBP-1…8/10 and CCBP-6 is
  an abridged visual-signalling pamphlet (confirmed in session 1, F2283-1).

## Struck by this step (no credit)

- "No British procedure with a closing field exists in the open corpus" (2280's dated negative) is
  narrower now: AP 1713 (June 1939) is a British procedure with a closing field, the time of origin,
  counted as the last group. What remains unfound is a War Office pamphlet copy — a library-access
  negative, not a corpus negative.
- "Only the US and Japanese services put a check at the tail" is not a usable claim: the Italian tail
  carries the group count (F2283-30 series) and the international tail carries the sender's call sign
  (F2283-41). Position is procedure-specific.
