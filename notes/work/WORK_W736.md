# W736 — Let the clock permute three spellings of each letter (Claude Opus agent, claude-opus-5-5, 12:43–13:26 UTC)

## Result
- Tested the queue's cipher: each letter has three spellings, and at every position a shared clock shuffle of
  {0,1,2} turns a three-valued feature of the letter d places back into the spelling used. Two arms on the 12 rank
  traces (D9 or D; stable deletion from c1 or c3; W701 card machine F2/F3, with or without rotation).
- **Literal arm (W709's 8 keys, English and Finnish, two layouts, 3 generator stops, d = 1-4): 0 of 9,216 cells decode.**
  The longest legal run is 7 positions in one panel; 40 random-head decks reach 9. Keys and languages only rename
  letters, so legality has 576 distinct cells.
- **Decision arm (any book, any feature per letter, any spare, any shuffle at every clock, d = 1-12): all 144 cells
  excluded.** The rule "two tags agree exactly when the two earlier features agree" forces too many spellings to share
  one tag (29-51 ranks where at most 28 can), by payload position 25-50. Carried to the end, it forces one tag on all
  82 ranks. Dropping the openings (both positions at c25 or later) still excludes all 144. Every exclusion was
  re-derived from the raw traces by two separate programs. For the unrotated machines this holds for every common
  starting deck (every legal top card).
- Planted Kalevala packets encrypted this way are never excluded (their forced tag groups stay at 20-26 ranks); 72
  random rank packets with the eye openings are all excluded, as are all 2,880 random-head-deck cells. So the eyes look
  like random ranks here, not like this cipher. Nothing to read; no book, key or text was fitted.

## Test as fixed before running
Written at about 12:50 UTC, before any code ran on the eye glyphs. Spec: `### W736` in batch 42 of
`notes/work/IDEA_QUEUE.md` plus the batch 42 header; orchestrator additions: exact necessary-condition test over the
declared family (no fitted recovery), qualify on planted English and Finnish encodings first, respect W679's common
start and the E1/W1 rejoin. Read first: W713 (follow-ups 4 and 8: tags from earlier letters, additive or at most two
tags per clock, all excluded on the eight W701 paths), W709 (keys, books), W688 (the extra draw, stop 1914101305),
W679 (one common start), W735 (same batch, same trace/stop conventions).

**Family F_d (what is tested).** Plaintext letters x_t from a 27-letter alphabet; payload clock t = 0, 1, ... reset per
panel, the same clock stream in every panel (W679). Each letter has three spellings with tags u = 0, 1, 2 (81 ranks)
plus one spare rank duplicating one letter/tag. A feature H(letter) in {0,1,2} of the letter d positions back is
permuted by a clock permutation sigma_t of {0,1,2}, the same in all panels at clock t: the current tag is
u_t = sigma_t(H(x_{t-d})). The spelling (rank y_t in 0..81) is the letter's spelling with that tag; the glyph is read
from the rank by one of the 12 rank traces below.
**Forced consequence (any sigma).** For two panels p, q at the same clock t >= d:
T(y_p[t]) = T(y_q[t])  iff  H(y_p[t-d]) = H(y_q[t-d]), where T(rank) = its tag and H(rank) = the feature of its letter.
Conversely, any T, H satisfying all these and the grouping condition below give an F_d encryption of some plaintext
(sigma_t extends the injective partial map H -> T at clock t; letters = triples), so for t >= d the test is exact.

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, every value checked
against the base-5 digits in `data/derived/trigrams.csv`. p = 2147483647, s <- 16807 s mod p before each draw,
R(n) = floor(((n-1)s + floor(p/2))/p). B = D9 (9 swaps, stop 1465118639) or D (82 swaps, stop 278659395), both checked
against `results/work/W671/deck.json`; c0 = slots 74..82 checked, kept outside. **12 rank traces** (W721's
`w721lib.py`): B in {D9, D} x {SD c1, SD c3, M F2U0, M F2U1, M F3U0, M F3U1}. SD: index of the glyph in B with the
preceding glyph removed (first preceding glyph B[0] at c1, 5 at c3). M: W701 machine (F2 = c3 start with 5 swapped
to the top, F3 = c1 start; read slot r > 0, y = r-1, swap r with 0; U1 also rotates slots 1..82 left by r; a top read
rejects the trace). Checks before use: 66, 5 at c1, c2 in all panels; common prefixes 24 (E1 W1 E2) and 20 (E4 W4 E5)
from c1 (22/18 at c3); every trace replayed forward to the exact wire by W721's encoders and by my own independent
position-tracking implementation.

**Arm L (literal menu, deterministic decode).** Alphabets: EN27 = A..Z + space; FI27 = FI30 without Q, X, Z
(Q, X, Z become separators in the Finnish book), space last. Keys: the 8 KEYWORDS of `scripts/work/W709/w709lib.py`
(unique in-alphabet characters in keyword order, then the unused characters in alphabet order); keyed index j = 0..26,
feature H = j mod 3, zero padding (feature 0) for t-d < 0. Layouts: rank = 3j+u or j+27u; the space's tag-0 spelling
is duplicated at rank 81. Clock stream from each stop s in {1465118639, 278659395, 1914101305}, reset per panel: at
each clock shuffle L = [0,1,2] (i = 2: swap L[2], L[R(3)]; i = 1: swap L[1], L[R(2)]), then one R(2) picks original
(0) or duplicate (1) for the space/tag-0 spelling (drawn every clock, binding only there). sigma_t(h) = L[h] (W) or
its inverse (I). Lags d = 1..4. **Menu 12 traces x 3 stops x 8 keys x 2 languages x 2 layouts x 4 lags x 2 = 4,608
cells.** [Arithmetic slip, corrected after the run: these fixed factors multiply to 9,216; all 9,216 were run.] Decode every rank, check the tag and the spare choice at every clock; the first failing clock is recorded per
panel. A cell **survives** only if all nine panels decode at every clock and the forward re-encryption (letters ->
ranks with the same draws -> glyphs by the trace's encoder) reproduces all nine wires exactly. Survivors are read in
full. Descriptive null: the same menu on 20 random-head decks per base deck (B[:74] permuted, slots of 66 and 5
fixed, `random.Random(736)`), longest legal prefixes compared. No statistical decision from the null.

**Arm X (decision, unknown book).** Per trace and lag d = 1..12 (144 cells): any rank order, any feature per letter,
any spare letter/tag, an arbitrary common sigma_t per clock. Unknowns T, H: ranks -> {0,1,2}. Constraints: the forced
consequence above for every same-clock panel pair at t >= d (tag checks before d ignored). Grouping: there is a spare
rank s such that, for each feature value h, the ranks other than s with H = h have equal counts of the three tags, and
some other rank has the same (H, T) as s. Method: (1) equality closure: merge ranks with forced equal T (or H) when
the other side of a constraint is already equal, to a fixpoint; a T class above 28 ranks is fatal (tags are 27/27/27
plus the spare). (2) Otherwise a branch-and-propagate search over three-color domains of T and H (eq/neq propagation
on each constraint, independent color symmetries of T and of H removed by trying only the lowest unused color), tag
counts <= 28 with at most one count of 28 pruned during the search, full grouping test at the leaves. Cap 5 million
nodes per cell and 25 CPU minutes per traversal. **Verification:** every closure exclusion is re-derived by an
independent checker that rebuilds the constraints from the raw traces and replays the recorded union chain step by
step; every search exclusion is re-decided by a second solver with explicit six-way sigma_t domains per clock
(T(y_p[t]) = sigma_t(H(y_p[t-d]))), different branching; a witness (if any) is checked directly against every
constraint and the grouping, triples are constructed, and a full forward encryption is replayed. Descriptive null:
the same 144 cells on 20 random-head decks per base deck (same construction).

**Qualification before any eye run (must all pass).** (a) Tiny instances: brute force over all T, H on 4- and 7-rank
books (1-2 letters plus spare) against both solvers; for every feasible tiny instance, construct letter triples and
sigma_t and re-encrypt. (b) Planted packets from the English and Finnish Kalevala (NFC uppercase, runs outside the
alphabet -> one space, trimmed, `random.Random(736)` offsets), nine panels with the eye payload lengths, openings copied
as on the eyes (24 letters E1 -> W1, E2 from c1, 20 letters E4 -> W4, E5, shortened by 2 at c3, plus a copied 13-letter
E1/W1 run at c38..c50 for the rejoin), encrypted under F_d through the trace encoders: for Arm L, every planted cell
must decode its text exactly and re-encrypt; for Arm X, planted packets with arbitrary sigma_t (both parities),
random rank order, random features and a spare in each tag must never be excluded, with the planted T, H passing the
witness checker. (c) Negative controls: random rank packets with the eye lengths and openings must be rejected with
verified certificates (expected), and a packet with a deliberately inconsistent pair (a forced-equal tag pair at a fork
joined to a forced-unequal one) must be rejected.

**Rules (fixed now).** Arm L: no survivor = NOTHING for the menu; a survivor is read, re-encrypted and independently
replayed; sustained English/Finnish across panels would be SIGNAL. Arm X: a cell is EXCLUDED only if both routes agree;
FEASIBLE if a checked witness exists (a relaxation pass, no reading, no inferred book or text); UNKNOWN on a cap or a
disagreement. Overall: NOTHING if no Arm L survivor and no Arm X cell is FEASIBLE on the eyes; UNCLEAR if some eye
cell is FEASIBLE. Unknown cells are listed and stay open.

## What was run
Python 3.12 with NumPy (Windows), at most two processes. Scripts in
[scripts/work/W736](../../scripts/work/W736/) (they import W721's `w721lib.py`), receipts in
[results/work/W736](../../results/work/W736/). Order: `tiny.py` (tiny exhaustive), `controls.py` (inputs, traces,
planted packets), `neg.py` (random rank packets), `eyerun.py eyeX`, `eyerun.py eyeL`, `eyerun.py nullX`,
`eyerun.py nullL`, `verifyX.py`, `summarize.py`, `tops.py` (added after the main run). Set `W736_OUT` to an output folder.

- **Solver.** Constraints are deduplicated as unordered pairs {a,b} <-> {a2,b2} (about 3,000-3,100 per cell). The
  closure merges T classes (or H classes) whenever the other side of a constraint is already in one class, to a
  fixpoint, stopping at the first T class above 28. The branch-and-propagate search was implemented and qualified
  (tiny and planted cases) but was never needed on the eyes.
- **Verification.** (1) `check_chain` rebuilds every justifying event from the raw rank traces by direct scan and
  replays the recorded union steps in order, checking each premise when used. (2) `closure2` in `verifyX.py` is a
  separately written closure with no pair list and no union-find: per clock it requires the map (feature class ->
  tag class) to be a well-defined bijection (the explicit sigma_t view) and merges classes until no clock changes.
  Its full partitions were compared with the first closure run to fixpoint. (3) The explicit six-way sigma_t-domain
  solver agreed with brute force on all 240 tiny cases but is too weak to finish full-size cells; it was not used on
  the eyes (an earlier verifyX attempt that included it at a 3,000-node cap was stopped, untallied).
- One operational stop: the first tiny run used the sigma solver's default 5-million-node cap, which is too slow in
  Python on a few hard random cases; it was stopped and rerun with a 300,000-node cap (0 of 240 reached it).

## Results
### Inputs and qualification
- All 1,036 values agree between `messages.json` and the base-5 digits; c0 = D[74:]; 66, 5 at c1, c2 everywhere;
  openings 24 (E1 W1 E2) and 20 (E4 W4 E5) as published. Both decks and stops match W671's `deck.json`. All 12 traces
  are legal (no top read), use all 82 ranks (1,027 events from c1, 1,009 from c3), agree with my independent position
  reader and replay forward to the exact wires.
- **Tiny exhaustive** ([tiny.json](../../results/work/W736/tiny.json)): 240 packets on 4- and 7-rank books (120 legal
  plants, 120 random), brute force over all T, H vs the primary solver vs the sigma-domain solver: 240/240 agree,
  162 feasible (all 120 legal plants), 53 excluded by the closure alone. Every feasible case was turned into explicit
  letter triples plus spare and per-clock sigma, and re-encrypted every event.
- **Planted, Arm L** ([controls.json](../../results/work/W736/controls.json)): 1,152 packets (English and Finnish,
  every trace x stop x layout x lag x reading, keys cycled; 1,172,736 characters) with the eye lengths, openings and
  the E1/W1 c37-c49 run copied: 1,152/1,152 decode exactly in the true cell and round-trip through the glyphs.
- **Planted, Arm X**: 120 packets (both languages, 12 traces, d = 1, 2, 4, 8, 12; random rank order, random feature
  per letter, random sigma_t of both parities, spare in each tag; 122,160 characters): **0 excluded**, 101 witnesses
  found and checked, 19 Finnish packets reached the 200,000-node qualification cap (not excluded). The planted
  T, H pass the witness check in 120/120. Their forced tag classes at full closure are 20-26 ranks.
- **Negative controls** ([neg.json](../../results/work/W736/neg.json)): 72 cells (6 random rank packets with the eye
  lengths, openings and rejoin copied, d = 1-12): all excluded by the closure (classes 29-48), all chains verified.

### Arm X on the eyes ([eyeX.json](../../results/work/W736/eyeX.json), [verifyX.json](../../results/work/W736/verifyX.json))
**144/144 EXCLUDED**, all by the closure, all 144 chains re-verified from raw traces, and the second closure gives
identical full partitions in 144/144. At full fixpoint every cell has **one T class and one H class of all 82 ranks**:
the pair rule alone makes every spelling share one tag, which no book with two or more distinct tags per letter allows.

| Trace | Class size at first failure | First failing payload length | Late arm (c25 onward) class |
|---|---:|---:|---:|
| D9 SD c1 / c3 | 29-36 / 29-39 | 26-38 / 26-39 | 29-46 / 29-46 |
| D9 M F2U0 / F2U1 | 29-39 / 29-37 | 27-36 / 29-49 | 29-41 / 29-40 |
| D9 M F3U0 / F3U1 | 29-35 / 29-38 | 28-37 / 26-41 | 29-38 / 29-45 |
| D SD c1 / c3 | 29-39 / 29-51 | 26-36 / 28-34 | 29-36 / 29-36 |
| D M F2U0 / F2U1 | 29-34 / 29-36 | 27-36 / 25-49 | 29-34 / 29-41 |
| D M F3U0 / F3U1 | 29-36 / 29-38 | 28-37 / 26-50 | 29-37 / 29-38 |

Ranges are over d = 1-12. "First failing payload length" L: the constraints at clocks t < L already exclude the cell
(binary search on L). Late arm: only constraints whose two clocks t-d and t are both at c25 or later; all 144 cells
remain excluded, so the openings are not needed. The chains are short (51-104 merges) and draw on equal-rank
coincidences all through the bodies, not only the forks and the E1/W1 rejoin.

**Unrotated machines, every starting deck** ([tops.json](../../results/work/W736/tops.json), added after the main
run). Under U0 relabelling the non-top slots only renames ranks (checked on a random relabelling per top), and Arm X
is invariant under renaming, so one deck per top covers all common starting decks. F3U0: 82 legal tops (66 is a top
read) and F2U0 (5 on top): **83/83 excluded at every d = 1-12**, chains verified.

**Null** ([nullX_summary.json](../../results/work/W736/nullX_summary.json)): 20 random-head decks per base deck
(B[:74] permuted, slots of 66 and 5 fixed, Random(736/737)), all 6 rules, d = 1-12: 2,880/2,880 excluded by the
closure (first-failure classes 29-49), all chains verified. The exclusion is generic to these decks.

### Arm L on the eyes ([armL_summary.json](../../results/work/W736/armL_summary.json))
**0/9,216 survivors.** Distribution of the longest legal run in any panel per cell: 0 (5,248), 1 (2,512), 2 (992),
3 (256), 4 (112), 5 (80), 7 (16). The 7 is D9 SD c3, stop 278659395, layout j+27u, d = 3, inverse reading,
in W3 (c3-c9), for all 16 key/language aliases. Null (40 random-head decks, 184,320 cells): 0 survivors, longest 9;
5 or more in 1.0% of null cells and 1.0% of eye cells. No text to read.

## Limits
- Covers only the 12 declared rank traces, a common clock (one permutation per position shared by all panels, reset
  per panel), and a feature of a single letter at one fixed lag d = 1-12. A feature combining several earlier letters,
  a lag that changes with position, panel-dependent permutations or other rank readers are not covered.
- The exclusion uses only the pair rule, so it does not depend on the 27 x 3 + 1 shape: any book giving each letter
  at least two spellings with distinct tags fails on these traces. It says nothing about books where tags are not
  tied to an earlier letter this way (general homophones stay open).
- The full-size search and sigma-domain solver were never needed on the eyes; their correctness rests on the tiny
  and planted checks. 19 planted Finnish packets hit the qualification cap without exclusion (soundness only).
- No fitted key, book or text; no recovery gate.

## Next
1. Let the three-valued feature depend on the last two letters jointly (any table on letter pairs) under the same
   shared clock shuffle: run the same equality closure with feature classes on rank pairs (82 x 82 nodes) and see
   whether it still forces one tag (about 45 minutes).
2. Apply the one-way and two-way equality closures as a fast screen to other queued homophone ideas whose clock
   permutation is shared across panels (about 30 minutes per family).

WORK_SUMMARY id=W736 verdict=NOTHING readable=no gate=none eye_data=yes minutes=43
