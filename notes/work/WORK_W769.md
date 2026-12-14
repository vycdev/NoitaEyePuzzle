# W769 — Let the previous two letters choose the spelling under the shared clock shuffle (Claude Opus agent, claude-opus-5-5, 18:59–20:03 UTC)

## Result
- Tested W736's spelling rule with a two-letter memory. Each letter has three spellings. A shared per-position
  shuffle turns any three-valued table of the letter pair j and j+1 places back (j = 1..6) into the spelling used.
  The test is W736's "two spellings agree exactly when their features agree" closure, now on the 6,724 rank pairs.
  It covers every book and every table, on the 12 rank traces.
- **The closure cannot test this rule.** 62 of the 72 eye cells pass the relaxed condition with checked witnesses,
  6 hit the search cap, and 4 are excluded (machine readers M F3 at j = 5-6, from the shared openings). The 16 header
  null packets and 40 random-head decks behave the same: 57 of 72 cells are "generic" and, with the openings dropped,
  nothing is excluded anywhere. A pair of earlier letters almost never recurs, so nothing chains. **Verdict by the
  fixed rule: UNCLEAR, but uninformative.**
- **The rule is in conflict with W765's same-position count for most readers (added check).** It must give two
  unrelated messages with the same letter at the same position the same rank at least one time in three, whatever
  the table. Kalevala plants then give 63-79 equal ranks at the 5th percentile (medians 84-100). The eyes give 51 / 56
  (SD on D9 / D) and 38-46 (rotating machines U1), all at random-deck level (58 and 42). Only the non-rotating
  machines (U0) stay open, because their count (69) is the same for every deck.
- Fork length on plants: at j = 1 a one-letter change is back in step within 4 glyphs 99.9% of the time, a
  four-letter change 8%, so the eyes' 4, 4, 4, 1 are easy for small j. Nothing was decoded or fitted; this does not
  cover plaintext with far fewer letter coincidences than natural text, or readers other than the 12 traces.

## Test as fixed before running
Written at 19:12 UTC, before any decision code ran on eye-derived rank traces. Before this point the eye data were
used only for panel lengths and the c0/c1/c2 heads of planted encodings (as in W736). Spec: `### W769` in batch 47
of `notes/work/IDEA_QUEUE.md` plus the batch 47 header (null packets, fork length). Read first: W736 (the one-letter
version, all 144 cells excluded by the agree-iff closure), W765 (clock-only SD-rank keys: NOTHING), W758F (fork
length is descriptive only), W745N (compatibility can be generic).

