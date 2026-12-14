# W730 — Could nine panels take turns holding cards from one pack? (Claude Opus agent, claude-opus-5-5, 11:48–12:09 UTC)

## Result
- **Fixed-rhythm turn-taking on one pack is ruled out for the eyes.** We tested the nine panels sharing one 83-card pack, each holding its dealt card and then each card it emits until its next one. Two scheduling laws were tested: any common cut points (each panel writes a chunk, in any order, between cuts) and any staggered launch with one symbol per tick. Both are impossible in all 16 cells: four body starts (c1, c2, c3, c16) and final cards kept or released. The proofs hold whatever the next-card key is. No first chunk can be legal, and pairs such as E1-E3, E2-W2 and E4-W4 have no legal launch offset at all.
- **The exclusion is generic, not about the dealt cards.** All 398 matched nulls also fail in every cell: 199 random decks' slots 74-82 as the held cards and 199 shuffled panel labels. The bodies' shared openings and collision density do it.
- **Turn-taking with free pauses cannot be tested from the wires.** In an extra check added after the frozen result, randomized search found legal interleavings, checked by replay, for the eyes in all 8 start/hold settings and for all 398 nulls. A shared pack that only vetoes cards in other hands is therefore physically possible but adds no testable constraint. Planted shared-pack encoders keep only 13% (EN) and 11% (FI) of the shared-opening symbols, so the pack must never reorder what a panel reads (see Results).
- **No readable text.** Literal free-position decodes along 24 legal schedules from D9 and D (48 decodes) need 46-66 distinct positions per panel, more than a 37-letter alphabet allows. They re-encrypt exactly. This does NOT exclude the hold model with private per-panel keys; it closes only the two fixed-rhythm laws.

## Test as fixed before running
Written at about 11:55 UTC, before any schedule decider ran on the eye data. Already known (published, used only to
design): lengths 99 103 118 102 137 124 119 120 114; c0 = 50 80 36 76 63 34 27 77 33; every panel continues 66, 5;
shared prefixes of c1.. are 24 (E1/W1/E2), 5 (W2,E3,W3,E4,W4,E5), 9 (E3,E4,W4,E5), 20 (E4/W4/E5); E1/W1 also agree at
c29..c32 and c37..c49 (the 13-symbol rejoin). W672 I already showed 0 of 362,880 serial orders and a lockstep failure
at the first tick; this item widens to every common-cut interleaving and every staggered launch.

**Inputs.** `data/derived/messages.json` (origin/main) in E1 W1 E2 W2 E3 W3 E4 W4 E5 order, cross-checked against labels
rebuilt from the base-5 digits of `data/derived/trigrams.csv`. D and D9 regenerated from S=234899046 (advance
s <- 16807 s mod p first, R(i+1) = floor((i s + floor(p/2))/p), swap i with R(i+1), i = 82..1); require D[74:] = the
nine c0, states 1465118639 after nine draws and 278659395 after 82, and agreement with `results/work/W671/deck.json`.

**Physical law (the hold model, W672 I).** One pack of 83 cards. Panel m starts holding its dealt card c0[m]; the other
74 cards are free. The payload for start s in {c1, c2, c3, c16} is P_m = c_s .. c_end; earlier positions are metadata
and move no card (c0 stays held). A request takes a free card and frees the requester's previous hold. A request is
illegal if the card is held by another panel at that moment, or equals the requester's own hold (self-conflict). Final
hold: *retain* (the last card stays held for ever) or *release* (freed immediately after the panel's last request; in
tick mode free from the next tick on). No assumption about the alphabet, reader bank, key, or how free cards move.

**F1, common cuts.** Any increasing cut points 0 = q0 < q1 < ... < qr = Lmax (Lmax = longest payload). In each segment
[q_{a-1}, q_a) every unfinished panel processes its clipped chunk uninterrupted, the chunks one after another in any
order (a fresh order per segment). Serial (one segment) and lockstep-with-any-order (unit segments) are members. For a
segment, edge i->j if j's chunk requests i's entering card; edge j->i if j's chunk requests i's leaving card (unless i
completes in this segment under release); both = infeasible; a finished retained card requested = infeasible. Count
valid orders (linear extensions) by subset DP; total N = sum over cut paths of the product of per-segment counts.
Report existence, log10 N, the minimum over feasible paths of the maximum segment length, and the feasible range of the
first cut. Independent check: a second DP that adds one panel at a time and tests each chunk against the live holds
directly (no edges), required equal for every segment; plus direct event replay of sample schedules.

