# W738 — Make both lookup tables agree across a letter’s spellings (Claude Opus agent, claude-opus-5-5, 12:28–14:20 UTC)

## Result

I tested whether W713's ten unresolved two-table cases (an earlier letter's bit chooses which of two tables sets the
spelling tag) still fit once every spelling of a letter must share that bit and both table entries.
The frozen branch search ran out of time in all ten: the new partner rule never pruned anything before W713's old rule did.
Re-posed exactly as SAT problems (two independently written encodings, two solvers, checked on 164 brute-force cases and
15 planted full-size packets), **all five two-spellings-per-letter cases are impossible**, but only with 20 minutes per
solve (142-310 s each), more than the spec's budget; the five three-spellings cases stayed undecided at 20 minutes.
No case came out possible, so there is no table or text to read. This does not close the ternary cells, other table
rules, other machines or general homophones.

## Test as fixed before running

Fixed 2026-12-14 12:38 UTC, before any eye cell was run. Tier 1 exact necessary-condition test over a declared
family; no fitted key, no plaintext search, no gate. Spec: [W738 in the queue](IDEA_QUEUE.md) (renumbered second
"W730" of batch 41). Builds on [W713](WORK_W713.md) follow-up 5 (two arbitrary tables: 22 excluded, 10 capped) and
follow-up 7 (grouping constraints).

* **Inputs and machines.** W713's own packet builder (`scripts/work/W713/frames.py`, W701 rank reader) on
  `data/derived/messages.json` cross-checked against `trigrams.csv`, the W671 deal (D9 after nine swaps, D after 82).
  At payload clock t read slot r of the card, reject r=0, rank y=r-1, swap r with slot 0, U1 rotate slots 1..82 left
  by r. F2 starts at c3 with card 5 swapped to slot 0; F3 starts at c1. The ten cells are exactly W713's capped
  two-table cells: D9 F2 U1, D9 F3 U1 (q=2,3; lag 1,2) and D F3 U1 lag 1 (q=2,3).
* **Family (fixed).** q=2: 41 letters x 2 tags = 82 ranks. q=3: 27 letters x 3 tags plus one spare spelling of one
  letter (a quartet holding all three tags, one repeated). Unknown letter grouping of the 82 ranks, unknown binary
  selector P(letter), two unknown tables H0,H1: letters -> GF(q), unknown tag T(rank) in GF(q), unknown key k[t]
  common to all panels. For every panel and t>=2: T(y[t]) = k[t] + H_b(y[t-3+j]) with b = P(y[t-j]), j = lag 1 or 2.
  Different letters may share a profile (P,H0,H1). Within a letter P,H0,H1 are identical and the tags are
  {0,1} (binary) or {0,1,2} (triples; the quartet has all three plus one repeat).
