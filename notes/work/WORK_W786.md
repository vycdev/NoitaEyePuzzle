# W786 — Require all three spellings to share one letter-pair table (Codex worker, GPT-6, 2026-12-14 22:52:36–23:42:04 UTC)

## Result
All 864 settings fail. Different spellings of the same earlier letter pair can demand incompatible table entries.
With opening constraints removed, every setting still has at least two contradictions on disjoint rank positions.
Keeping the proposed pools, even a freely chosen shared shuffle at every clock fails on the full messages.
Keeping the prescribed clocks, even arbitrary pools and a freely placed spare fail.
Allowing both freedoms together remains open. No text was recovered.

## Test as fixed before running

Fixed before testing any Eye ranks. All panels have been exposed. This is a decision about anonymous
spellings, with no attempt to recover a key or read letters. [W736](WORK_W736.md) tested a one-letter
feature. [W769](WORK_W769.md) let *each rank pair* have its own feature, and let every clock have
its own arbitrary permutation. Most cells survived. [W688](WORK_W688.md) motivates three possible
continuations. Targeted searches for those IDs, pools, rank pairs, letter-pair tables and tag shuffles in
`notes/IDEAS.md` and `data/research-map.json` found older cyclic, reshuffled and recency pools,
no matching test. Here each *pool pair* must share a single feature, and the clock is specified.

* Rebuild E1,W1,E2,W2,E3,W3,E4,W4,E5 from the base-five digits in
  `data/derived/trigrams.csv` against `data/derived/messages.json`. Check the
  rounded descending deal of 0..82 from 234899046 against `results/work/W671/deck.json`, c0 in slots 74..82, 66,5
  and the opening tree. Keep earlier fields intact. Reset at c1 or c3 in each panel. Use W736/W721
  stable deletion (SD, initial predecessor B[0] or 5) and moving readers (M, initially swap 5 to top
  for c3, read slot r>0 as r−1, swap with top, rotate tail left by 0 or r for U0 or U1).
  F2 means c3 and F3 means c1. Replay independently by positions and forward encoders.
* Matched deck and state pairs D9/1465118639, D/278659395 and D/1914101305 (singleton included).
  Each draw first advances s ← 16807s mod p, p=2147483647, and R(n) rounds (n−1)s/p to nearest.
  Coordinates for rank r<81 are r or its position in a fresh identity of 81 shuffled by R from this
  stop, i=80 down to 1. Only the latter consumes these 80 calls. Group coordinates by quotient on
  division by 3 or remainder mod 27. Reset the resulting stream per panel. Every clock from t=0
  shuffles 0,1,2 with R(3), R(2), then spends R(2) unconditionally. Use the list or its inverse
  throughout. The spare draw imposes no restriction. Rank 81 copies both pool and tag of one of
  ranks 0..80, either spelling allowed on each use.
* Test 3 stops × 6 readers with frames × 2 coordinate orders × 2 partitions × 6 lags × 2 directions
  = 864 cells, each covering 81 duplicate choices. For j=1..6 and t≥j+1 require
  T(y[t])=σ_t(H(pool(y[t−j]),pool(y[t−j−1]))) for any shared ternary table H.
  Earlier choices are free. Every triple must use each tag exactly once. Eliminate H by linking
  repeated inputs with σ_new ∘ σ_old⁻¹ on output tags. Intersect cycle fixed points, then solve
  remaining component colors with the triple constraints. Independently enumerate the six orders of
  each triple with explicit shared H constraints. An impossibility on events avoiding rank 81 covers
  all 81 choices at once. Otherwise enumerate owner and duplicate. Record first contradiction
  certificates where possible. Reconstruct H and replay every survivor in memory including framing.
* Compare to unfactored ordered **rank** pairs on the same clocks, with W769 tag totals 27,27,28
  in any order (432 cells as partition no longer matters). Also retain the given triples and spare
  in a middle comparison changing only the table inputs. No statistical selection. Same decision
  menus on 8 global body relabellings (c0 unchanged) and 8 random heads (slots 74..82 fixed).
  Record unreadable initial top hits separately.
