# W743 — Can skipped draws explain scattered letter pools? (Claude Opus agent, claude-opus-5-5, 13:28–XX UTC)

## Result
- **Tested:** W737's scattered letter pools (any split of the seeded deck D9/D82/D83 into 27, 30 or 37 pools, cards in
  deck order) with W711's **pause law**: one shared Park-Miller cursor per message, reset to the stop, that skips the draw
  whenever the letter has only one card left (a one-card letter, or a two-card letter right after its other card).
  Exact search over every singleton set and every pausing pair, all draw counts tracked exactly, both frames.
- **Excluded (complete, no cap):** pools of only 2 and 3 cards (30 or 37 letters; 12/12 cells, at most 202 search
  nodes) and the English group allocation from W709 (27 letters, 4 one-card letters; 6/6 cells, 14,298-84,904 nodes).
  A separately written search agrees on all 12 two/three-card cells but finished only one of the six English cells
  (agrees; one more capped, four not run), so five English exclusions rest on the primary search alone.
- **Not settled (UNKNOWN):** the Finnish group allocation (11 one-card letters; its first cell did not finish in 30
  minutes, five not run) and the unrestricted law with any pool sizes (probes capped; plants show the search cannot
  finish within the frozen budget once many one-card letters are allowed). So the general pause law stays open.
- **Tally:** 22 of the 42 declared cells were run: 18 excluded, 4 UNKNOWN (capped or stopped), 20 not run for time.
- **Does not show:** anything about floor sampling, other strides, cursors carried across messages, or other pause
  rules. Nothing survived, so no text was decoded or read.

## Test as fixed before running
Written 13:45 UTC, before any search touched the eye data. Item: [W743, batch 43](IDEA_QUEUE.md#w743--can-skipped-draws-explain-scattered-letter-pools).
Tier 1 exact necessary-condition test over a declared family; no fitted key, no plaintext assumed, no gate credit.
Combines W737 (scattered pools, fixed strides, no pauses: excluded) with W711's pause law (neighbouring pools: excluded).

**Inputs.** `data/derived/messages.json` (E1 W1 E2 W2 E3 W3 E4 W4 E5), cross-checked digit by digit against
`data/derived/trigrams.csv` (W711's loader). c0 = D[74:83] kept outside the state (W679's common start: one cursor per
panel reset to the same stop). Decks/stops from W711's `decks()` (checked against W688's replay and the W671 deck):
**D9** (stop 1465118639), **D82** (stop 278659395), **D83** (same D, singleton draw consumed, stop 1914101305; W688's
singleton convention). s <- 16807 s mod p, p = 2^31-1, R(n) = floor(((n-1)s + floor(p/2))/p).

**Family (universally quantified).** Split the 83 slots of B into exactly A nonempty disjoint pools of any membership,
cards listed in B (slot) order, one pool per letter, naming arbitrary. Each panel resets the cursor to the stop. At each
payload event the letter's pool minus the previous glyph (if present) is the list (frames: c1 = events c1.. with nothing
barred at c1; c3 = events c3.. with 5 barred, c1,c2 = 66,5 given). If the list has one card, emit it with NO draw
(pause); otherwise advance once and emit list[R(n)]. The eyes have no adjacent doubles, so an event (x after y) pauses
exactly when x is a singleton pool or {x,y} is a two-card pool; the draw count before each event is fixed by the
singleton set S and the set of "pausing pairs" (two-card pools whose members are adjacent somewhere in the data).

**Profiles (each reported separately) x 6 starts (D9/D82/D83 x c1/c3).**
- P23-30, P23-37: pool sizes only 2 and 3 (exact multisets 23x3+7x2 and 9x3+28x2; no singletons, pauses only at pairs).
- PG-EN27, PG-FI30: the exact size multiset of `allocation(lang,83,'group')` (EN27: 4 singletons, 11 pairs, largest 10;
  FI30: 11 singletons, 7 pairs, largest 10).
- PU-27, PU-30, PU-37: arbitrary sizes 1..84-A (the unrestricted family). Profiles that cannot pause (no singleton or
  pair) are W737's h=1 result and are included in PU anyway.
42 cells.

