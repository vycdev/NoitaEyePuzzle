# W711 — Does the generator pause when a letter has only one choice? (Claude Opus agent, claude-opus-5-5, 09:49–11:40 UTC)

## Result
- **Tested:** every way of cutting the seeded deck (D9, or D with or without the singleton draw) into 27, 30 or 37
  runs of neighbouring cards, one run per letter, where each letter is spelled by the card a single shared
  Park–Miller cursor picks from its run (the previous card removed), the cursor resets per message, and it either
  **pauses** when only one card is left to choose or **advances every time**. Bodies from c1 (nothing excluded) or c3
  (5 excluded). 36 cells, all searched exactly to the end, none hit the node cap.
- **Result: no partition survives in any cell.** Under "pause" the exact search (6.4 million branch nodes in all,
  at most 998,022 in one cell against a 2,000,000 cap) finds every cut contradicted by about the 11th–18th symbol of
  the nine messages read side by side. Under "advance every time" no two neighbouring cards can even share a letter: the only
  cut that reproduces the messages is one card per pool (83 pools), on every deck, stop and frame (random relabellings
  of the messages give the same 83). A second, separately written search agrees on all 30 cells it was run on.
- **The method works:** on 18 planted English/Finnish encodings built from D/D9 and the same generator (with one-card
  letters and doubled letters, so pauses really happen) the planted partition always survives under its own law, and
  the other law rejects every plant it was run on; 720 tiny-deck brute-force comparisons agree exactly.
- **What it does not show:** pools that are not runs of neighbouring cards, wrapped runs, other samplers or
  exclusion rules, cursors that continue across messages, or any other use of the deck. No text was read because
  nothing survived to decode.