* Qualify first on tiny exhaustive books, planted and random, including conflicting cycles. Make
  72 W769-style packets per language (12 traces × 6 lags, cycling continuations/layouts/directions)
  from the two repository Kalevala texts, W736 normalization EN27/FI27. Copy W769 openings and
  short runs. Use random tag orders, H and spare, require visits to both twins and different rank
  spellings of a repeated pair. Check true settings, decisions and exact replay. Test inconsistent
  cases too. Use random streams labelled by 786 and arm. For descriptive X₄, use 2,000 passages
  per language and edit size k=1..4 per lag, shared 20-letter start and 60-letter continuation.
  Rotate through clock/layout choices, compare SD,U0,U1 on the same edits with shared spare draw.
  Report median and share returning within four, censor beyond 40 per batch 47.
* Cap each decision traversal at 1,500 CPU seconds total. Count a negative only with both proofs.
  A cap, failed check or disagreement leaves that scope UNKNOWN. NOTHING only with all grouped
  cells excluded. A checked survivor leaves attribution UNCLEAR. The comparison arms and edit
  statistics cannot promote a result. No language scoring or recovery gate.

### Follow-up 1 — Free clocks and removal of openings

Fixed during the null runs, before seeing the Eye decisions. W769 left most cells open with arbitrary
shared clock permutations. Keep W786's four partitions at each matched stop but allow **every**
sequence of ternary permutations shared between panels. This includes any clock stream independent
of the message. Keep all other freedoms including arbitrary H. Merge aliases for the unshuffled
D partitions at the last two stops. Compare the full test with requiring only events for which
the older input is at raw c25 or later, retaining the original reader state. This removes direct
opening constraints. Also check the original fixed-clock menus with that cut. For free clocks,
test all 6 lags per distinct reader and partition. Use the same 16 null packets. Count a negative
only with a verified forced-equality contradiction or two exact decisions. At one clock, output
tags agree iff input-pair features agree. Close these implications in both directions. Two
different ordinary ranks of one triple forced equal suffice. Skip events involving the spare
for a common proof first, else test its 81 possible twins. Check each failure independently
using the per-clock bijection condition. If needed, decide remaining choices by exhaustive tag
and feature search, verifying survivors by explicit permutations. Check on tiny books and full
plants with arbitrary permutations. Same caps and UNKNOWN rule. Report separately. These
additional decisions cannot change the primary criterion.

**Follow-up 1 implementation detail.** The first nulls leave some cases open under equality
alone, especially after c25. Before running the complete free-clock decisions, set a 2 CPU second
per solver per subcase limit within a 400 CPU second aggregate per native traversal. Check
the cumulative time with the preliminary closure pass against the original per-route cap.
One route branches on tag classes and colors the feature graph, the other explicitly branches
with domains for the six clock permutations. The first fixes tag names by one triple, the
second also fixes a clock permutation by renaming H. These independent renamings preserve
existence. A failed trial with rank 81 omitted is a universal rejection. A pass there requires
testing its possible twins until a solution or exhaustion. Only two conclusive matching results
count. Incomplete closure is not a pass.

**Follow-up 1, additional proof check.** The complete traversal is spending
substantial time on the first null packet. Add a shorter necessary-condition
proof for free clocks on the same full and late menus. Ignore all events
involving rank 81. Assign tag names by an anchor triple. Every other rank
must agree with one of those three tags. Branch only on such equalities,
propagate implications, and count a rejection only if *all* branches force
two members of some ordinary triple equal. Replay the proof by a separate
implementation using explicit pairs of coincident-clock visits. No feature
coloring at leaves in this check. A surviving leaf or a cap gives no
conclusion. This leaves any original caps recorded separately. Test tiny
and full controls and the 16 null packets. Limit this additional proof
to 120 CPU seconds per route and keep total free-clock times within the
original 1,500 per route.

For the additional check, omit singleton H entries in the generator and retain
them in the verifier. Limit a single search to 0.075 CPU seconds. Run the full
menu on all controls then the Eyes. For the late menu run the first relabelling
and random head before the Eyes and then the others, preserving the cap.

### Follow-up 2 — Remove the pool layout altogether