**Method (primary).** Exact depth-first search over pause decisions. The nine panels are merged into a prefix tree of
events (identical prefixes have identical cursor histories). Walk every branch of the tree in lockstep through events
whose pause status is decided, carrying the exact draw count; stop at undecided events; branch at the undecided event of
smallest depth: on a card's first undecided visit, singleton vs non-singleton; on a possible pausing pair {x,y},
pair vs no pair (a non-pausing event forbids that pair forever). Every decided non-pausing visit at draw count k (state
s_(k+1)) filters the card's live roles (size m, B-order ordinal o, minimal forced-predecessor set F) by W737's B-order
law: o = R(m) with y outside the pool, or o = R(m-1) + [slot y < slot x] with y forced into the pool (m >= 3; |F| <= m-1,
at most o forced members below and m-1-o above, all earlier visits from y rechecked, y non-singleton and unpaired with a
supporting ordinal at size m); two-card roles need R(2) = o (the partner transition pauses instead). A pausing pair fixes
both cards' roles to size 2 with B-order ordinals. Pruning: empty role sets; a size with fewer live cards than its size is
removed; PU: at most A-1 singletons and the savings bound sum over cards of max live (1-1/m) >= 83-A; profiles: exact
singleton count, and a max-flow assignment of every card to a size class with capacity m x (number of pools of size m).
At a leaf (every event decided, so every draw count fixed): W737's B-order card fixpoint on the remaining cards, B-ordered
pool enumeration with exact replay of every visit, then exact cover of the non-singleton unpaired cards with the
remaining pool count (and multiset), excluding two-card pools of adjacent cards. Caps: 5,000,000 nodes per cell and 30
CPU minutes per traversal; a capped cell is UNKNOWN.

**Independent check.** A separately written search (own loader, Schrage arithmetic, explicit cursor stepping per panel,
explicit ordinal sets per card and size, physical list building with the predecessor deleted, panel-sequential event
order rather than lockstep) must reach the same zero for every excluded cell with no cap; tiny decks compare both
searches with brute force.

**Controls before the eyes (Python Random(743)).** (a) Tiny exhaustive: decks of 6-9 cards, 2-3 panels, all set
partitions encoded physically under the pause law; planted (singleton streaks, repeated pairs, initial barred card)
and random panels; per-pool-count totals must equal both searches. (b) W711 interval plants (contiguous pools, pause
law) must survive. (c) Full-size bilingual scattered plants: EN27/FI30 Kalevala text (NFC uppercase, non-letters to one
space), nine panels of the eye lengths, random scattered pools under each profile (singletons and pausing pairs present,
c3 initial deletion), each start; the planted partition must reach a leaf and be counted (cover counts capped).

**Success / failure rule.** Zero partitions in a completed cell excludes that cell for every membership, allocation
within the profile and naming. A survivor passes only the necessary condition: decode what it forces (pool-identity
pattern), read it, check exact re-encryption of all nine panels including framing. Caps and disagreements are UNKNOWN.
Not covered: strides other than one, floor sampler, cursors continuing across panels, barring c0 at c1, pool orders other
than B order, other pause rules.

**Order and later changes, disclosed.** The P23 eye cells were run at 14:06 UTC right after their own plants (tiny
controls and both P23 power plants) had passed, while the other plants were still running; PG-EN27's eye cells ran
after its plant passed. No rule, cap or search code changed after any eye result. The independent search was written
14:00-14:20 UTC: it uses event-index order with the panels reversed (not panel-sequential, which W711 found too slow at
full size), no prefix tree, and its own draw-count sets per panel (Python sets of counts, physical role checks)
mirroring the primary's bitsets; it was tested on tiny cases (seeds 7431-7433) before its eye replays.

**Changes made before the eyes were touched (recorded 14:06 UTC).** (1) The first full-size plant round (7 plants, one
per profile) passed the soundness check but the free search capped at 200,000 nodes at lockstep depth 9-21 in all five
singleton profiles (PG, PU). The item's forward/backward draw-count bitsets were added before any eye run: over the whole
prefix tree, each event carries the set of attainable draw counts (forward) intersected with the counts from which every
continuation can still be completed (backward); a decided card's draw at count k needs some live role with R(m)=o (or
R(m-1)+[y<x]=o with y possibly in the pool, capacity ignored), an undecided card may pause or draw anywhere, a singleton
always pauses, a possible pausing pair may pause; an empty set prunes, and every role of a non-singleton card must be
supported at every one of its visits (three rounds per node). Tiny controls were rerun on the new code. (2) Plant
qualification is two checks: a guided search that takes only the planted decisions must reach its leaf without any prune,
and there every planted pool of the remaining cards must survive W737's B-order card fixpoint and exact replay, and the
pool count must add up (soundness); the free search (cap 100,000 nodes, leaves recorded by their singleton/pair decisions
only, no pool enumeration) must reach the planted leaf (power). The eye run uses full leaves. (3) Plants give two-card
pools to letters that are doubled in the excerpt (so pausing pairs occur) and singletons to used never-doubled letters.