* **Method (exact, necessary conditions only).** Equivalent statement used: a grouping exists iff, for every profile
  class (P,H0,H1), the tag counts are equal (binary) or equal except for exactly one class with one extra tag and at
  least one complete triple (ternary). Search: branch on P by rank in W713's order (most frequent selector first; first
  branch P=0 only, quotienting the global table swap). Keep the homogenised linear system of all decided events (key
  eliminated by differencing at each clock; a constant column ONE carries affine constraints). At every node compute
  the closure of these sound rules, each a consequence of the family:
  1. W713's rule: a set of ranks with forced-equal T larger than 41 (q=2) or 28 (q=3) is impossible.
  2. Binary: sum of H0 over all 82 ranks = 0, same for H1, sum of T = 1 (every letter contributes two equal profiles
     and tags 0,1).
  3. Partner test. Rank a's possible mate b with tag difference d (d=1 binary; d=1 or 2 ternary): P(a),P(b) not
     decided differently and the affine system {H0(a)=H0(b), H1(a)=H1(b), T(b)-T(a)=d, ONE=1} is consistent with the
     current system. Binary needs one candidate; ternary needs a +1 candidate, a +2 candidate and two distinct ranks
     among them (true for quartet members too). No candidate: prune.
  4. Forcing. If the only +d candidate of a is b, b is a's mate: add H0(a)=H0(b), H1(a)=H1(b), T(b)-T(a)=d and set
     P(b)=P(a) (adding b's selector events). If every +d candidate has the same decided P, a gets that P.
  5. When all 82 selectors are decided: binary needs an even number of P=0 ranks and adds sum over P=0 ranks of H0,
     H1 = 0 and sum of T over P=0 ranks = (n0/2) mod 2; ternary needs n0 mod 3 in {0,1}.
  6. An affine contradiction (ONE forced to 0) prunes.
  A node surviving with all selectors decided is a **leaf**: then decide exactly by enumerating the affine solution
  set when it has at most 2^22 points (binary) / 3^14 (ternary), testing the profile-class balance; otherwise the
  leaf is UNKNOWN. *(Correction, made before the first run of any kind: the code uses 2^18 / 3^11 for speed. This only
  moves leaves between "decided" and UNKNOWN; no eye leaf was ever reached.)*
* **Success/failure rule.** A cell is EXCLUDED only if both traversals (below) close every branch with identical node
  counts and digests and no leaf survives. Any cap (10,000,000 nodes per cell, 30 CPU minutes per traversal over all
  ten cells), surviving leaf of too high dimension or traversal mismatch is UNKNOWN. A leaf that passes the exact
  check means this family is not excluded for that cell (no decoding is attempted from such a relaxation; the spec
  says retain no selector, group or text). Verdict NOTHING if all ten are excluded; UNCLEAR if some survive or cap.
* **Independent check.** A second traversal with explicit clock-key columns (no differencing), reversed rank order in
  every column block (so elimination pivots differ), and a partner test done by a separate rank computation; must
  reproduce node, closed and leaf counts and the digest exactly.
* **Controls (must pass before the eye cells are read).** (a) Tiny exhaustive: small m (binary m=4,6; ternary
  m=4,7) random packets, brute force over all groupings, tags, P, H0, H1; the solver must never exclude a feasible
  case and its leaf decision must be exact. (b) Full-size planted packets built exactly like W713's selector plants
  (Kalevala EN for q=3, EN and FI for q=2; random P and two tables per letter, running key, random spelling table
  incl. the spare, physical round trip through the machine) on all ten cell machines/lags: the search must not
  exclude any, and the planted selector must survive every rule. (c) Fixtures that pass only W713's rank relaxation
  (selector and tables drawn per rank, not per letter): report how many the grouping rules exclude.
* **Scope.** Exclusion is for this family on these ten seeded paths only. Respect W679 (one common start; the
  per-panel key k[t] is common and the machines start every panel from the same deck) and the E1/W1 rejoin (the
  equations are applied to all panels including the rejoined runs; nothing is dropped).

### Follow-up 1 — decide the same family exactly as one SAT instance per cell

Fixed 2026-12-14 13:05 UTC, after the primary traversal capped in all ten cells (the partner rule never fired before
W713's oversized-class rule, so the tree had W713's size). Same family, cells, inputs and success rule; only the
decision method changes. Uses the python-sat package already present in the repository's `.venv` (no installation).

* **Encoding A.** Boolean variables P, T, H0, H1 per rank and K per clock (q=3: one-hot over GF(3)). Each event
  T(y)-K(t)-[P(s)?H1(o):H0(o)]=0 as clauses guarded by P(s). Grouping as a permutation s of ranks: s(a)=b means b
  has the same P,H0,H1 and T(b)=T(a)+1 (exactly one out, one in per rank). For q=3 one spare rank z is left out of s
  and has a twin w with identical profile and tag. This is equivalent to the profile-class balance above: a cycle of
  s carries one profile with tags stepping by +1, so every class is balanced; conversely the true letters give such
  an s (pairs; triple cycles; the quartet minus one repeated spelling plus its twin). Symmetry breaking only by the
  exact gauges: P(r*)=0 for the most frequent selector (table swap), T(r0)=0 (key shift), H0(r0)=0 (common table
  shift).
* **Encoding B (independent check).** Written separately: q=2 uses an undirected perfect matching (one variable per
  unordered pair, exactly one partner per rank) instead of the permutation; q=3 uses the inverse permutation (the
  -1 mate) and encodes the spare/twin by a one-hot spare plus a one-hot twin with pairwise implications. No gauge
  fixing. Solved by a different solver (Glucose 4) than A (CaDiCaL 1.9.5).
* **Rule.** A cell is EXCLUDED only if A and B are both UNSAT. SAT in either means the family is not excluded for
  that cell; the model is then checked independently by direct replay (every event equation with one key per
  clock, and the grouping), and nothing (selector, groups, text) is retained or decoded. A solver timeout is
  UNKNOWN. Budget per encoding: 30 CPU minutes over all ten cells (180 s per cell, wall-clock interrupt). *(As run:
  a hard kill of the solver process at 180 s, because the in-process interrupt proved unreliable on the plants before
  any eye solve; see What was run.)*
* **Controls first.** The tiny exhaustive packets of control (a) (all 164) and the 15 full-size letter-level plants
  of control (b) must come out SAT/UNSAT exactly as brute force says (tiny) and SAT with a replay-verified model
  (plants) under both encodings; the 15 rank-level fixtures of control (c) are reported.

### Follow-up 2 — the same two encodings with a longer clock

Fixed 2026-12-14 13:48 UTC after Follow-up 1 (19 timeouts, one UNSAT in encoding B, no SAT). Identical encodings,
solvers, packets and rule; each of the 20 solves gets 1,200 s wall time (hard kill), all 20 in parallel. This exceeds
the spec's 30-CPU-minute traversal budget and is reported separately as a budget sensitivity run: a cell it settles
is reported as excluded "with a 20-minute-per-solve budget", not under the frozen budget.

## What was run

All work in a private folder, then copied to `scripts/work/W738/` (paths adjusted to the repository layout) and
`results/work/W738/`. Windows 11, Python 3.12, clang++ 21 (`-O3 -std=c++17`), python-sat 1.9.dev17 from the
repository's existing `.venv` (CaDiCaL 1.9.5, Glucose 4). W713's `frames.py`, `controls.py`, `field.py`,
`replay.py` and W701's `w701lib.py` were used unchanged from origin/main; `frames.inputs()` re-checks all 1,036 values
against `trigrams.csv`, the row-pair reconstruction, the W671 deal file and every pairwise opening length.

```sh
d=scripts/work/W738; clang++ -O3 -std=c++17 $d/w738.cpp -o $d/w738.exe
python -X utf8 $d/tiny.py                 # (a) tree vs brute force      -> tiny_out.json (summary)
python -X utf8 $d/plants.py 20            # (b),(c) tree, planted        -> plants_out.json
python -X utf8 $d/eye.py 0 180            # primary traversal on eyes    -> eye_primary.json
.venv/Scripts/python -X utf8 $d/sat_run.py tiny          # (a) again: brute force + both tree traversals + SAT A/B -> sat_tiny.json
.venv/Scripts/python -X utf8 $d/sat_drive.py plants 180 30   # (b),(c) SAT A/B, hard kill -> sat_plants.json
.venv/Scripts/python -X utf8 $d/sat_drive.py eye 180 20      # Follow-up 1 on eyes        -> sat_eye_180.json
.venv/Scripts/python -X utf8 $d/sat_drive.py eye 1200 20     # Follow-up 2 on eyes        -> sat_eye_1200.json
```

* `w738.cpp` is the branch-and-closure search (primary and audit traversals in one file, selected by a flag). The
  audit traversal keeps explicit clock-key columns, reverses rank order inside every column block, tests forced
  T-equality by row reduction and tests partners by inserting the three candidate rows into the echelon form, instead
  of the primary's functional span test.
* `satenc.py` holds encodings A and B and the independent model replay `verify()` (one key per clock from the raw
  events and the profile-class balance). `sat_one.py` runs one encoding in its own process; `sat_drive.py` kills it
  at the time limit. A first SAT driver (`sat_run.py plants/eye`) relied on the solver's interrupt, which CaDiCaL did
  not honour (three plant solves ran 30 CPU minutes past a 300 s limit); those processes were killed and their
  partial run discarded unread. Only `sat_run.py tiny` (60 s limit, all finished) is used from it.
* Planted packets: the same generator as W713's selector plants (Kalevala English for q=3, English and Finnish for
  q=2; random P and two tables per letter, random running key, random spelling table with the spare, physical round
  trip through the machine), seeds 738000-738029, one letter-level and one rank-level packet per cell and language.