Fixed after 431/432 balanced rank-pair exclusions and one checked relaxation survivor
(D after the singleton, SD c3, 80 extra draws, j=1, inverse). Keep the 432 streams and readers
but allow **any partition** into 27 triples and one duplicate. Also try freeing which rank is
the duplicate. The balanced failure already suffices wherever it occurred. For remaining cells,
two ranks that share a letter force equal features for every observed pair differing only by
substitution of these ranks, in either argument. Add those implications to the raw rank-pair
test, and require three distinct tags among regular spellings of a letter. If some rank
cannot belong to any admissible triple (or four-member pool), or an exact cover of such pools
is impossible, that excludes all layouts. Check independently by directly extending the raw
feature equations or enumerating supported color assignments. If necessary test interactions
between chosen pools and replay any complete witness. Use tiny exhaustive controls, W769-style
plants with random arbitrary partitions and the same null packets. Cap at 1,500 CPU seconds
per traversal, retaining UNKNOWN for unresolved layouts. This stronger scope is separate.

**Follow-up 2, cover stage.** The pair screen alone leaves at least 26 possible
mates for each rank in the one open Eye setting. Test a weaker necessary cover
first. Leave any one of the 82 ranks single without identifying its twin.
The rest must form 27 disjoint triples. A triple forces equality of every
observed feature in any joint row or column of its members, and every observed
feature in its 3×3 square. Between two chosen triples each ordered 3×3 block
must also be constant where observed. Tags in a triple must differ. Filter
triples, then branch on the rank with fewest surviving triples and allow at
most one singleton. Enforce all block equations along each branch. Empty
cover on this relaxation excludes every physical layout. Independently
check by an alternative representation of the tag equations and separate
cover traversal. A cover alone proves nothing about the spare. Run tiny
and arbitrary-book controls, then one surviving relabelling and random
head, the Eye case and the remaining null survivors. Treat each cap as
UNKNOWN. Keep CPU totals within the original limits.

For the cover traversal allocate 4 CPU seconds per case per route, 180 total
per route including controls. Try all singleton attachments if a cover is found.
Check 120 small free-layout cases against direct enumeration and 144 supplied
arbitrary layouts with unknown tags and table, with a permuted spare.

**Follow-up 2, rank 81 specifically.** The any-spare cover capped, leaving
9,581 individually admissible triples on the Eye case. Test arbitrary layout
with the queue's original spare position fixed at 81. Use the same raw
constraints, require a cover of 0..80, and defer triple order choices. The
first route propagates the supported root colors from every chosen triple
and demands a possible order in each remaining triple. The second uses
independent affine substitution, fixing any variable forced by the local
orders. Recheck all chosen triples when adding one. It is enough for
exclusion to show even this local relaxation has no cover. A complete cover
requires full orientation, spare and H checks for a positive. Run all same
menus and controls with the spare at the last rank. Limit 20 CPU seconds
per cell per route and 80 per route overall, account for the original
unsuccessful cover separately. Caps stay UNKNOWN.

**Follow-up 2, four-member pool.** The fixed-spare proof succeeded without
reaching an orientation leaf. Test a new necessary condition for the more
general any-spare case. In a valid four-member pool **every** member lies
in a valid three-member subset with three distinct tags. When branching
on the least-supported uncovered rank, choose a triple that contains it,
or attach it to an already chosen triple as the only fourth member.
At the first visit to a four-member pool the triple choice is always
possible, so these branches are exhaustive. Require all observed row,
column and selected block consequences of any attachment. Delay the
color choices as before. Use the same two representations, tiny exhaustive
and supplied-layout controls, then one null of each type, the Eye case
and remaining nulls. Any unresolved cell stays UNKNOWN. For cumulative
accounting put the slower affine traversal on the side with more CPU
remaining. Limit it to 120 CPU seconds and the forest to 24 seconds total,
including controls. This does not regrade the 4-second cover.

**Follow-up 2, independent enumeration audit.** Both equation routes found
the new four-member traversal empty on the Eyes but shared its branching
logic. Before the audit, require an additional standalone search that
explicitly lists all locally possible triples and four-element groups, with
no deferred fourth rank. Build groups from observed table entries, check
the individual tag choices, enforce constant rectangles between selected
groups and demand an exact disjoint cover with one four-element group.
No selection of a twin before branching. Use exhaustive tiny checks and
full-size known partitions before the target, and the same null menu.
Apply a 160 CPU second aggregate limit on the first side's remaining
budget, including controls. Check the first surviving case in each
null type up to 10 seconds, then the Eye case up to 100 and allow the
rest up to 10 each. This is a separate audit of a negative, without
regrading any capped run.