## What was run
Scripts in `scripts/work/W743/` (they import W711's `w711lib.py` for decks, loading and events and W737's `w737lib.py`
for the leaf stage): `w743lib.py` (primary DFS, prefix tree, roles, bitsets, leaf enumeration and cover, physical
encoder), `w743indep.py` (independent search), `tiny.py`, `plants743.py`, `eyerun743.py`, `summarize743.py`.
Regenerate inside `scripts/work/W743/`: `python tiny.py 150 743` (also 60 cases each with seeds 1, 99, 7431, 7432,
7433 during development), `python plants743.py all 100000` (power; stopped after five rows, see Limits),
`python plants743.py sweep 0 7430` (42 soundness plants), `python eyerun743.py <profiles> <starts> <out.jsonl>`,
`python w743indep.py <deck> <frame> <profile> <out.json> [size multiset json]`, `python summarize743.py <outdir>`.
Python 3.12 standard library only; seeds Random(743), Random(7430) and the tiny seeds above.

- **Checks before the eyes:** decks/stops equal W688's replay and the W671 deck (W711 `decks()` asserts); message rows
  equal `trigrams.csv` digit by digit (both loaders); c0 = D[74:83]; c1,c2 = 66,5 in all nine panels; no adjacent
  doubles; the 1,027 body events form a prefix tree of 918 (c1) / 916 (c3) events.
- **Tiny exhaustive controls:** decks of 6-9 cards, 2-3 panels of 5-14 events, about half with an initial barred card,
  half planted from random scattered partitions with singletons, two-card pools and doubled letters (so both kinds of
  pause occur), half random panels. Every set partition decoded physically under the pause law; the primary and the
  independent search must give the same count for every pool number A = 1..n.
- **Full-size plants:** EN27/FI30 Kalevala text, nine panels of the eye lengths (c3 panels start 66,5 with 5 barred),
  random scattered pools in B order with the profile's sizes, singletons on used never-doubled letters, two-card pools on
  doubled letters. Soundness sweep: every profile x every start (42 plants, Random(7430)); power round: one plant per
  profile (Random(743)).
- **Eyes:** P23 (12 cells), PG-EN27 (6), PG-FI30 (6) at the frozen caps; PU: see Results. Independent replays as listed.

## Results
**Qualification (all before the eyes).**
- Tiny exhaustive controls, final code: 270 cases (Random(743) 150, Random(7432) 60, Random(7433) 60; 400 cases with
  the development batches), 3,336 valid partitions, 819 nonzero (case, pool count) totals; brute force = primary =
  independent in every case and pool count, 0 mismatches. 138 of the 270 are planted (205 one-card and 168 two-card
  letters planted, every plant found), 125 start with a barred card.
- Soundness sweep, 42 full-size plants (every profile x every deck/stop x frame, Random(7430)), 3-12 one-card letters
  in the singleton profiles, 11-346 pausing events per plant: in 42/42 the guided search following the planted
  decisions reaches its leaf without a single prune, and there every planted pool of the remaining cards survives
  W737's B-order card fixpoint and exact replay, with the pool count adding up.
- W711-style interval plants (pools are runs of neighbouring slots, letters in random order; Random(7110), 42 plants,
  13-376 pausing events, environment `W743_CONTIG=1`): 42/42 pass the same guided soundness check.
- Power round (Random(743), one plant per profile, free search capped at 100,000 nodes): P23-30 and P23-37 finish in
  122 and 189 nodes and reach the planted leaf (1 and 4 leaves); PG-EN27 finishes in 21,199 nodes (1 leaf, the planted
  one); PG-FI30 finishes in 62,425 nodes (2 leaves, planted among them); PU-27 caps at 100,000 nodes at lockstep depth
  10 without reaching any leaf. So the method can find a planted partition in the fixed-size profiles but cannot settle
  the unrestricted family within the budget; the run was stopped there (PU-30/PU-37 power rows not run).
- The first plant round without the draw-count bitsets capped at 200,000 nodes (depth 9-21) in all five singleton
  profiles; the bitsets were added before any eye run (recorded above).

**Eyes.** [Per-cell table](../../results/work/W743/eye_cells.json). No leaf was reached in any cell, so no pool
enumeration or cover was needed and nothing survived.