**F2, staggered launch.** One delay d_m in 0..Lmax per panel, min d = 0; panel m requests P_m[k] at tick d_m + k, one
glyph per tick, no pauses. At a tick all requests must be distinct and none may be held (by another panel) at the start
of the tick. Holds at the start of tick t: c0[m] for t <= d_m; P_m[k] at t = d_m+k+1 (k < L_m-1); the final card for
t >= d_m+L_m under retain only. The constraints are pairwise, so compute for each panel pair the exact forbidden set of
delay differences, then decide existence and the minimum launch span by bitset propagation, branching on the smallest
domain, capped at 5,000,000 nodes per cell (capped = UNKNOWN). Independent check: the forbidden sets recomputed by direct
two-panel tick replay at every difference, any found schedule replayed tick by tick with all nine panels, and negatives
re-decided by a second search with a different variable order.

**Menu.** 2 families x 4 starts x 2 final-hold modes = **16 cells**. Nothing else is run on the eyes.

**Qualification, all before the eye run (must pass or stop).**
- Tiny wires: exhaustive 2-panel cases over 4 cards (payloads 1-3) and 3,000 random 3-panel cases over 5-6 cards; F1
  count and F2 existence/min-span must equal brute force (all cut paths x all orders, all delay vectors) by direct replay.