### Follow-up 3 — How many local exceptions would be needed?

Fixed after the two complete fixed-clock comparisons. A shared table could look
wrong because just a few visits use exceptional spellings. Measure a lower bound
that holds against **any choice** of the exceptional visits. Keep all 864 grouped
settings and start at the c25 cut to avoid using opening agreements. In each
setting take the first spare-free cycle contradiction in clock order. For each
of its events mark all three rank positions (the two inputs and output, panel
included). Remove *all* events touching a marked position, then repeat until the
remaining events have no such contradiction. Count the disjoint proofs. Each needs
a distinct bad visit, even if an exception can change an ordinary rank and thus
its two later uses. This models errors in the reader's rank sequence, not a wrong
physical glyph that could move a deck and spoil every subsequent read. Use the
unminimized proofs to keep the rule simple. Independently validate every counted
set by explicit feature propagation and disjointness. Use the same 16 null packets
and check that plants cannot yield a proof and one altered rank cannot yield
two. Report the minimum across settings, with no optimality claim or inference
from a null difference. This is a lower bound, even if construction stops early.

## What was run

Scripts are in [scripts/work/W786](../../scripts/work/W786/). Receipts are in
[results/work/W786](../../results/work/W786/). From the repository root, use Python 3.9.6 with
`-B` throughout. The installed Python lacked NumPy. W721's list-based readers need no matrix
calls, so `model.py` allows the import with an empty module if necessary. No installation.
Each random substream uses Python Random on the slash-separated string starting with 786,
then the arm and indices in the scripts. Use the same input paths as W736. Only the two
Kalevala books (`data/reference_texts/kalevala_english_pg5186.txt` and
`data/reference_texts/kalevala_finnish_pg7000.txt`), W671 deck.json and the public
message files are external data inputs.

1. `python3 -B scripts/work/W786/practice.py` checks the two solvers in `links.py` and
   `direct.py`. Then `fork.py` measures edit returns and `screen.py` runs the full comparison.
   `model.py` checks the clocks independently by modular powers and inverse-position swaps.
   Across the nine panels each c1 trace has 1,027 ranks and each c3 trace 1,009.
   Two of the three stops share D. Each of the 864 grouped cells covers all 81 choices
   of which regular rank to duplicate, or 69,984 settings before tag orders and tables.
2. Follow-up 1 uses `free_controls.py`, `free.py`, `late.py` and `complete.py`. Build the last
   script's helper with `mkdir -p generated/work_W786` and
   `TMPDIR="$PWD/generated/work_W786" clang++ -O3 -Wall -std=c++17 -fno-modules scripts/work/W786/clocks.cpp -o generated/work_W786/clocks`.
   `replay.py` checks the grouped proofs and `rank_replay.py` the raw-pair cycles independently from physical rows.
   For the additional proof use the same build command replacing `clocks.cpp`
   with `verify_tree.cpp` and the output name with `verify_tree`, then run `tree.py`.
3. Follow-up 2 runs `arbitrary.py` after the primary comparison. Using the same compiler flags
   and directories as above, build `cover.cpp` to `cover`, again with `-DFIXED` to `fixed`,
   and with `-DFOUR` to `four`. Run `cover.py`, `cover.py --fixed`, then `cover.py --four`.
   Finally build `explicit_groups.cpp` to `explicit_groups` and run `explicit_groups.py`.
   Keep assertions enabled throughout. Compiled programs only exchange numbers with
   their Python drivers. No executables are part of the receipts.
4. Follow-up 3 uses `exceptions.py`. Run `check.py` to compare receipts. The short check
   of all main negative proofs uses `python3 -B scripts/work/W786/replay.py` with
   the two cell files and messages.json. It does not import the decision programs.

### CPU accounting

The decision budgets include all 16 null packets. The table gives CPU seconds
rounded from the receipts. The two numeric columns track the
two traversal budgets. The four-member pass charges affine substitution
to the first as specified. The separate physical replays and last enumeration
audit also count on that side.