## Test as fixed before running
Written 09:55 UTC, before any search touched the eye data. Item: [W711, batch 38](IDEA_QUEUE.md#w711--does-the-generator-pause-when-a-letter-has-only-one-choice).
Tier 1 exact necessary-condition test over a declared family; no fitted key, no ranking, no gate credit.

**Inputs.** `data/derived/messages.json` (natural order E1 W1 E2 W2 E3 W3 E4 W4 E5), cross-checked cell by cell against
`data/derived/trigrams.csv`. c0 is the dealt card (checked against D[74:83] and `results/work/W671/deck.json`) and stays
outside the cipher state (W679: one common state per body). Decks and stops regenerated here and checked against
`results/work/W688/replay.json` (R rows): **D9** = identity after nine rounded swaps, cursor stop 1465118639; **D82** =
D after 82 swaps, stop 278659395; **D83** = the same D with the singleton draw consumed, stop 1914101305.
Generator: s <- 16807 s mod p, p = 2^31-1; draw R(n) = floor(((n-1)s + floor(p/2))/p) in 0..n-1.

**Family (universally quantified).** Cut the 83 slots of B (no wrap) into exactly A = 27, 30 or 37 nonempty contiguous
pools of arbitrary lengths, one pool per letter, letter naming arbitrary. Each panel resets one shared cursor to the stop
state. At each event the plaintext letter selects its pool; list = pool cards in slot order with the previous glyph
removed if it is in the pool (order preserved; empty = reject); emit list[R(n)]. Frames: **c1** = events c1.. with no
exclusion at c1 (c0 is not in the state); **c3** = events c3.. with previous glyph 5 (c1, c2 = 66, 5 taken as given).
Laws: **pause** = advance the cursor and draw only when n >= 2 (n = 1 emits the single card with no advance);
**always** = advance every event (R(1) = 0). Because the pools are a partition, the pool used at every event is the one
holding the observed card's slot, so a partition either reproduces every event or not; no plaintext is assumed.
Cells: 3 deck/stops x 2 frames x 3 alphabet sizes x 2 laws = 36.

**Method.** *Always*: the draw state at each event is fixed by its event index, so each interval [a,b] is admissible
iff every visit to a card inside it gives index-in-list = R(n) at that event's state; count partitions of 0..82 into
exactly A admissible intervals by boundary recursion (DP over right end and pool count). *Pause*: depth-first search.
Walk all nine panels in lockstep through events whose pools are already fixed (checking each), stop each panel at its
first event whose card has no pool, branch on every interval inside the free run around that slot that satisfies the
blocking event, propagate across all panels, prune when fixed pools plus one per remaining free run exceed A or the fixed
pools plus all free slots fall short of A. A leaf (all events walked) is a survivor class; count completions of the
unvisited free runs into the remaining pools exactly. Cap 2,000,000 branch nodes per cell; a capped cell is UNKNOWN.
Also run the always law through the same search as a cross-check of the DP.

**Independent replay.** A second implementation (separate file) with Schrage-method arithmetic for the generator,
explicit physical list building per event, and panel-sequential (not lockstep) branching must reproduce every cell's
survivor count (and for negatives reach zero with no cap). On small decks (8-12 cards, all partitions enumerated by
brute force) both search methods must equal the brute-force count on random and planted panels.

**Qualification on plants (before the eyes).** For each deck/stop and law, and for English (A-Z + space, A = 27) and
Finnish (A-Z ÅÄÖ + space, A = 30) prose from the uppercased Kalevala texts (`data/reference_texts/kalevala_english_pg5186.txt`,
`kalevala_finnish_pg7000.txt`, runs outside the alphabet collapsed to one space), draw a random contiguous partition in
which every letter that occurs in the plant gets at least two cards where possible (plus deliberate one- and two-card
pools so pauses actually occur), encode nine panels of the eye lengths from random text offsets with the frame's
conventions, and require: the planted partition is among the survivors under its own law in every plant; report the
survivor count (ideally 1); and under the other law report how many plants are rejected (power to tell the laws apart).
Also plant A = 37 (EN27 plus ten letters that never occur but still hold cards) in every deck/law. Seeds: Python
Random(711).

**Success / failure rule.** Zero survivors in a completed cell excludes that shared-cursor law for that deck/stop, frame
and A under every contiguous size allocation and every naming. A survivor passes only the necessary condition: decode the
eyes with it (pools named in slot order and by frequency rank against the language), read every output, and require
sustained English or Finnish plus exact independent forward re-encryption of all nine messages including framing for
any lead. Any cell hitting the cap is UNKNOWN. Not tested: non-contiguous pools, wrapped pools, other samplers, other
exclusion rules (e.g. excluding c0 at c1), per-panel continuing cursors.

**Changes made before the eyes were touched (recorded 10:05 UTC).** (1) The interval-branching search above, run on
the first English plant, hit the 2,000,000-node cap under both laws without finding the planted partition, so it failed
qualification. It was replaced by an equivalent exact search: walk the events in lockstep and branch only on whether
each event is a one-choice event (pause) or a draw, whenever the intervals still alive allow both; each branch keeps
only the intervals consistent with that outcome and its draw, and an interval DP over the alive intervals prunes any
branch that can no longer be cut into exactly A pools. The outcome of every event is a function of the partition, so
each partition is counted in exactly one leaf and the leaf DP counts add up to the exact total. The always law needs
no branching (one node, identical to the boundary recursion). Same cap, same success rule. (2) The plant generator gives
one card only to letters that are never doubled in the plant text (a one-card letter cannot follow itself).
(3) Recorded about 11:00 UTC, after the primary eye cells had started but before any independent eye replay: the
independent replay keeps the panel-sequential order on tiny decks, but on the eyes uses event-index order with the
panels reversed (panel-sequential is too slow at full size); both orders were checked against brute force.

## What was run
- `scripts/work/W711/w711lib.py`: decks, stops, data loading with the CSV cross-check, the always-law boundary recursion,
  forward encoder/decoder, and the first (interval-branching) search that failed qualification.
  `w711fast.py`: the exact outcome-branching search used for all reported cells (numpy alive-interval masks, bitset DP
  feasibility every branch and every six changed events, dictionary DP count at leaves, cap 2,000,000 nodes).
  `w711indep.py`: the independent implementation (Schrage arithmetic, remainder-comparison rounding, candidate lists
  built physically from the deck, set-based alive intervals with trail undo, dictionary count DP, its own data loader).
  `controls.py` (tiny brute force, plants, membership recheck), `plants.py`, `eyerun.py`, `alwayscount.py`
  (always-law pool counts plus 20 relabelled nulls per deck/frame, relabelling from `nullrun.py`), `summarize.py`.
- Checks before the eyes: D9/D/D83 decks and stops equal `results/work/W688/replay.json` and the W671 deck; 200,000
  random draws and steps agree between the two arithmetic implementations; the nine message rows equal
  `trigrams.csv` digit by digit; c0 = D[74:83] in order.
- Tiny decks (8–12 cards, 2–5 pools, 2–3 panels of 6–15 events, planted and random panels, with and without an
  initial excluded card): 240 cases x 2 laws = 480 comparisons of brute force over every partition vs the primary search
  vs the independent search (panel order) vs the boundary recursion (always law): 0 mismatches, 186 nonzero counts,
  every planted case found under its own law (160/160). A second 240 comparisons with the independent search in its
  eye order: 0 mismatches.
- Plants: 18 (EN27, FI30, EN37 x D9/D82/D83 x pause/always), eye lengths, both frames represented, 2–16 one-card
  pools and 2–10 two-card pools per plant, 25–91 one-choice events per plant. Then 36 eye cells with the primary
  search (4,226 s), and the independent search on all 18 always cells and the A = 27 and A = 30 pause cells.
- Time stops, disclosed: the plant run hit the 30-minute background limit after 16 of 18 rows; row 17 was rerun
  separately; row 18's own-law check comes from the membership recheck and its cross-law pause search was stopped
  for time (it is a power check only). The eye run started at 10:30 UTC with 13/18 plants complete and passing; all 18
  own-law checks passed in the end.

## Results

**Qualification (all before reading eye results).** The planted partition survived under its own law in 18/18 plants.
Pause-law plants: survivors 1 in seven plants, 4 and 29 in the other two (cuts differing only where nothing is
visited). Always-law plants: survivors 1–13,676 (the many are the ten never-used letters' cards and unvisited stretches
cut arbitrarily, all still containing the planted cut). Telling the laws apart: all 9 pause plants give 0 under the
always law, and all 8 always plants checked give 0 under the pause law, so a single one-card letter or doubled letter
is enough to separate them. The first, interval-branching search capped at 2,000,000 nodes on the first plant and was
replaced as described above.

**Eyes.** [Per-cell table](../../results/work/W711/eye_cells.json). Survivors = 0 in all 36 cells; no cell capped.

| law | A | branch nodes per cell (6 deck/stop x frame cells) | latest lockstep event reached |
|---|---|---|---|
| pause | 27 | 60,657 – 117,111 | c1 frame: event 11–12 (c12–c13); c3 frame: event 8–10 (c11–c13) |
| pause | 30 | 122,056 – 292,299 | c1: 11–13 (c12–c14); c3: 11–12 (c14–c15) |
| pause | 37 | 521,632 – 998,022 | c1: 13–16 (c14–c17); c3: 12–15 (c15–c18) |
| always | 27/30/37 | 1 (boundary recursion) | dead by about the same events; exact counts 0 |

"Latest lockstep event" is the furthest point any partial cut reached with all nine messages processed side by side
(feasibility is checked every six changed events, so this can overstate by under one row). Always law, exact pool
counts that work at all ([always_counts.json](../../results/work/W711/always_counts.json)): 83 only (one card per
letter), for all six deck/frame settings; the 120 relabelled nulls give 83 (one gives 82). So under that law no
interval of two or more neighbouring cards is consistent with the eye visits at all, eyes and nulls alike.

**Independent replay.** Separate code, different arithmetic and order: 0 survivors and no cap in all 18 always cells
and the A = 27 pause cells (6/6) and the A = 30 pause cells (6/6); 30 of 36 cells in all. Node counts differ (different branching order), totals agree.

No decoding was done: nothing survived, so there was nothing to read.

## Limits
- Closes only the stated family: contiguous non-wrapping pools in B = D9, D or D with the singleton draw consumed;
  one cursor per message reset to that stop; rounded draw R(n); previous-glyph removal; frames c1 (no exclusion) and
  c3 (exclude 5); A exactly 27, 30 or 37 (any letter may own any run; unused letters still need a card). It does not
  cover scattered (non-neighbouring) homophone pools, wrapped runs, floor or other samplers, cursors continuing across
  messages, excluding c0 at c1, the pools being taken in another deck's order, or plaintext feedback into the cursor.
- A = 37 pause cells were replayed by the primary search only (independent replay stopped for time); their primary
  searches were complete (max 998,022 nodes, cap 2,000,000).
- The plant cross-check of one always plant under the pause law was stopped for time (power check only).
- The relabelled nulls were run for the always law only; the pause-law depth on nulls was not measured, so the eye
  depths above are descriptive, not compared with chance.

## Next
- **Scattered** pools (any split of the deck into A sets, not runs) under the same shared cursor: first a cheap screen
  under the always law, counting which of the 3,403 card pairs can form a two-card letter consistent with all their
  visits (about 20 minutes); only if many pairs survive is a full CP/SAT search with draw-index counters for the pause
  law worth its 2–3 hours.
- Reuse `w711fast.py` for W704's private-cursor variant (each pool its own cursor): the same alive-interval DP decides
  it with no branching (about 30 minutes).

WORK_SUMMARY id=W711 verdict=NOTHING readable=no gate=none eye_data=yes minutes=111