- Planted English and Finnish (Kalevala, `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt`, NFC
  uppercase, EN27/FI30, runs of other characters collapsed to one space): nine excerpts per language with the eyes'
  shared-opening pattern (groups of 3/6/4/3 panels share 24/5/9/20 leading letters, all share the first 2), encoded on
  one pack from D9 and from D with nine held dealt cards (= the real c0), by a legal shared-pack encoder: the letter's
  index picks the card at (index + a) mod n in the B-ordered list of cards free at that moment (not held, not already
  requested this tick, not the requester's hold). Plants: (i) a staggered launch with random delays, (ii) a random
  common-cut schedule. Required: the decider reports feasible in 100% of plants, the planted schedule is legal under
  both checkers, F2's minimum span <= the planted span, and the planted cut path is counted.
- Faults (must be rejected for the planted schedule in 100%): simultaneous reuse (one panel's request rewritten to the
  card another panel requests at the same tick), a cyclic wait (two chunks each requesting the other's leaving card),
  a request of a card still held as another panel's waiting c0.
- Reproduce W672's endpoints: one-segment schedules give 0 serial orders at c1, c2, c16 (both modes); counts of other
  panels' c0 from c16 on are 3 4 5 6 4 4 8 6 6.
- Also measured on the plants (a reconciliation diagnostic, not a gate): the fraction of the shared-opening positions
  whose ciphertexts still agree across panels under the shared-pack encoder (the eyes: 100%).

**Matched nulls (fixed now).** Python `random.Random(730)`. N1 random decks: 199 uniform permutations of 0..82; slots
74..82 become the nine holds (bodies unchanged). N2 shuffled panel labels: 199 uniform non-identity permutations of the
nine real c0 among the panels. Both reject a draw if any panel's hold equals its c1 or its first payload card at any of
the four starts (the eyes satisfy this; it keeps nulls from failing trivially). Same nulls for all 16 cells.

**Statistic and rules.** Per cell: feasible or not; F1 minimum max-segment, F2 minimum span. A proved-empty cell
(exhaustive DP, or F2 search finished under the cap, independent check agreeing) excludes that scheduling law for the
eyes whatever the next-card key. A feasible cell shows physical feasibility only. It is a structural lead only if the
eyes are feasible and the plus-one tail p = (1 + #nulls feasible with value <= the eye value)/200 is <= 1/200 in both
nulls; with 16 cells that is at best .08 menu-wide, so UNCLEAR at most, never SIGNAL alone. If eyes are infeasible,
the null feasibility rate says whether the exclusion is generic (driven by the shared openings) or c0-specific.
If any cell survives: along up to 10 surviving schedules decode the W672 I free-position exchange (no free-card
movement) from D9 and D, count distinct read positions per panel, read any panel with <= 37, and check exact
re-encryption; no fitted keys.

## What was run
Python 3.12 (standard library), scripts in `scripts/work/W730/` (work folder copies of the data files listed above;
paths are hard-coded to the work folder). In order: `qualify.py` (tiny brute force, plants, faults, W672 endpoints;
16 s), `run_eyes.py eyes` (16 cells with independent checks; 20 s), `run_eyes.py nulls 0 2` and `nulls 1 2` (two
processes, 398 nulls x 16 cells = 6,368 null decisions; about 80 s each). Added after the frozen result and labelled as
extras: `diag.py` (first-segment cycle witnesses), `diag2.py` (no-hold control; general interleaving on nulls),
`f3.py` (pairwise grid paths; a capped nine-panel DFS that hit its 2,000,000-node cap and is superseded),
`f3b.py` (randomized greedy general interleavings, replay-verified), `decode_f3.py` (literal decodes). Compact outputs
in `results/work/W730/`. Data checks: labels rebuilt from base-5 digits equal `messages.json`; D[74:] = c0 for D9 and
D; states 1465118639 and 278659395; D equals `results/work/W671/deck.json`.

## Results
**Qualification (before the eye run): passed.**
- Tiny wires: 46,320 cases (20,160 exhaustive 2-panel wires over 4 cards, plus 3,000 random 2-3-panel wires over 5-6
  cards, each under retain and release). F1 counts agree with the brute-force count of every cut path and order, and
  with the live-hold count; F2 minimum spans agree with the brute force over every delay vector under both searches.
  The analytic forbidden sets equal the two-panel replay sets. 0 mismatches.
- Planted EN and FI interleaved encodings: 32 staggered-launch and 32 common-cut plants (EN/FI x D9/D x 8). In every
  plant the planted schedule was legal, the decider found a schedule, the F2 minimum span was <= the planted span and
  the planted cut path was counted.
- Faults (32 each, planted schedule rejected by both checkers in 32/32): simultaneous reuse, cyclic wait, a request
  of a still-waiting panel's held c0.
- W672 endpoints reproduced: one-segment (serial) schedules give 0 orders at c1, c2, c16 in both modes. Counts of
  other panels' c0 in each body are 3 4 5 6 4 4 8 6 6.

**Eyes, 16 frozen cells: all empty (proved), all independent checks agree.**

| family | start | retain | release | how it dies |
|---|---|---|---|---|
| F1 common cuts | c1, c2, c3, c16 | 0 schedules | 0 schedules | no legal first segment [0,b) for any b; live-hold recount agrees on every segment |
| F2 staggered launch | c1, c2, c3 | UNSAT | UNSAT | pairs with no legal offset: retain E1-E3, W1-E3, E2-W2, W3-E5, E4-W4; release E1-E3, E2-W2, E4-W4 |
| F2 staggered launch | c16 | UNSAT | UNSAT | retain E1-E3, W1-E3, W1-E4, E2-W2, W2-W3, W3-E5; release E1-E3, W2-W3 |

- F1: at c1, cuts b = 1..25 fail because E1 and W1 (sharing c1..c24) would leave on the same card, which each needs.
  Every longer first chunk contains a 2-cycle, for example E4-W4 at b = 26, E1-E3 at 27, E2-W2 at 28, then E1-W1,
  E1-W2 and E1-E2 at the rest (`diag.json`). There were 369 (retain) and 655 (release) legal later segments, but none
  is reachable from the start.
- F2: every cell is decided at the root, because some pair has an empty set of legal launch offsets. For E1-E3, E1
  requests E3's dealt card 63 at payload index 27 and E3 requests E1's 50 at index 32. So each must launch before the
  other reaches it, which confines the offset to -26..31, and every offset in that window collides. The same holds with
  offsets up to +-400, so the exclusion covers any integer launch delays, not just 0..Lmax. The second search (static
  order, replay-derived constraints) agrees.
- E1/W1 alone at c1 allow only offsets -19, 20, 30, 48-50, 61-66, 78, 82, 83, 88-93 and 97-136. Small offsets
  are forbidden by the shared 66, 5 opening and the 13-symbol rejoin.

**Matched nulls (frozen): 0 of 199 (N1 random decks) and 0 of 199 (N2 shuffled labels) feasible in every one of the 16
cells; no caps.** The eye exclusion is therefore not about which cards were dealt; plus-one tails are uninformative
(all 1.0). Extra no-hold control: nine dummy held cards that occur in no body make F1 feasible under release at all
four starts (still infeasible under retain), and leave F2 infeasible everywhere. So F1-release dies because some nine
cards are held, F1-retain because of retained final cards, and F2 because of the bodies' own collisions.

**How interleaving would have to reconcile with W679, the shared 66, 5 and the E1/W1 rejoin.**
- W679's common start with the dealt card outside it fits the hold model literally: each c0 sits in its holder's slot.
  But in one shared pack, the free arrangement at a panel's first body request depends on what other panels did first.
  On the plants, the rank-in-shared-pack encoder keeps only 695/5,328 (13.0%, EN) and 573/5,328 (10.8%, FI) of
  shared-opening positions identical, against 100% on the eyes. A shared pack could only fit if every panel reads from
  a private state that other panels never reorder, with the pack acting purely as a veto on cards in other hands, and
  that veto never firing inside a shared run.
- 66, 5: every panel's first two requests are the same two cards, so no two panels can open at the same tick or one tick
  apart. Under common cuts the first cut must lie past every shared run, which is what kills F1.
- Rejoin: with private states the 13-symbol E1/W1 rejoin must come from the private state re-merging. Interleaving
  neither causes nor prevents it; it only forbids E1 and W1 from copying it within one tick of each other.
- Extra (after the frozen result): arbitrary interleavings with pauses. All 36 pairs have legal 2-D paths in all 8
  settings, and randomized greedy search found full nine-panel schedules in 1-155 tries per setting, verified by tick
  replay. The same holds for all 398 nulls at c1 and c16 in both modes (median 5-53 tries). Free turn-taking therefore
  makes no prediction the wires can check beyond no adjacent doubles, which a private reader already gives.

**Literal decodes (extra, no fitted key).** W672 I free-position exchange (emit the free position's card, swap it into
the holder's slot, no other movement), along 24 legal retain schedules: the 4 found ones plus 10 more each at c1 and
c16, from D9 and from D. All 48 decodes re-encrypt exactly. Every panel uses 46-66 distinct positions (more than 37),
so no alphabet reading applies; D9 and D give identical counts because the rule is equivariant under relabeling the
free positions. No readable text.

## Limits
Closed: the hold model (one held card per panel; dealt card held at start; metadata before the start moves nothing)
under (F1) common cut points with uninterrupted chunks in any order and (F2) staggered launches with one symbol per tick
and no pauses, at starts c1, c2, c3, c16, with final cards retained or released. These closures hold for any next-card
key and any movement of free cards. Not closed: interleavings with pauses (shown feasible, so untestable here), panels
holding more than one card, holds released before the next request, multiple packs, starts other than the four, and
models where some panels write in a different order of positions. The menu-size note: 16 frozen cells, 6,368 null
decisions; extras (F3 8 eye settings + 1,592 null settings, 48 decodes) were added after the frozen result and carry no
statistical claim. The planted opening-agreement figure is for one shared-pack rank encoder only.

## Next
1. Drop shared-pack interleaving as a lead. Free turn-taking is untestable from the wires, and fixed rhythms are
   excluded for every held-card assignment. Cost: none.
2. If the owner wants one more physical check: a natural human procedure, round-robin turns in one of the 9! panel
   orders, skipping a turn when the wanted card is held, decides one deterministic schedule per order. Test whether
   any order completes with no veto inside the shared runs and then decode it as above. Cost: about 40 minutes in C.

WORK_SUMMARY id=W730 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