| Calculation | First | Second |
|---|---:|---:|
| Fixed clocks, full | 66.73 | 27.55 |
| Fixed clocks, cut | 40.06 | 33.48 |
| Physical replays | 6.49 | — |
| Free-clock equality | 225.78 | 705.21 |
| Free-clock complete search | 400.06 | 400.06 |
| Free-clock branch proofs | 119.02 | 29.59 |
| Pair support for arbitrary pools | 8.41 | 3.00 |
| Immediate orders, any spare | 180.00 | 180.00 |
| Deferred orders, fixed spare | 80.00 | 80.00 |
| Four-member pool | 120.00 | 24.01 |
| Explicit groups audit | 159.22 | — |
| Disjoint contradictions | 22.69 | 4.44 |
| **Decision total** | **1,428.48** | **1,487.34** |

Both totals are below 1,500. Internal sublimits are checked at node or
batch boundaries, so small overruns include timeout handling. Totals are
solver time, excluding driver setup, standalone controls and edit trials.
Separate practice, free-clock control and fork scripts took 10.89, 15.77
and 67.85 CPU seconds. Job wall duration is in the title. Caps depend on
machine speed. No time-based cap affects a main setting.

### How to check a negative

For a repeated table input seen at clocks s and t with outputs a and b, the required equation
is T(b) = σ_t(σ_s⁻¹(T(a))). A chain expresses every tag in a connected component as a
permutation of a root tag. Each closing edge keeps exactly the root colors satisfying that
edge. A component with no remaining color is impossible. Otherwise each triple allows
the six orders filtered by the component relations. Exhaustive branching after domain
intersection is exact. For the balanced comparison, add each component's possible color
counts by dynamic programming. Only totals 27,27,28 in some order are accepted.

The independent route tries literal triple orders, records the H values they require,
intersects each H domain, and branches until the partial tables agree or there is no
choice. For the balanced comparison it instead starts from each connected H entry,
tries all three values, propagates to observed ranks, then packs the resulting blocks
into tag totals. A surviving H can be completed arbitrarily off its observed support.
In the middle comparison the spare has a free tag because all three tags have a
regular representative and the history uses raw ranks. Every accepted assignment is
checked directly, including the suffix. No anonymous assignments are saved.

## Results

### Fixed clock, all positions

**All 864 grouped cells fail on cycles without rank 81.** They fail even if the three
ordinary spellings need not have different tags. Every choice of spare owner and duplicated
spelling therefore has the same negative proof. The first cycle contradiction in clock then
panel order ranges from t=11 to 50, median 35. This is the first failure of the stated
cycle test, not necessarily the earliest possible failure with additional constraints.

A two-observation proof uses D9, SD from c1, raw quotient pools, j=4 and the shuffle as
written. Positions are zero-based, with t=0 at c1.

| Panel | t | Earlier ranks at t−4, t−5 | Pool pair | Output rank | σ_t(0), σ_t(1), σ_t(2) |
|---|---:|---|---|---:|---|
| E5 | 31 | 59, 76 | 19, 25 | 34 | 2, 1, 0 |
| E4 | 35 | 58, 77 | 19, 25 | 34 | 0, 2, 1 |

Every column of the last two shuffles differs. No value of H(19,25) can give rank 34
one consistent tag. Both input spellings differ, so a table on raw rank pairs would
miss this particular conflict.

Each grouped record in [cells.json](../../results/work/W786/cells.json) stores a small
proof as event numbers 9t+p, p in natural panel order. Key fields are arm, stop index
(0/1/2 for draws 9/82/83), reader, shuffled-coordinate flag, remainder-layout flag,
lag and direction. The replay rebuilt the physical triangles, used quotient/remainder
generator steps and read ranks independently. From each event set it tried all three
starting tags and filled incident table entries in both directions. All 864 sets fail
and deleting any single event restores consistency under just these equations.
Sizes range from 2 to 38, median 10. In 637 proofs at least one repeated pool pair
changed both spellings. These are inclusion-minimal proofs, with no global size claim.