## Results

### Controls

* **(a) Tiny exhaustive, 164 packets** (binary m=4,6; ternary m=4,7; random and planted; both lags). Direct
  enumeration of every grouping, tag layout, selector and both tables (`w738lib.brute`) gives 137 feasible and 27
  infeasible. The tree search never excluded a feasible packet and never passed an infeasible one: 27 excluded,
  104 decided feasible at an exact leaf, 33 feasible ones left UNKNOWN at a leaf above the enumeration limit. Primary
  and audit traversals agreed on status, node, closed and leaf counts and digest in all 164. SAT encodings A and B
  each returned SAT on exactly the 137 feasible and UNSAT on exactly the 27 infeasible packets; all 274 models passed
  the independent replay.
* **(b) Full-size letter-level plants, 15 packets** (five q=2 cells x English and Finnish, five q=3 cells x English;
  15,297 characters). The planted selector survived every rule in both traversals with identical
  counts and digests in 15/15 (each reached a leaf whose solution set was too large to enumerate, so it ends UNKNOWN,
  never excluded; for q=2, 11-14 of the 41 letters are unused). The free tree search excluded none (11 node caps, 3 leaf-UNKNOWN,
  1 time cap). SAT: A and B both SAT on 15/15, every model replay-verified; longest solve 125 s (A on D F3 lag 1
  Finnish), median under 10 s.
