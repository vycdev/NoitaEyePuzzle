# Step 2015 shortlist and test rule

All clocks index the body after dropping the leading frame glyph. A space emits
at its clock, then advances once and applies a fixed 16-position permutation.
Every ordinary letter advances once. Scores use glyph equality only. The
published 246 aligned pairs in the repaired step 2013 geometry constrain the
practice source and shuffle. The scorers use the opening tree and message
lengths. They take no window relabellings, copy maps, readers or starting deck.

## 1. Short repeat bridges across a cell

Output one space score per eligible cell. For each distance 2 and 3, count
equal glyphs on pairs strictly bracketing the cell. Subtract the mean count for
the two equally sized sets of pairs at the same distance entirely to the left
and right. Divide each difference by the number of bracketing pairs. Weight it
by (1/83 minus the advance-only probability for the gap) and divide by the sum
of the absolute weights. Score cells with five positions available on both
sides. Higher scores favor spaces.

Without intervening spaces, a repeat at gap d with distinct endpoint tokens
requires their readers to differ by d around the cycle. Fix the first reader
at 0 and the second at d. Remove both sites and their neighbors. In a path of
length L, k separated sites can be chosen in C(L-k+1,k) ways. Convolving the
counts on the remaining paths and dividing by the total number of banks and
ordered reader pairs gives probabilities .018182 at gap 2 and .009764 at gap
3. Mixing the advanced positions with a sparse random permutation can pull
both rates toward the flat comparator 1/83. It suppresses excess distance-2
returns and supplies otherwise unlikely distance-3 ones. The comparator is
a proxy. Conditional zero-double moves and nonuniform or repeated source
tokens may change these rates. In an 11-card deck with readers 4, 2 and space
0, a 3-cycle with gather arrows 2←6, 6←3, 3←2, applied at the middle
clock, breaks the distance-2 return from reader 4 to reader 2 and creates a
distance-3 return between the same two readers. The pilot checks transfer
without inspecting any labels.

Ledger check. Steps 1948 and 1951 grade same-clock return ties across forks.
Step 1970 compares cross-body gap distributions up to 24. Step 1904 compares
lag-83 bands and lag flanks. This is within one body at distances 2 and 3,
compares time flanks at the same distances and scores the individual strictly
interior cell. Step 1981's support rank uses already supplied space times.
Steps 2011 and 2013 impose literal-copy transport constraints. None uses this
local contrast to flag a withheld space. About 9 scalar equality tests per
eligible cell, O(total cells), budget 0.1 CPU s per sheet for scoring.

## 2. Same-clock overlap drop

Output one space score per eligible cell. For a target body at t, keep peers
that have already forked strictly before t-1 and have glyphs at t-1 and t+1.
Use the lowest body index for each peer prefix still shared through t+1.
Average the equality indicator with each peer at t-1 minus its indicator at
t+1. Both comparisons use aligned clocks. Higher values favor a space at t.
The cell receives no score when these clocks or peers are unavailable.

If two decks and the two reads are aligned after an ordinary update at t-1,
a move in just one body at t breaks equality at every common next reader in
the support. Uniformly probing a common next site gives a break probability
of 16/83 from equal advanced decks, with probability zero for two pure
advances or identical space moves from those same decks. Real peers already
past a fork can differ in deck contents, source and their own space updates.
The score estimates the directional imbalance between lost and gained overlap.

Ledger check. Step 1988 counts a masked post-fork profile to classify whole
laws. Steps 1948 and 1951 detect return ties for downstream reuse. Facts 144–147
and step 1961 compare returns, holds and fixed marked glyphs. This test takes a
local time difference for each cell, averages directional peer votes and grades
the cell against its hidden space flag. It never asserts a return tie. It also
uses neither relabelled windows (1944, 1952, 1953, 1955) nor any placements
from opening-schedule enumeration (1980). About 16 scalar equality tests per
eligible cell plus peer selection, O(bodies × total cells), budget 0.2 CPU s
per sheet for scoring.