| Settings passing / valid settings tested | Balanced tags, raw pairs | Fixed triples, raw pairs | Fixed triples, pool pairs |
|---|---:|---:|---:|
| Eyes | 1/432 | 0/864 | 0/864 |
| 8 relabellings | 25/3,456 | 0/6,912 | 0/6,912 |
| 8 random heads | 44/3,384 | 0/6,768 | 0/6,768 |
| Eyes, cut at c25 | 175/432 | 1/864 | 0/864 |
| 8 relabellings, cut | 1,508/3,456 | 22/6,912 | 0/6,912 |
| 8 random heads, cut | 1,453/3,384 | 36/6,768 | 0/6,768 |

The denominator counts valid reader settings. One random head packet bars the first
glyph in 72 balanced and 144 cells per fixed-layout arm. Those are reader failures,
excluded from these denominators. For relabelled c3 tests the preceding card is the
relabelling of 5. The nulls describe how often a constraint can fit. No tail probability
or evidence for a particular reader follows.

In the full run 431 balanced settings already fail on a cycle. The survivor is D after
draw 83, SD c3, 80 more calls, j=1, inverse shuffle. It fails both proposed triple
partitions. That leaves **no** full-run case where sharing the table is needed on top of
the fixed triples. The late arm isolates the difference.

### Follow-up 1 — Removing the openings

With the older input at c25 or later, **one** fixed-triple raw-pair case survives
(D after draw 83, SD c1, unshuffled quotient, j=6, inverse). Requiring the shared
table closes it. All 864 late grouped proofs again avoid the spare. The first
contradiction is at t=33–69, median 57. Independent replay of
[late_cells.json](../../results/work/W786/late_cells.json) confirms all 864
inclusion-minimal proofs, size 2–48, median 10, with 670 using a repeated pool
pair where both spellings changed. The cut removes direct constraints on openings.
The moving reader can still carry state from those positions.

### Controls and edit returns

The fixed-clock solvers agreed with exhaustive tag enumeration for 480 small packets
on 1–3 triples, each allowed duplicate tested separately. That is 2,880 decisions
per fixed-layout arm plus 320 balanced comparisons on one or two triples. Additional
conflicts used a three-cycle with no fixed point, incompatible forced fixed points,
and a cycle across three distinct ranks. Both solvers accepted all 72 English and 72
Finnish full-size packets at the planted settings. Each packet used both twins and
had 99–138 pool pairs repeated with *both* input spellings changed. There were 607
English and 744 Finnish spare outputs after the free starts. Advancing by one
complete clock with the true duplicate made all 144 fail on cycles. These are
consistency checks with supplied settings, no planted recovery credit.

The book normalization was NFC uppercase, space for each run of separators,
trimmed, A–Z plus space in English and Q/X/Z removed, Å/Ä/Ö added in Finnish.
Full plants copy the W769 opening tree and E1/W1 c37–49, E4/E5 c38–40. The
first j+1 tags are free. The spare's regular twin was sampled among spellings
visited at least three times in the suffix, with independent half-probability
replacement conditioned on observing both. The tests use the legal free choice
between twins, regardless of the consumed draw.

For the edit control the twin choice uses the common spare draw and the free
prefix takes feature zero. Each paired edit changes k consecutive letters at
offset 20, each to a different random letter, then resumes the same text.
Only those k letters and the two delayed input ranges can affect ranks. By
offset k+j+1 from the edit the ranks agree again. A moving deck can still
print different glyphs. At j≥5 the first run of four matches can precede
the delayed change, so X₄ does not measure permanent agreement.

Below each entry gives median X₄ / percent ≤4. The full
[fork.json](../../results/work/W786/fork.json) has all six lags and counts
censored beyond 40. The three c1 readers share each of the 96,000 paired
edits, giving 2,000 trials per language, lag and edit size per reader.

| Language, reader, lag | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| EN SD 1 | 3 / 99.95 | 4 / 80.40 | 5 / 26.10 | 6 / 7.85 |
| FI SD 1 | 3 / 99.80 | 4 / 79.20 | 5 / 27.35 | 6 / 8.60 |
| EN U0 1 | 3 / 71.20 | 4 / 58.75 | 5 / 18.95 | 7 / 6.50 |
| FI U0 1 | 3 / 72.20 | 4 / 58.30 | 5 / 20.10 | 7 / 6.30 |
| EN U1 1 | >40 / 0.75 | >40 / 1.10 | >40 / 0.95 | >40 / 0.15 |
| FI U1 1 | >40 / 1.05 | >40 / 0.70 | >40 / 0.90 | >40 / 0.15 |