**Family G_j (what is tested).** Plaintext letters x_t, payload clock t = 0, 1, ... reset per panel, the same clock
stream in every panel (W679's common start). Each of 27 letters has three spellings with tags u = 0, 1, 2 (81 ranks)
plus one spare rank duplicating one letter/tag (82 ranks, W736's book shape). A feature of the two letters j and j+1
places back, H(x[t-j], x[t-j-1]) in {0,1,2}, any table on the 27 x 27 letter pairs, is permuted by a clock
permutation sigma_t of {0,1,2} shared by all panels at clock t: u_t = sigma_t(H(x[t-j], x[t-j-1])). The rank y_t is the
letter's spelling with that tag; the glyph is read from y_t by one of W736's 12 rank traces. j = 1 is the queue's
"previous two letters"; j = 2..6 are the queue's H(x[t-j], x[t-j-1]).

**Exact necessary condition (relaxation R_j, over every book, every spelling allocation and every table H).** Let
L(y) be the letter of rank y and F(y1, y2) = H(L(y1), L(y2)), a function on the 82 x 82 = 6,724 rank-pair nodes.
Any G_j encryption satisfies, for every panel p and clock t >= j+1: T(y_p[t]) = sigma_t(F(y_p[t-j], y_p[t-j-1])),
with T(rank) = its tag and tag counts exactly {27, 27, 28}. At one clock this is the agree-iff rule: for panels p, q,
T(y_p[t]) = T(y_q[t]) iff F(node_p) = F(node_q). R_j drops the requirement that F factor through letters, so
**excluding R_j excludes G_j; surviving R_j does not show that G_j fits.** Clocks t < j+1 are not used.

**Inputs and traces.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, checked
against `data/derived/trigrams.csv` by W736's loader; D9 and D replayed from 234899046 and checked against
`results/work/W671/deck.json`; the 12 W721/W736 rank traces {D9, D} x {SD c1, SD c3, M F2U0, M F2U1, M F3U0, M F3U1}
(W736's code, unchanged).

**Cells (menu).** 12 traces x j = 1..6 = **72 primary cells** (all constraints with t >= j+1), each also run in a
**late arm** (drop the openings: only clocks whose earliest position t-j-1 is at raw c25 or later), 144 decision runs
on the eyes.

**Method per run.** (1) Equality closure (union-find on 82 ranks and on the 6,724 pair nodes) to a fixpoint;
EXCLUDED if a tag class exceeds 28 ranks. Every closure exclusion is re-derived (a) by replaying the recorded union
chain from the raw traces (each step's premise found by direct scan) and (b) by a second, separately written
closure in the explicit sigma_t view (per clock, the map F class -> T class must be a well-defined injection), whose
full partitions must equal the first closure's. (2) If not excluded: branch-and-propagate search over T-class and
F-class colours (eq/neq on every constraint, tag counts exactly {27, 27, 28}), cap 2,000,000 nodes. FEASIBLE
(relaxation only) when a witness is found and passes a direct check from the raw traces (counts; per clock F -> T a
well-defined injection; sigma_t built explicitly and every event re-applied). A search-only exhaustion counts as
EXCLUDED only if confirmed by a second, independent route; otherwise it is UNKNOWN. Capped = UNKNOWN.

**Qualification (synthetic, must pass before the eye run).** (a) Tiny exhaustive: 480 packets on 4- and 7-rank books
(1-2 letters plus spare), 3-4 panels, 6-9 clocks, j = 1, 2, half legal plants and half random: closure + search must
agree with brute force over every balanced T and every sigma_t sequence, every witness must check, every closure
chain must replay. (b) Planted: 144 Kalevala packets (English EN27, Finnish FI27 = FI30 without Q, X, Z; 12 traces x
j = 1..6 per language) with the eye payload lengths, openings and the E1/W1 c37-49 and E4/E5 c38-40 copy runs, random
letter order, random book, random H on letter pairs, random sigma_t from all six permutations, spare used with
probability .5; encrypted through the trace encoders and re-read exactly. In both arms none may be EXCLUDED, and the
planted (T, F) must pass the witness check. (c) Negative/random: 72 random rank packets with the eye lengths and
openings (12 packets x j = 1..6), reported.

**Null controls (same code, batch 47 header).** 8 relabelled-glyph packets (one random bijection of the 83 glyph
values on every body glyph from c1 on, c0 kept; `random.Random(7691)`), 8 random-deck packets (D[0:74] and D9[0:74]
each replaced by a uniform permutation of the same cards, [74:83] fixed; `random.Random(7692)`), each through all 12
traces x 6 lags x 2 arms; plus W736's 40 random-head decks (20 per base deck, slots of 66 and 5 fixed,
`random.Random(736/737)`), both arms. Descriptive statistic per run: the largest tag class at the full fixpoint.

**Decision (fixed now; the queue's rule).** NOTHING if all 72 primary eye cells are EXCLUDED. If any primary eye cell
is not excluded, the verdict is UNCLEAR, the cell gets the relaxation witness check (no book, table or text is
fitted or read), and its eye status is set against the 16 header packets in the same cell: **generic** if at least
14 of 16 null packets have the same status, **eye-specific** if at most 2 of 16 do. A generic survival means the
closure cannot test the family there (W745N's trap); it is reported as such and is not support. No other statistic
decides.

**Fork length (descriptive, header).** G_j per trial with a random book, H, sigma_t and a shared spare bit per clock,
read through SD on D (c1); Kalevala passage, 20 shared letters, an edit of k = 1..4 letters at offset 20 (each a
different random letter), 60 shared letters after; 2,000 trials per language (EN27, FI27) x j x k (48 cells); median
X_4, share X_4 <= 4, share X_3 <= 1 (the eyes' one-glyph fork). Predicted: k + j + 1 changed positions at most from the
features, plus SD straddles; a one-glyph fork at k = 1 needs every following feature unchanged.

**Amendment at about 19:34 UTC, still before any eye run (the eye run started at 19:34:52).** The first planted-control run showed the Python search cannot
finish on real-text plants: five test plants (EN, SD c1 and M F2U0, j = 1, 2, 4) all stayed undecided at 20 s
(240,000-850,000 nodes; the planted witness exists and checks). Caps are therefore changed to: eye runs 2,000,000
nodes or 10 s per run; planted packets and random rank packets 300,000 nodes or 3 s; the 16 header null packets and
the 40 random-head decks run the closure only (closure-excluded or open, plus the fixpoint class size). The
generic/eye-specific labels compare **closure status** (closure-excluded or not) for eyes and nulls alike, so the
comparison uses the same code path. Everything else above is unchanged.

**Supplement S (added at about 19:36 UTC, after the first eye cells came back relaxation-feasible; not part of the decision
above).** W765 counted same-position equal SD ranks between unrelated panels (its "other" cells) and published the
eye values, 51 (D9) and 56 (D), against Kalevala bands with three spellings per letter of 70-116 (5th-95th
percentile). Under G_j two panels with the same letter at the same clock share a tag with probability at least 1/3
(exactly when the features agree), so G_j should give at least W765's three-spelling count. S measures it directly:
G_j plants built with W765's `plant_letters` (the eyes' opening tree and copy runs), EN27 and FI27, 100 packets per
language x j x deck (D9, D), SD frame c1, scored by W765's `stats_one`; the eye counts are recomputed by the same
code and must equal 51 and 56. Rule fixed now: if every band's 5th percentile is above the eye count of its deck,
G_j on Kalevala-like text read through SD on the deal is in conflict with the eyes (the same kind of statement as
W765's, for SD readers only); otherwise S is inconclusive. S does not change the verdict rule above.
**S-M (added at about 19:50 UTC, after S's SD result, before running).** The same count for the W701 machine readers
(M F2/F3 x U0/U1 on D9 and D). Under M the trace rank is the cipher's rank itself, so plant bands depend only on the
frame start (100 packets per language x j x start). Eye counts recomputed with W721's `y_machine` on W765's "other"
cells; nulls: 199 head-permuted decks and 99 relabelled packets. Same rule: conflict for a reader if every plant
band's 5th percentile exceeds the eye count; inconclusive otherwise.

**Rules.** No fitted Eye recovery, no inferred text, no gate. At most two heavy processes; child processes killed
before finishing. Exact paths only; the private Finnish fixture is never touched.

## What was run
Python 3.12 (Windows), at most two of my processes at a time; none left running. Scripts in
[scripts/work/W769](../../scripts/work/W769/) (they import W736's `w736lib.py`, which imports W721's `w721lib.py`;
the supplements import W765's `w765lib.py` and need `W765_DATA` pointing to a folder holding `messages.json`,
`trigrams.csv`, `deck.json` (W671) and the two Kalevala texts as `kal_en.txt` / `kal_fi.txt`). Receipts in
[results/work/W769](../../results/work/W769/). Order: `tiny.py`, `fork.py`, `controls.py EN` / `controls.py FI`,
`eyerun.py eye`, `supp.py`, `eyerun.py relab|rdeck|rhead`, `supp_m.py`, `summarize.py`. Set `W769_OUT` to an output
folder. Seeds: 7690 (tiny), 769/770 (plants), 7691 (relabelled), 7692 (random decks), 736/737 (random-head decks),
7693 (fork), 7694 (S), 7695-7697 (S-M).

**Menu.** Primary 12 traces x j = 1..6 = 72 cells, plus 72 late-arm runs (144 eye runs). Nulls: 16 header packets x
144 = 2,304 runs (3 SD c1 runs unreadable in relabelled packets: the relabelled c1 glyph was B[0], the deleted
first predecessor), 40 random-head decks x 72 = 2,880 runs. Plants: 144 packets x 2 arms; 72 random rank cells; 480
tiny cases; fork 48 cells x 2,000 trials; S 24 bands x 100 plants; S-M 24 bands x 100 plants, 199 + 99 nulls.

**Operational notes (pre-eye).** (1) The first planted-control run used a 300,000-node search cap with no time cap;
real-text plants stayed undecided for minutes per cell, so it was stopped (no output kept) and the time caps in the
amendment were set before the eye run. (2) A plant sanity check wrongly treated c0 = c1 as a forbidden double (in
SD c1, c1's predecessor is B[0], not c0); it stopped two control runs and one S run before any result. The check was
changed to start at c1 and the runs were redone. (3) The null runner first crashed on the unreadable SD c1
relabelled traces; they are now recorded as unreadable ("topread"), as the M top reads already were.

## Results
### Qualification
- **Tiny exhaustive** ([tiny.json](../../results/work/W769/tiny.json)): 480 cases (4- and 7-rank books, 3-4 panels,
  6-9 clocks, j = 1, 2; 240 legal plants, 240 random). Closure + search agree with brute force (every balanced T,
  every sigma sequence) in 480/480. 411 are feasible, including all 240 plants; 69 are excluded (64 by the closure,
  5 by the search). Every witness checks and every closure chain replays.
- **Planted packets** ([controls_EN.json](../../results/work/W769/controls_EN.json),
  [controls_FI.json](../../results/work/W769/controls_FI.json)): 144 packets, 288 runs. **0 excluded**, the planted
  (T, F) passes the witness check in 288/288, 1 witness found, 287 undecided at the 3 s cap. Largest forced tag class
  at the fixpoint: full arm 4-23 (never above 28, as it must be), late arm 2-19.
- **Random rank packets with the eye openings** (72 cells): 9 excluded (j = 5: 3, j = 6: 6; chains replayed),
  57 feasible with checked witnesses, 6 undecided.

### Main test on the eyes ([eye.json](../../results/work/W769/eye.json), [summary.json](../../results/work/W769/summary.json))
| | excluded | feasible (relaxation, witness checked) | undecided (10 s cap) |
|---|---:|---:|---:|
| Primary, 72 cells | 4 | 62 | 6 |
| Late arm (from c25), 72 runs | 0 | 63 | 9 |

- **Excluded cells:** D9 M F3U0 j = 6 and D M F3U0 j = 6 (tag class 29), D M F3U1 j = 5 (31) and j = 6 (30). Every
  chain replays from the raw traces and the second closure gives identical partitions. They come from the openings:
  for lag j the first j positions after each split share their history, so their differing ranks must share a tag.
  The late arm excludes nothing.
- **Undecided:** D M F2U1 j = 1, 2, 3, 5, 6 and D M F3U1 j = 1 (forced classes 3-26).
- **Against the nulls (closure status, same code):** 57 primary cells generic (at least 14 of 16 header packets
  agree with the eyes), 14 mixed (j = 4-6, where the openings exclude 2-9 of the 16 nulls), 1 eye-specific (D9 M
  F3U1 j = 6: eyes survive at class 26 while 13 of 15 nulls exceed 28; one cell of 72, not followed up). The late arm
  is generic in all 72 runs: no null packet and no random-head deck is excluded there either.
- Exclusion rates by lag (primary): j = 1-3 eyes 0/36, header nulls 0/567, random-head decks 0/720; j = 4: 0/12,
  10/189, 19/240; j = 5: 1/12, 35/189, 49/240; j = 6: 3/12, 95/189, 126/240. The eyes are excluded slightly less often
  than the nulls; descriptive only.
- **Why it is weak:** W736's closure worked on 82 rank nodes, which recur all the time. Here the nodes are 6,724 rank
  pairs; outside copied text a given pair appears about once, so forced equalities almost never chain. On plants the
  forced tag classes stay at 4-23 because they are the true tags. Random ranks with the same openings pass up to
  j = 4 just as the eyes do.

### Fork length on plants ([fork.json](../../results/work/W769/fork.json); SD on D, c1; 2,000 trials per cell)
Median X_4 (share X_4 <= 4), English; Finnish within 0.03 of these shares:

| j | k = 1 | k = 2 | k = 3 | k = 4 | P(X_3 <= 1), k = 1 |
|---|---|---|---|---|---:|
| 1 | 3 (99.9%) | 4 (77%) | 5 (27%) | 6 (8%) | 6.8% |
| 2 | 4 (76%) | 5 (24%) | 6 (8%) | 7 (3%) | 7.2% |
| 3 | 5 (24%) | 6 (9%) | 7 (3%) | 8 (0.7%) | 21% |
| 4 | 6 (27%) | 7 (9%) | 8 (3%) | 9 (0.7%) | 68% |
| 5 | 1 (77%) | 8 (27%) | 9 (8%) | 10 (2%) | 67% |
| 6 | 1 (99.9%) | 2 (79%) | 10 (28%) | 11 (8%) | 67% |

Up to k + j + 1 positions can change from the features, plus chains of SD straddles. For j >= 4 a one-letter
change splits into the changed glyph and a second burst j places later. With only four forks this cannot exclude
anything (W758F).

### Supplement S: same-position equal ranks, SD readers ([supp.json](../../results/work/W769/supp.json))
W765's code reproduces the eye counts on its 3,514 "other" cells: **51 (D9), 56 (D)**; W765's random-deck null was
mean 58 [45, 73]. G_j plants (100 per band), K_rank 5th percentile / median:

| | EN j = 1..6 | FI27 j = 1..6 |
|---|---|---|
| D9 | 70-78 / 93-98 | 65-70 / 86-92 |
| D | 70-76 / 94-98 | 66-72 / 85-90 |

Every band's 5th percentile is above the eye count of its deck: **conflict by the fixed rule.** 2 of 2,400 plants
reach the eye count (both Finnish, D). The bound holds for every table, not just random ones. Two unrelated panels
with the same letter at the same clock share a tag exactly when their preceding pairs have the same H value. For
independent preceding pairs that probability is the sum of the squared masses of the three H classes, at least 1/3.
A random table gives about 1/3, the smallest value possible. The book cannot help, since equal letter and tag means
equal rank. So G_j gives at least W765's three-spellings count (70-116), and the eyes sit at random-deck level.

### Supplement S-M: machine readers ([supp_m.json](../../results/work/W769/supp_m.json))
| reader | eyes D9 / D | head-permuted decks mean [2.5, 97.5] | relabelled packets mean | plant 5th pct (EN / FI) |
|---|---|---|---|---|
| F2U1 | 38 / 44 | 42.3 [28, 62] | 41.0-41.7 | 75-79 / 63-72 (start c3) |
| F3U1 | 40 / 46 | 42.8 [28, 63] | 41.3-41.8 | 73-78 / 65-72 (start c1) |
| F2U0, F3U0 | 69 / 69 | 69 for every deck | 69 for every packet | 73-79 / 63-72 |

Rotating machines (U1): **conflict** (every band's 5th percentile 63-79 is above 38-46). Non-rotating machines (U0):
the count is 69 for every deck and every relabelling, so it carries no deck information. Finnish bands reach 69
(5th percentiles 63-72), so U0 is **inconclusive**.

## Limits
- The main test is a relaxation: F on rank pairs need not factor through letters. Surviving it shows nothing, and
  here it is generic. The full family (letters, table, book jointly) was not searched; it has far more freedom
  (729 table entries) than W736's one-letter feature.
- 6 primary and 9 late eye runs are undecided at the 10 s cap; the planted runs were almost all undecided at 3 s.
  Neither affects the verdict.
- S and S-M rest on natural-language letter coincidences (Kalevala English and Finnish, about 1 in 15). Plaintext
  whose letters coincide much less often (near-uniform symbols, or heavy use of rare letters) would lower the count.
  They also assume unrelated panels' preceding pairs are independent, and cover SD on D9/D and the four W701 machines
  only. U0 machines stay open. Tag choices that differ between panels (a panel-dependent sigma) are not covered.
- The FI book is FI27 (Q, X, Z treated as spaces) because 30 letters x 3 spellings do not fit 82 ranks.
- No fitted key, book, table or text; no recovery gate.

## Next
1. Apply W765's same-position count as a quick screen to every queued rule where one letter at one clock gets one
   rank with probability at least 1/h, with the eyes needing h of roughly 5 or more. That is impossible with 27-30
   letters in 82 ranks, so the screen closes any such rule on SD/U1 readers. Settle U0 by building a deck-sensitive
   statistic for it first (about 30 minutes).
2. The lag-echo pattern (a one-letter change that comes back after j glyphs as a second burst) could be checked
   against the E4/E5 multi-fork window c21-42. That needs a pre-registered model with a fixed lag, since W744's
   coincidence bound already covers tables looking back 4-7 letters (about 40 minutes).

WORK_SUMMARY id=W769 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=64