* **(c) Rank-level fixtures, 15 packets** (selector and tables drawn per rank, which passes W713's relaxation only).
  The tree search excluded none within 300,000 nodes. SAT: binary 9/10 (A) and 10/10 (B) SAT with verified models,
  because the 22-28 ranks of unused binary letters never appear and are free to absorb the mismatch; ternary 2 UNSAT
  (A only) and 3+5 timeouts, none SAT. So the grouping rule has teeth when the alphabet fills the table (q=3), and
  little when many spellings are unused.

### Primary traversal on the eyes (frozen test)

| Cell (all two-table law) | events | nodes | closed | depth | status |
|---|---:|---:|---:|---:|---|
| D9 F2 U1 q=2 lag 1 | 991 | 754,688 | 377,338 | 26 | time cap |
| D9 F2 U1 q=2 lag 2 | 991 | 759,808 | 379,896 | 26 | time cap |
| D9 F2 U1 q=3 lag 1 | 991 | 235,520 | 117,754 | 25 | time cap |
| D9 F2 U1 q=3 lag 2 | 991 | 234,496 | 117,242 | 25 | time cap |
| D9 F3 U1 q=2 lag 1 | 1009 | 746,496 | 373,241 | 25 | time cap |
| D9 F3 U1 q=2 lag 2 | 1009 | 748,544 | 374,266 | 26 | time cap |
| D9 F3 U1 q=3 lag 1 | 1009 | 227,328 | 113,658 | 25 | time cap |
| D9 F3 U1 q=3 lag 2 | 1009 | 231,424 | 115,705 | 25 | time cap |
| D F3 U1 q=2 lag 1 | 1009 | 770,048 | 385,017 | 25 | time cap |
| D F3 U1 q=3 lag 1 | 1009 | 229,376 | 114,682 | 25 | time cap |

All ten hit the 180 s per-cell share of the 30-CPU-minute budget (4,937,728 nodes in all). Every closed node was
closed by W713's oversized forced-tag class (157 binary nodes earlier, by the affine sum rows); the new partner rule
**never pruned a node** (0 of 2,468,799 closed nodes). On these paths the H values stay loosely tied until the tag
projection has already collapsed, so the partner test is never the first to fail, and the tree is exactly as large
as W713's. Under the frozen rule all ten cells are **UNKNOWN**; the audit traversal was not run because a capped
traversal cannot give an exclusion.

### Follow-up 1 — exact SAT decision, 180 s per solve (frozen budget)

| Cell | A (CaDiCaL) | B (Glucose) |
|---|---|---|
| D9 F2 U1 q=2 lag 1 | TIMEOUT | TIMEOUT |
| D9 F2 U1 q=2 lag 2 | TIMEOUT | UNSAT (158.76 s) |
| D9 F2 U1 q=3 lag 1 | TIMEOUT | TIMEOUT |
| D9 F2 U1 q=3 lag 2 | TIMEOUT | TIMEOUT |
| D9 F3 U1 q=2 lag 1 | TIMEOUT | TIMEOUT |
| D9 F3 U1 q=2 lag 2 | TIMEOUT | TIMEOUT |
| D9 F3 U1 q=3 lag 1 | TIMEOUT | TIMEOUT |
| D9 F3 U1 q=3 lag 2 | TIMEOUT | TIMEOUT |
| D F3 U1 q=2 lag 1 | TIMEOUT | TIMEOUT |
| D F3 U1 q=3 lag 1 | TIMEOUT | TIMEOUT |

No cell returned SAT. Encoding B proved D9 F2 U1, q=2, lag 2 UNSAT in 158.8 s (1,261,232 conflicts), but encoding A
timed out on it, so by the two-encoding rule it is not yet excluded. All ten UNKNOWN under the frozen budget. For
comparison every letter-level plant on the same machines was found SAT in at most 125 s.

### Follow-up 2 — same encodings, 1,200 s per solve (budget sensitivity)

| Cell | A (CaDiCaL) | B (Glucose) | Verdict |
|---|---|---|---|
| D9 F2 U1 q=2 lag 1 | UNSAT (250.65 s, 786,308 conflicts) | UNSAT (310.11 s, 2,726,222 conflicts) | excluded (20-min budget) |
| D9 F2 U1 q=2 lag 2 | UNSAT (230.48 s, 692,784 conflicts) | UNSAT (142.52 s, 1,261,232 conflicts) | excluded (20-min budget) |
| D9 F2 U1 q=3 lag 1 | TIMEOUT | TIMEOUT | UNKNOWN |
| D9 F2 U1 q=3 lag 2 | TIMEOUT | TIMEOUT | UNKNOWN |
| D9 F3 U1 q=2 lag 1 | UNSAT (251.66 s, 886,683 conflicts) | UNSAT (294.25 s, 2,575,065 conflicts) | excluded (20-min budget) |
| D9 F3 U1 q=2 lag 2 | UNSAT (250.34 s, 741,501 conflicts) | UNSAT (305.5 s, 2,391,599 conflicts) | excluded (20-min budget) |
| D9 F3 U1 q=3 lag 1 | TIMEOUT | TIMEOUT | UNKNOWN |
| D9 F3 U1 q=3 lag 2 | TIMEOUT | TIMEOUT | UNKNOWN |
| D F3 U1 q=2 lag 1 | UNSAT (172.29 s, 564,867 conflicts) | UNSAT (256.16 s, 2,424,260 conflicts) | excluded (20-min budget) |
| D F3 U1 q=3 lag 1 | TIMEOUT | TIMEOUT | UNKNOWN |

**All five binary cells are UNSAT under both encodings and both solvers** (142-310 s per solve): no 41-letter
two-spelling table, selector and pair of tables reproduces the nine panels on D9 F2 U1, D9 F3 U1 (either lag) or
D F3 U1 (lag 1) with a shared running key. B's conflict count on D9 F2 lag 2 (1,261,232) is identical to Follow-up 1,
so the solver run is deterministic and only the wall time varies with machine load. A SAT solver that
answers UNSAT has ruled out every assignment of the encoded variables, so this is a complete decision, not a capped
search. **All five ternary cells timed
out in both encodings at 1,200 s** and stay UNKNOWN. No cell returned SAT, so no selector, grouping or text exists to
decode or read; nothing is retained.

Together with W713's 22 exclusions under the weaker rank-level relaxation, 27 of W713's 32 two-table cells are now
excluded; the 5 ternary U1 cells (D9 F2, D9 F3, either lag; D F3 lag 1) remain open.


## Limits

* Scope: the declared family only (one binary selector of the letter j back, two arbitrary tables of the letter
  3-j back, an additive key shared by all panels at each clock, equations from t>=2, one common starting deck per
  machine as W679 requires, all nine panels including the E1/W1 rejoined runs) on the five binary seeded U1 paths.
  W713's other machines and laws are as W713 left them.
* The binary exclusions rest on two UNSAT answers from independently written encodings run by different solvers
  (CaDiCaL 1.9.5, Glucose 4), not on a checked proof certificate (no DRAT checker is available locally). Both
  encodings reproduce brute force on all 164 tiny packets and find replay-verified models for all 15 planted packets.
* Budget: the frozen test (tree search, 30 CPU minutes) and Follow-up 1 (SAT, 180 s per solve) decided nothing. The
  binary exclusions come from Follow-up 2, declared before it ran, with 1,200 s per solve; each needed 142-310 s.
* The ternary five are UNKNOWN, not evidence for the family: the solver never found a model for them either. The
  rank-level fixtures show the grouping rule is weak whenever many spellings are unused (binary fixtures were SAT),
  so a pass in a sparse table would mean little.
* The tree method (`w738.cpp`) is sound on every control but, on these paths, no stronger than W713's relaxation;
  its audit traversal was only exercised on controls (matching in all 164 tiny and 15 planted runs).
* No decoding, no fitted key, no gate; nothing readable was sought or produced.

## Next

1. Settle the five ternary cells with the same two encodings and a longer clock (2 hours per solve, about 20 CPU
   hours on 10 cores in parallel; ~20 minutes of agent time), adding the exact sum rule (sum of each table over all
   ranks equals the spare letter's entry) as an extra constraint in A only.
2. Reuse the SAT encodings on W713 Follow-up 7's open grouped-lag question (eight additive lags from c25 with the
   true per-letter tables), which W713 could only bound by necessary conditions (about 60 minutes).

WORK_SUMMARY id=W738 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=112