For U1 all 48 medians exceed 40 and no within-four share exceeds 1.25%.
These results are descriptive under the planted source and edit law.

### Follow-up 1 — Free clocks

**All 360 distinct full-message settings fail even with arbitrary shared shuffles.**
There are 6 readers with frames × 6 lags × 2 partitions × 5 deck and coordinate
orders. The two directions are absorbed, as are the two unshuffled continuations
of D. This statement keeps the specified groups and the clock shared across
panels. It makes no assumption that the generator made the shuffles.

* In [free.json](../../results/work/W786/free.json) the two equality checks
  rule out 319 settings without the spare and one more by trying its 81 possible
  twins. They leave 40 open. With the cut they rule out 132 and leave 228 open.
  The corresponding full-run null exclusions are 2,645/2,880 relabelled and
  2,516/2,808 valid random-head settings.
* The complete tag and feature search in [complete.json](../../results/work/W786/complete.json)
  consumed its allowance on the first two null packets. It gave only four
  paired exclusions, all on the first null. It supplies **no Eye decision**.
  In particular a zero-node budget entry is UNKNOWN.
* The additional rank-only proof in [tree.json](../../results/work/W786/tree.json)
  resolves all full Eye cases. The three ranks of a chosen ordinary pool
  are representatives of the three possible tags. Every other rank must
  agree with one. Each branch merges the chosen classes and propagates the
  same-clock equality implications until two members of one pool collide.
  A verifier rebuilds pairs of observations from the panels. It checks every
  split covers all three choices, including immediate collisions, and verifies
  every terminal conflict. Across the 360 settings it checked 333,571 tree
  entries. This proof uses neither the spare nor the feature color search.
  Null results are 2,874/2,880 and 2,803/2,808 verified negatives, respectively.
  The remaining 6 and 5 hit the cap.
* With openings removed this last proof closes 212/360, leaving 148 UNKNOWN
  at its cap. It verifies 1,064 relabelled and 206 random-head late cases
  before the local and total limits. The preliminary closure remains valid
  separately. No rates are compared across differently capped searches.

The first equality check agreed with its independent sweep on 1,080 tiny
duplicate choices, excluding 876, preserving all 200 feasible assignments
and leaving four more open. The complete search matched 1,080 fresh tiny
decisions plus 240 unions over duplicates. Each free-clock implementation
was checked on 72 EN and 72 FI full plants at both cuts. The tree check
also compared 240 small books directly against exhaustive existence.

### Follow-up 2 — Any arrangement of the spelling pools

**All 432 fixed-clock settings fail even with arbitrary triples and an
arbitrary spare rank.** For 431 settings the balanced tag condition is
already impossible. Direct propagation from physical rows verified failure
at the recorded event and consistency immediately before it for every
one of those 431 cycles, and for all 257 late raw-pair failures. This
check ignores tag totals, so a cycle alone suffices.
The remaining full SD c3 setting is the only one needing
a layout proof. Its raw-pair constraints alone admit 1,833 possible
rank partnerships out of 3,321 on the local pair check. The least connected
rank, 68, still has 26 possible partners, also 26 on direct rechecking.
Individual pairs do not settle it.

For a proposed group, all its members must agree on every observed
feature against any one outside rank, on both sides of the table.
For two groups each directed rectangle of observations must have a
single feature. Enforcing these implications within and between groups
can make an otherwise legal triple impossible. One implementation links
rank permutations. The other transposes the table, reverses observation
order and substitutes affine expressions modulo 3. Every ternary permutation
is affine because the six maps with slope 1 or 2 and arbitrary intercept are
distinct. Both filter against all locally legal orders and branch on a
least-supported remaining rank with opposite tie orders.

| Stage | Locally possible triples | Search nodes, two routes | Outcome |
|---|---:|---:|---|
| Allow one singleton, orient triples immediately | 9,581 | 25,921 / 14,673 | Both capped, UNKNOWN |
| Reserve 81 as spare, defer orders | 9,059 | 25,408 / 29,509 | No cover |
| Allow any fourth member, defer orders | 9,581 | 32,607 / 36,856 | No cover |
| Independent enumeration of 3- and 4-member sets | 9,581 | 125,116 | No cover |