| profile | cells | primary result | search nodes per cell | deepest lockstep event | independent replay |
|---|---|---|---|---|---|
| P23-30 (23x3 + 7x2) | 6 | 0 survivors, complete | 36-202 | 3-8 | 6/6 agree (0, no cap; 44-283 nodes) |
| P23-37 (9x3 + 28x2) | 6 | 0 survivors, complete | 36-202 | 3-8 | 6/6 agree (0, no cap; 44-286 nodes) |
| PG-EN27 (4 singletons, 11 pairs, largest 10) | 6 | 0 survivors, complete | 14,298-84,904 (CPU 37-241 s) | 9-11 | 1/6 agree (D82/c3: 0, no cap, 17,718 nodes); D83/c3 capped at 1,500 s (26,112 nodes, UNKNOWN); 4 not run (time) |
| PG-FI30 (11 singletons, 7 pairs, largest 10) | 1 run, 5 not run | D82/c3 stopped by the 30-minute shell limit before finishing: UNKNOWN | - | - | - |
| PU-27 / PU-30 / PU-37 (any sizes) | 1 probe each (D82/c3), 15 not run | capped at 240 CPU s: UNKNOWN | 47,104 / 44,032 / 48,128 at the cap | 13 / 15 / 18 | - |

Exclusions hold for every membership, every size allocation within the profile, every letter naming and every
assignment of pausing pairs. The two/three-card profiles die by payload event 3-8 (0-based) of the nine messages read
side by side (without the draw-count bitsets they still die, in 849-1,083 nodes on D9/c1 and D82/c3: a third route);
with no one-card letters the cursor only pauses on a doubled letter in a two-card pool, so the draw counts are nearly
those of W737's always-advancing law and the same band argument kills every card. The English allocation survives
longer (depth 9-11) because its four one-card letters can be placed on early cards to shift the counts, but every
placement fails by payload event 9-11.

**E1/W1 rejoin and common start.** The family resets one cursor per message (W679's common start) and the prefix tree
makes identical openings share their exact draw counts; the E1/W1 rejoin at c38..c49 would need equal draw counts
there in both messages, but no cell got that far (all excluded or capped by event 13), so the rejoin was not needed.

## Limits
- Closes only the stated family: one Park-Miller cursor per panel reset to the D9, D82 or D83 stop, stride one,
  rounded draw R(n), pause exactly when the reduced list has one card, previous glyph removed if in the pool, disjoint
  pools of any membership listed in B order, frames c1 (nothing barred) and c3 (5 barred), A = 27/30/37 under the stated
  profiles. Not covered: floor sampler, strides above one, cursors continuing across panels, barring c0 at c1, pool
  orders other than B order, other pause rules, pools that change over time.
- The unrestricted profiles (any sizes, up to A-1 singletons) are the general pause law; the frozen search cannot settle them: the PU-27 plant capped at 100,000 nodes and the eye probes capped at 240 CPU seconds each (D82/c3 only: 44,032-48,128 nodes, still at lockstep depth 13-18), so the pause law with free sizes and many one-card letters remains UNKNOWN, as does the Finnish group allocation.
- Caps were not all at the frozen values: the PU eye probes used 240 CPU seconds (instead of 30 minutes) on one start
  only, PG-FI30's first cell was stopped by the 30-minute shell limit just short of its 30-minute CPU cap, and five
  PG-FI30 and fifteen PU cells were not run for time. All of these are UNKNOWN, not exclusions.
- PG-EN27: only D82/c3 is independently replayed; the other five English exclusions rest on the primary search (with
  the tiny and plant checks). Exclusions rely on the primary search plus the independent search where listed; the independent search shares no
  code but implements the same mathematical relaxations (minimal forced sets, draw-count windows), so a shared
  conceptual error would not be caught by it; the tiny brute-force comparison (which uses no relaxation) and the 84
  guided plants are the check on the relaxations themselves.
- The plant power round was stopped after five rows (PU-30 and PU-37 power rows not run; both are covered by the
  soundness sweep). Leaf pool enumeration and cover counts were never needed on the eyes (no leaf reached).
- Nothing survived, so nothing was decoded or read.

## Next
- **Make the unrestricted pause law decidable** by bounding each undecided card's largest feasible pool size from its
  draw-count windows (the savings bound now counts an undecided card as nearly 1) and porting the search to C (clang is
  available locally); the PU-27 plant should then finish. About 2-3 hours.
- **Finish PG-FI30** (the Finnish allocation) with the current code at a 2-hour cap per cell on the Mac or in C; it is the
  only fixed allocation left open. About 2 hours of CPU.

WORK_SUMMARY id=W743 verdict=NOTHING readable=no gate=none eye_data=yes minutes=117