## 3. Glyph phase fragments

Output a score per glyph. In each body list its observation clocks and
reduce them modulo 83. Grow a segment until two different residues in it
are cyclic neighbors, then start a fresh segment at the new observation.
Count the forced cuts across bodies per glyph and divide by its total
number of consecutive-observation intervals (zero when unavailable).
Higher values favor frequently displaced cards. A candidate truth set
would be the 16 glyphs with the most physical displacements across the
sheet, splitting any cutoff tie fractionally. The position support is
fixed and the physical glyphs on it change over time.

If a glyph receives only advance from one observation to the next, its
reader at clock t is (q-t) mod 83 for a fixed phase q. A segment containing
neighboring residues would need neighboring readers, violating the bank
premise. The valid-segment property is hereditary, so greedily taking the
longest valid prefix minimizes cuts. Each cut comes with a conflicting
pair in its own disjoint update interval. In an 11-card toy, observing
one glyph at clocks 0 and 10 forces a phase change between them. A move
can change a phase by 0 modulo 83 over several intervening events.
A jump only creates an observable cut at suitable later reads.

Ledger check. Step 1961 counts distinct labels one clock apart across
opening forks for a fixed-identity support hypothesis. Step 1904 scans a
cross-body distance band and step 1981 ranks support positions with space
times supplied. Here the evidence is per-glyph, within a single body,
and the cut count uses disjoint interrupted trajectories, including
observations separated by a whole turn. No test of return-band excess,
hold, relabel persistence, starting order, digit symmetry or window map
is involved. Sorting is unnecessary on chronological input, but tracking
a separate residue set and cuts per glyph and body has higher setup and
memory cost. Budget 0.3 CPU s per sheet. This third candidate is recorded
for the ledger and is outside this run's pilot.

## Frozen pilot and Eye reading

Run candidate 1 first. Run candidate 2 once, with its own disjoint source,
key, and shuffle seeds, only if the first fails and at least 4,500 measured
awake seconds remain. Eligibility and ranking rules stay fixed. Candidate 1
uses a separate four-sheet correctness cohort and eight fresh pilot sheets
(two draws per edition, four English and four Finnish). Candidate 2 uses
the same design with a disjoint seed namespace. Retain all draws in order.

The step 2011 held-out editions supply held-out prose. The step 2011
source projection enforces the opening tree, repaired copies and 1–12
letter English / 1–16 letter Finnish word limits. For each plant use the
same source with a separately drawn zero-double W4 key, and reuse its own
exact starting deck and bank with the space move deleted. Reorder the
plant's glyphs in each message outside protected openings and copy cells,
taking the first count-preserving permutation with zero doubles. Grade
all controls against the same plant flag schedule. For physical plants
and controls, verify both the original pulls and an independent glyph
position replay. The shuffle has the donor labels for grading.

Use mean within-sheet ROC AUC with tied pairs counted as half. Grade one
representative of each shared opening position and exclude explicitly
unscored edges. A pass requires mean plant AUC ≥ .70, at least 4/8
plants at .70, each control mean in [.45,.55], and at most 1/8 sheets
at .70 in each control arm. Use the scores as printed by the frozen
scorers. Do not change direction, weights, eligibility, or margin.

If either passes, confirm the published CSV's Git blob from metadata,
open the CSV once, verify the bytes against that blob and parse the
nine published body streams after removing their leading frame cells.
Apply only the passing score, once. Report the root mean square of
eligible scores and each of its descriptive ranks versus the eight
pilot sheets in each control arm. This label-free summary compares how
much the score varies around zero. AUC requires space labels and is
unavailable on the Eyes. Write `st2015_candidates.json` with nine score
arrays, explicit missing values, lower indexes matching the existing
body order, and the control comparisons. A later practice step can use
the scores to prioritize legal K18 schedule guesses for cc1976-v1 after
supplying the move. Score values are soft preferences. This exploratory
action calls no reader and has no bearing on the recovery gate. If neither
passes, record the stop with zero raw Eye reads.