In the third row the first rank visited in a four-member pool can always
go into a triple, because either twin can supply the duplicated tag.
The fourth member can attach later. In the last row
[explicit_groups.cpp](../../scripts/work/W786/explicit_groups.cpp) instead
builds the whole pool at once. It found 37,317 possible four-member groups.
Every valid one contains at least two valid triples. The audit checked that
necessary condition, imposed equalities directly on feature expressions
and tested disjoint covers with exactly one four-member group. No branch
reached a complete cover. The two implementations of the third row shared
branching code. The last row is a separate implementation. Its Eye search took 41.37 CPU seconds.

The pair test preserved every valid partner in 139 feasible tiny layouts
among 3,600 checked choices and all 12,096 true pairs over 144 larger
plants. Each cover version checked 120 tiny cases (60 possible, 60 impossible)
and 144 full plants with supplied groups and unknown tag orders. The first
four-member control run stopped before its target cases because the supplied
book listed the spare as a singleton. That would deny its membership in any
triple, contrary to the new branching premise. Supplying its actual pool
fixed the control input. The rerun passed before evaluating any such cases.
No supplied-layout check earns recovery credit.

The 25 relabelled and 44 random-head balanced survivors went through
these same menus. Checked negatives for the immediate, fixed-spare and
four-member stages were respectively 10/25 and 10/44, 25/25 and 6/44,
16/25 and 1/44. The standalone audit closed 20/25 and 5/44. Each stage's
remaining nulls are UNKNOWN, including unvisited cells after time ran out.
The counts overlap. No frequency inference uses partial coverage.

For [cover.json](../../results/work/W786/cover.json),
[fixed.json](../../results/work/W786/fixed.json) and
[four.json](../../results/work/W786/four.json), each array records
status (0 excluded, 1 compatible, −1 capped), candidate triples, nodes
and completed covers for each route. In [audit.json](../../results/work/W786/audit.json)
the single route also records candidate four-member groups after the triples.
The free-clock tree file records status, visited nodes and proof entries.
Branch traces and anonymous witnesses stay in memory.

### Follow-up 3 — Disjoint contradictions

The 864 fixed-clock grouped settings still need **at least two exceptional
rank positions each**, even ignoring the openings. The greedy construction
found 3,116 proofs, disjoint within each setting. Counts by
setting were 102 with two, 343 with three, 265 with four, 110 with five,
38 with six, four with seven and one each with eight and nine. The median
is three. This is a lower bound. It does not show two changes would suffice.

Both null types also have minimum two. The verifier checked all 24,246
proofs on the relabelled packets and 24,284 on valid random heads.
All 144 fresh plants gave zero. Changing one rank produced one proof
in 41/72 EN and 47/72 FI packets and zero otherwise. Every such proof
uses the changed position. See [exceptions.json](../../results/work/W786/exceptions.json).

## Limits

The exclusions concern the specified SD and M readers, resets and lags.
They hold with **either** arbitrary spelling pools at the prescribed clocks
**or** arbitrary shared clock permutations at the prescribed pools. They
do not establish the result when both are free at once. Panel-specific
clocks, different history rules and different pool sizes are outside the
proof. A four-member pool here repeats one tag. A clock can choose either
twin freely. No copying or natural-language assumption enters the exclusions.

The complete free-clock attempt and the first any-spare attempt retain
their UNKNOWN results. The stronger full-message conclusions have separate
proofs. The 148 unresolved late free-clock cases do not count as exclusions.
No literal decryption was selected, no text was read as a possible solution
and no fitted recovery or gate run was made.

The fixed item and both full-message extensions have checked proofs.
The two decision budgets have about 72 and 13 CPU seconds left. That
is insufficient for another paired search of the 148 open cases or a
complete second null comparison. This is the stopping point for W786.

## Next

1. Allow both arbitrary pools and arbitrary shared clocks together. Start
   with the W769 rank-pair color classes and propagate possible pool mates
   through both table arguments before committing to a triple. Estimate
   2–4 CPU hours for a small synthetic feasibility study. No Eye recovery.

WORK_SUMMARY id=W786 verdict=NOTHING readable=no gate=none eye_data=yes minutes=49
