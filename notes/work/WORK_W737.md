# W737 — Can a shared draw select from scattered letter pools? (Claude Opus agent, claude-opus-5-5, 12:00–12:28 UTC)

## Result
- **Tested:** every way to split the 83 cards of the seeded deck (D9, or D at either stop) into 27, 30 or 37 letter
  pools of any membership (not just runs of neighbours), where one shared Park–Miller cursor, reset each message and
  stepping h = 1..83 times per symbol, picks the card from the letter's pool (previous card removed). 1,494 cells.
- **Result: excluded in every cell, for every order of cards inside the pools.** In no setting can more than four
  cards share a pool with anything; a 27–37-letter split needs at least 46 cards' worth of sharing, and the best any
  setting allows is 2. Even the crudest per-card test allows at most 15. A separately written checker agrees on all
  498 settings; 36 full-size English/Finnish plants and 600 tiny exhaustive cases pass.
- **Why:** with the rounding draw, a card's place in its pool pins the generator value to a narrow band at every
  visit where its predecessor is not in the same pool; on the eyes each card's visits are spread across the whole range, exactly like randomly relabelled symbols.
- **Does not show:** anything about the pause law, floor sampling, cursors that continue across messages, or pools
  that change over time. No text was read because nothing survived.

## Test as fixed before running
Written 12:05 UTC, before any code touched the eye data. Item: [W737, batch 41](IDEA_QUEUE.md#w737--can-a-shared-draw-select-from-scattered-letter-pools)
(renumbered second-batch W729). Tier 1 exact necessary-condition test over a declared family; no fitted key, no
ranking, no plaintext assumed, no gate credit. Generalizes W711 (contiguous pools, NOTHING) to arbitrary scattered pools.

**Inputs.** `data/derived/messages.json` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order, cross-checked digit by digit against
`data/derived/trigrams.csv`; c0 = D[74:83] kept outside the state (W679: one common start per body, cursor reset per
panel). Decks/stops regenerated and checked against `results/work/W688/replay.json` and `results/work/W671/deck.json`
(W711's `decks()`): **D9** (identity after nine rounded swaps, stop 1465118639), **D82** (D, stop 278659395), **D83**
(D, singleton draw consumed, stop 1914101305). Generator s <- 16807 s mod p, p = 2^31-1; R(n) = floor(((n-1)s + floor(p/2))/p).

**Family (universally quantified).** Split the 83 slots of B into exactly A = 27, 30 or 37 nonempty, pairwise disjoint
pools of ANY membership and sizes (not necessarily neighbouring), one pool per letter, letter naming arbitrary; within a
pool the cards are listed in B (slot) order. Each panel resets the cursor to the stop state. Payload event t (zero-based)
selects with state s_t = G^(h t + 1) S0: the cursor advances once, selects, then discards h-1 further steps (stride
h = 1..83; h = 1 is W711's always-advance law). The letter's pool minus the previous glyph (if it is in the pool) is
the list; emit list[R(n, s_t)], n = list length (n = 1 gives R = 0; the cursor still advances). Frames: **c1** (events c1..,
nothing excluded at c1) and **c3** (events c3.., previous glyph 5; c1,c2 = 66,5 taken as given). Since pools are
disjoint, the previous glyph is in the current pool exactly when the previous letter equals the current one. Settings:
3 deck/stops x 2 frames x 83 strides = 498; with A = 27/30/37, 1,494 cells. Pool sizes m = 2..57 (57 = 83-27+1).

**Per-visit law.** For a card x at full ordinal o (0-based) in a pool of size m, a visit at time t with predecessor y
requires o = R(m, s_t) if y is not in the pool, and o = R(m-1, s_t) + [y precedes x in pool order] if it is (same state
for both alternatives).

**Method (primary).** For every setting:
1. *Relaxed order (any fixed order inside each pool).* For each card x, size m and ordinal o, collect the visits that
   break o = R(m); their predecessors are forced into the pool (forced set F). Kill (x, m, o) if a visit allows no
   option (no predecessor, or o not in {R(m-1), R(m-1)+1}), if |F| > m-1, if one forced predecessor needs both
   directions, if more forced predecessors need ord > o than m-1-o ordinals (or ord < o than o ordinals), or if a forced
   predecessor has no live ordinal at size m in the needed direction. Then per size m require a matching of distinct
   live cards to all m ordinals conditional on each live (x, o) with its forced set placed in range (two matchings,
   Mendelsohn-Dulmage); kill sizes with fewer than m live cards. Iterate to a fixpoint. Cards with no live size >= 2
   are forced singletons. Savings bound: a partition into A pools needs sum over pools of (size-1) = 83-A, and that sum
   equals sum over cards of (1 - 1/size); bound it by sum over cards of max over live sizes of (1 - 1/m). A bound below
   83-A excludes the cell for EVERY pool order.
2. *B order.* Same, with direction fixed by slots (o = R(m-1) + [slot y < slot x]), at most o forced members below x
   and m-1-o above, and gap capacity (slot x >= o, 82 - slot x >= m-1-o).
3. *Undecided cells only:* enumerate B-ordered pools per size by branching over increasing members with gap capacities
   and forced members, replaying every visit of every member exactly at each leaf; then count exact covers into
   exactly A pools (unlisted cards singletons; a singleton is always consistent). Cap 2,000,000 branches per setting
   (all sizes) and 20 CPU minutes per traversal; capped = UNKNOWN. h = 1 first.

**Independent check.** A separately written checker (Schrage arithmetic, physical list building with the predecessor
actually deleted, no shared code) recomputes, for every setting, card and size, which (x, m, o) survive the relaxed and
B-order card tests and the forced-singleton count / savings bound; every negative must agree. Any surviving pool is
re-verified by direct physical encoding of all nine panels.

**Controls before the eyes (Python Random(737)).** (a) Tiny exhaustive: decks of 7-9 cards, all set partitions, panels
planted from a random scattered partition (with doubled letters, deletions above and below the output, strides 1-4) and
random panels; the per-partition direct encoding result must equal the method's count for every pool number, and every
valid partition's pools must survive the card tests. (b) Full-size plants: English (EN27 = A-Z, space) and Finnish (FI30 =
A-Z, ÅÄÖ, space) Kalevala text (NFC uppercase, non-letters collapsed to one space), nine panels of the eye lengths,
random scattered pools in B order (frequent letters larger, doubled letters >= 2 cards), each deck/stop and frame,
strides 1 and >1; also A = 37 (EN27 plus ten unused letters). Require: the planted partition replays exactly, every
planted (x, m, o) survives both card tests, every planted pool is found by the pool search and the planted partition is
counted. Report spurious survivors (power).

**Success / failure rule.** Zero partitions in a completed cell excludes that cell (deck/stop, frame, h, A) for every
membership, size allocation and naming. If the relaxed-order bound already excludes it, it fails for every pool order;
otherwise the exclusion requires B order and is stated so. A surviving partition only passes the necessary condition:
decode only what it forces (pools named by nothing; report the forced letter-identity pattern), read it, and check exact
re-encryption of all nine panels including framing. Caps and implementation disagreements are UNKNOWN. Not covered: the
pause law (no implication for singleton pauses), other samplers (floor), cursors continuing across panels, exclusion of
c0 at c1, pool orders other than B order (except where the relaxed bound decides), strides > 83 or variable strides.

**Changes made before the eyes were touched (recorded 12:17 UTC).** (1) The first pool search (members branched in slot
order, replay only at leaves) did not finish the first full-size plant in two minutes; it was replaced by the same
exact search plus an exact replay of every already-decided visit at each branch and a latest-slot-per-rank chain
bound; tiny controls were rerun on it. (2) On plants the exact-cover count is capped at 300,000 steps: the rounding
draw ties a card's ordinal to a band of generator values, so cards with compatible bands combine into thousands of
spurious pools and the count explodes. The planted partition is counted by construction once each planted pool is in
the enumerated list, which is what qualification checks. (3) The independent checker covers the local card test,
forced-member support and the per-size card count, not the matching; its live set must contain the primary's and must
reach the same exclusion on its own. (4) Plant cross-check tolerance for printed savings is 1e-3 (three rows first
differed only in the fourth decimal of a rounded value). (5) Tiny decks are 6–9 cards (the text above said 7–9).

## What was run
Scripts in `scripts/work/W737/` (they import W711's `w711lib.py` for decks, data loading and event lists):
`w737lib.py` (primary: card tests, fixpoint with forced-member support and conditional matchings, savings bound,
B-ordered pool search with exact replay, exact-cover counter, forward encoder), `w737indep.py` (independent checker:
own loaders, Schrage arithmetic, remainder-comparison rounding, physical lists with the predecessor inserted and
deleted), `tiny.py`, `plants737.py`, `crosscheck.py`, `eyerun737.py`, `compare_indep.py`, `nulls737.py`.
Regenerate inside `scripts/work/W737/` (outputs go to the current folder): `python tiny.py 600`, `python plants737.py`, `python crosscheck.py 4` and `python crosscheck.py 20 1`,
`python eyerun737.py 1 1 eye_h1.jsonl`, `python eyerun737.py 2 83 eye_h2_83.jsonl`,
`python w737indep.py <D9|D82|D83> <c1|c3> 1 83 ind_<deck>_<frame>.json` (six runs), `python compare_indep.py`,
`python nulls737.py 20`. Python 3.12 standard library only; seeds Random(737), Random(7370), Random(7371).

- **Checks before the eyes:** decks/stops equal W688's replay and the W671 deck; message rows equal `trigrams.csv`
  digit by digit; c0 = D[74:83]; c1,c2 = 66,5 in all nine panels (c3 frame).
- **Tiny exhaustive controls (final code):** 600 cases, decks of 6–9 cards, 2–3 panels of 5–14 events, strides 1–4,
  324 with an initial excluded card; half planted from a random scattered partition (30% doubled letters, so the
  previous card is deleted from the same pool above and below the output), half random panels. Every set partition
  (4,071,385 in all) checked by direct physical encoding; the per-pool-count totals equal the primary's B-ordered pool
  search plus exact-cover count in 600/600 cases (468 with valid partitions of fewer than N pools; 300/300 plants
  valid), and every pool of every valid partition survives both card tests.
- **Full-size plants (36):** EN27 (A = 27), FI30 (A = 30) and EN37 (A = 37, ten unused letters holding one card
  each) x D9/D82/D83 x c1/c3 x {h = 1, one random h in 2..83} (19 distinct strides), nine panels of the eye lengths,
  14–20 planted multi-card pools (largest 12 cards), 10–58 doubled-letter events per plant, at least 4 deletions below
  and 3 above the emitted card in every plant, 1–14 never-emitted cards.
- **Cross-check on plants (24):** primary and independent local (x, m, o) counts identical in 24/24 plants for both the
  relaxed and the B-order test (relaxed 2,834–23,695 and B-order 1,355 or more live entries per plant); independent live cards contain the primary's and its
  savings bound is never below the primary's.
- **Eyes:** all 498 settings (3 deck/stops x 2 frames x h = 1..83), h = 1 first (12:18 UTC), then h = 2..83; each
  setting 0.06–0.2 s. Independent checker on all 498 settings. Descriptive nulls: 20 random relabellings of the 83
  symbols (66, 5 and c0 kept, so openings, splits, rejoins and no-doubles stay) x 6 deck/frame settings at h = 1.

## Results

**Qualification (all before the eyes).** Tiny exhaustive controls: 0 mismatches (see above). Plants: in 36/36 the
planted partition replays exactly, every planted (card, size, ordinal) survives both the relaxed and the B-order card
tests, every planted pool is found by the pool search (none capped; at most 807,375 branches), so the planted
partition is among the counted covers. The savings bound never wrongly excludes a plant: relaxed bound 59.08–64.79
against the 56/53/46 needed (smallest margins: English 3.99, Finnish 7.11, EN37 13.06). Power is limited: plants admit
8,356–553,180 consistent pools (the rounding draw puts a card at ordinal o of an m-card pool only when s/p lies within
1/(2(m-1)) of o/(m-1), so cards whose visits sit in compatible bands combine freely), so even a surviving eye
partition would not have been unique.

**Eyes.** [Per-setting table](../../results/work/W737/eye_cells.json). All 1,494 cells excluded, for every pool order
(relaxed test), no cap, no enumeration needed:

| quantity over the 498 settings (3 deck/stops x 2 frames x h = 1..83) | relaxed (any order) | B order |
|---|---|---|
| cards that can sit in any pool of 2+ cards after propagation/matching | 0 (432 settings), 2 (44), 3 (16), 4 (6) | 0 (436), 2 (43), 3 (13), 4 (6) |
| largest live pool size | 2 | 2 |
| forced singletons | 79–83 | 79–83 |
| savings bound after propagation (need 56/53/46) | 0–2.0 | 0–2.0 |
| savings bound from the local test alone (no propagation, no matching) | at most 15.02 | at most 7.83 |
| live (card, size, ordinal) entries from the local test alone | at most 127 | at most 59 |

So a partition of the deck into 27, 30 or 37 scattered pools would need at least 46 cards' worth of sharing, and in no
setting can more than four cards share a pool with anything (only two-card pools; slot 80, card 27, with just two distinct
visits, is one of them in 54 of the 66 settings that keep any; the others have 5–14 distinct visits). Even the bare local test, before any propagation, leaves at most 15 cards'
worth. At h = 1 for D82/c1, for example, each card's 2–19 distinct visits have generator values spread over a median
79% of the range and no card has all its visits on one side of p/2, while a two-card pool needs exactly that apart
from visits its one partner deleted. Exact state-level reasons per setting are the live lists in the table file.

**Independent replay.** [Comparison](../../results/work/W737/independent.json): 498/498 settings agree. The
independent local test (physical lists, Schrage arithmetic) finds exactly the primary's live (card, size, ordinal)
entries and live-card counts in every setting for both the relaxed and B-order tests; its own forced-member
propagation (no matching) leaves at most 5 cards and a savings bound of at most 3.0, and its local-only bound is at
most 15.02, so it reaches the exclusion of all 1,494 cells on its own.

**Descriptive null.** The 120 relabelled nulls behave the same: savings bound 0–1.5, 0–3 live cards (eyes at h = 1:
0–1.5, 0–3). The eyes are indistinguishable from symbols with no tie to the generator; descriptive only.

**E1/W1 rejoin and common start.** The family resets one cursor per panel (W679's common start) and indexes the draw by
payload time, so a shared plaintext would make E1/W1 rejoin naturally; the rejoin was not needed as a constraint,
since every cell already dies at the card level. No text was decoded: nothing survived, so nothing is forced.

## Limits
- Closes only the stated family: one always-advancing Park–Miller cursor per panel reset to the D9, D82 or D83 stop,
  fixed stride h = 1..83 (select on the first step), rounded draw R(n), previous glyph removed if in the pool, pools
  disjoint and of any membership, frames c1 (no exclusion) and c3 (exclude 5), A = 27/30/37. Under the relaxed test
  the pool order is arbitrary (any fixed order per pool), so the result does not depend on B order.
- Not covered: the pause law (skipping the draw when one card is left — no implication for singleton pauses), floor
  or other samplers, strides above 83 or varying strides, cursors continuing across panels, excluding c0 at c1, pools
  that change over time or overlap, deletion of more than the previous glyph.
- The pool search and exact-cover stage were exercised only on tiny controls and plants (eyes never reached them);
  plant cover counts were capped (300,000 steps), and plant power is weak (thousands of spurious pools), which does
  not affect the exclusions.
- The independent checker does not repeat the matching step; it reproduces the local test exactly and reaches the
  exclusion on its own without the matching.
- Nulls are descriptive only (h = 1).

## Next
- The same card-band test for the **pause** law (cursor skips singleton draws): the draw index then depends on pool
  sizes, but the band argument still applies per visit once the index offset is bounded; a CP/SAT model with
  draw-index counters per panel (about 2 hours).
- If a shared-cursor homophone family is pursued further, test a **floor** sampler (W674's inclusive Random) with the
  same code by swapping R (about 20 minutes; the scripts take R from one function).

WORK_SUMMARY id=W737 verdict=NOTHING readable=no gate=none eye_data=yes minutes=28
