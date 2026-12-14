# W726 — How much plaintext history do the copied passages require? (Codex worker, GPT-6, 2026-12-14 11:58:25–12:54:14 UTC)

## Result
If all 18 passages are exact plaintext copies, every one of the 12 tested rank rules needs at least **33 previous letters** with a shared digit per clock, or **43** with a constant digit.
Three overlaps alone force 33. Even reordering all 74 undealt cards and dropping any two passages, or allowing two position errors instead, cannot save depths 1–4.
The copy premise matters. The earlier 246-pair repair lowers the fixed-deck bounds to 20 and 29.
Most shuffled decks give the same result through depth 34. At the first escape even 27 symbols allow over 2³⁰⁰⁰ arbitrary strings.
The screen does not establish that the passages are copies. It yielded no readable text or key.

## Test as fixed before running

Fixed before any W726 Eye computation. This is the batch 41 decision screen in
`notes/work/IDEA_QUEUE.md`. The many earlier autokeys in `notes/IDEAS.md` (including
“Plaintext feedback, book masks and unequal wheels”) give specific recurrences.
Targeted searches there and in `data/research-map.json` for plaintext feedback,
history, equal contexts, autokey and isomorphs turned up no identical test.
W707 tests the short literal rejoin with generator feedback, W717 uses keyword moves
and W721 allows arbitrary **linear output** taps. Here the table can be nonlinear,
uses **plaintext**, and is injective in the current letter for each fixed history.
The atlas, the deal and the opening facts are public all-nine inputs. This is
conditional reasoning on those inputs, with no holdout, key fit or literal decoder.

* Read `data/derived/messages.json` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order,
  check every label from the three base-five digits in `data/derived/trigrams.csv`.
  Reproduce `results/work/W671/deck.json` using W721's D9 and D and a separate
  jump-ahead replay (234899046, advance by 16807 mod 2147483647, round i*s/p
  nearest, swap down from i=82). Check the external c0 tail, 66,5 and common
  24/20 body prefixes. Reset each panel. Use `scripts/work/W721/w721lib.py` for
  both SD starts (delete previous in B, initially B[0] at c1 or 5 at c3),
  and both M starts (F3 untouched c1, F2 swap 5 to top c3), reading slot r>0
  as r−1, swapping to top and optionally rotating the tail left r (U1 vs U0).
  Keep all frame fields intact. Check ranks and forward replay independently.
  Invalid traces are flagged separately and give no equation exclusion.
* Read the 18 half-open body intervals from
  `results/eye_passage_context_atlas_20261029/ATLAS.json`, check them and their
  signed offsets against `notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md`.
  c = body index + 1 and t = c − start. A=P01–05, B=P06–17, H=P01–18.
  R adds both E1/W1 inclusive c29..32 and c37..49. Require equal plaintext
  on corresponding events. No assumption about other equal or unequal glyphs.
* For every trace, y = k[t] + F(history, letter) mod 82, shared F and shared
  k (constant C or free by payload clock T). For d = 0..34 use the previous
  d plaintext letters in order, left-padded by a common special symbol.
  Start by uniting all copy pairs. Under equal histories, equal currents
  give k[t]−k[u] = y[t]−y[u]. Propagate by weighted union-find (all clocks
  equal initially for C). Under equal histories and a forced matching difference,
  unite currents. Rebuild and iterate across all payloads to closure. Common
  rank prefixes can be united immediately by induction from reset.
* Main menu 12 × 2 × 6 (A,B,H, each ±R) × 35 = 5,040. Also rebuild H+R dropping
  each one and each two of 18 atlas rows at d=1..4 (12 × 2 × 171 × 4 = 16,416).
  Verify each decision by a second equality closure and explicit modular clock
  equations over both prime fields 2 and 41. Exclusion requires both an inconsistency in at least one
  field in that replay and a mod-82 conflict in the first traversal. Retain the failing equations or reproducible derivations.
  Record first unrefuted d and remaining comparisons, separating trivial
  same-clock resets, independent clock ties and redundant checks. An open cell
  remains inconclusive. Caps, discrepancies and failed controls mean UNKNOWN.
* Controls use Python Random(726). Check against exhaustive tiny injective
  tables with all plaintexts and clocks, allowing missed contradictions but
  no false rejections. Exercise both clocks and all traces with shifted,
  overlapping planted copies from the English and Finnish Kalevala
  (`data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt`,
  NFC uppercase, collapse nonletters to spaces, trim, EN27/FI30), random
  injective rows, and exact replay. Compare the main depth boundaries with
  99 uniform permutations of the 74-card head with fixed tail, shared for D9/D.
  This is descriptive only. No SIGNAL by a rank among controls, no fitted
  Eye key, no recovery gate or inferred text.

[Run list](#what-was-run) · [Results and proofs](#results) · [Limits](#limits)

<details>
<summary>Follow-ups 1–4, fixed separately before each experiment. Boundaries, subsets, trims and errors</summary>

### Follow-up 1 — finish the boundaries and separate timing from rank behaviour

The original grid ends with some C cells still failing. Before extending it,
test d through the longest payload (beyond that only common padding changes),
for A,B,H ±R and R by itself. Use both solvers and, at the last conflict and
first escape, check without the prefix shortcut. Separately count forward
comparisons, ties and surplus equations from copy geometry alone after removing
reset aliases. Record the first depth where those edges form a forest (zero
edges for C). Distinguish the effect of reverse inference, if any. Report
small signed cycles in c coordinates at the last conflicts. Keep the same
decision rule for nonconflicts.

As a second descriptive control for T, move all copies within each panel by
one common shift drawn uniformly over placements at c≥25 ending inside that
panel (preserves within-panel overlaps). Use a common E1/W1 shift to keep R
synchronous. Generate 99 nonidentity shift vectors with a fresh Random(726).
Compare A, B and H+R, all 12 traces, by first open depth and the first
forest depth. Use monotonicity to bisect and check both adjacent depths.
A longer history can ignore extra input, and the shorter-depth closure
contains all implications of the longer one. No statistical selection.

The initial head loop stopped because a shuffled B[0] was 66, so c1 deletes
the first glyph. Handle the already specified invalid-trace case before calling
SD/M, retain that head's c3 cells and mark c1 invalid. Reuse the same 99 heads
without replacement draws. No change to the Eye run or decision rule.

### Follow-up 2 — sensitivity to any set of false passage identifications

Dropping two atlas rows at short depths never sufficed. Before looking farther,
compute the first unrefuted depth for **every** subset of 18, both with and
without R, both clocks, all 12 traces. Use the same implication closure and
double check. Compress by monotonicity in included rows and in d. For each
trace verify every minimal change in the lower bound against the prime-field
replay at d just below that bound, and every maximal plateau at the open
boundary. Empty assumptions have no negative bound. Infer only between
checked corners. This suffices since adding copy equations can only strengthen
the closure and longer histories only weaken it. Compare against cycle rank,
but never use a cycle alone as a conflict. Report the fewest assumptions
needed to force the main bounds, the most rows retainable at d=1..4 and
other thresholds, and subsets with genuine inverse-inference effects.
Since nested rows can name the same equalities, also maximize independent
pair count (the rank of the unpadded plaintext copy partition, including R
where required) over surviving subsets. A plateau is always a screen result,
never a recovered model. If the enumeration is partial, give only certified
bounds and mark gaps UNKNOWN.

In the first shift-control run, shift index 15 started R immediately
after the shared opening. Both methods found a conflict even at full history.
The first driver incorrectly asked for an open replay at its past-end sentinel.
Check only in-range neighbours and encode no escape as −1. Same vectors,
same criterion, no change to the original experiment.

### Follow-up 3 — measured endpoint uncertainty

The brief's 246 pairs belong to a different copy premise. See
`notes/EYE_FACTS.md` facts 144 and 166 and `notes/WINDOWIMPLY_20261128.md`.
Test the 246-pair repair from the public coordinate file
`results/schedprice_2027_20261128/TIES.json`, matching by original windows
rather than trusting row order. Check that they lie inside the four-trim
set of 269 unique pairs. Also test every symmetric trim 1..12 applied
to each original interval before union, including the four-trim case.
Use the same A, B and H ±R grid, all 12 traces and both clocks, bisect the
first escape to full depth and independently check the last failing and
first open depths. Keep R intact. Report actual surviving comparisons and
any dependence on a single repaired row via dropping one at a time for H+R.
This tests sensitivity only, without selecting a preferred alignment.

### Follow-up 4 — how many individual copy errors are unavoidable?

Whole-row deletion and trimming do not model scattered differences. For
H and the repaired 246-pair set, take **distinct aligned pairs** as the units.
Omit R so a bound does not require either literal run. At d=1,2,3,4,8,12,16,19,
20,24,28,32 for T, and the same depths plus 34,40,42 for C, lower-bound
(a) the number of false aligned pairs, and (b) the minimum number of
single-position changes needed to make the actual text satisfy all pairs
(sum of class size minus largest equal block). Cover all 12 traces together.
A comparison can use paths in the copy graph to establish each of d+1
equalities. Use only short clock cycles (length ≤4, single comparisons
for C) with nonzero residual on **every** trace. Each requires some false
equality on its support. Optimizing weights on these cycles may strengthen
the counting bound, but only integer-checked certificates count. Recheck
the active paths, ranks, clock cancellation and prime residuals independently,
then account for all possible partitions of each copy component when
bounding errors or changes. Test against exhaustive small graphs. This
gives lower bounds only, without selecting a text, clock, table or edits.
A zero bound is inconclusive.

</details>

<details>
<summary>Follow-ups 5–12. Proofs independent of the order of the undealt cards</summary>

### Follow-up 5 — eliminate dependence on the sampled head where possible

The head null usually gives the same thresholds. Test the stronger universal
claim for every permutation fixing slots 74..82, without constructing a head.
Use A, B, H and their repaired versions, with and without R, d=0..43,
both clocks. Use only forward implications from copied d+1 strings,
so even a noninjective table must obey these tests. A contradiction at d
covers all shorter histories. These auxiliary tests can be weaker than closure.

* For M, track the slot of each read in a nonrotating coordinate system
  starting just after c2, with top 5. Whatever the initial head, the nine
  tail labels have not moved in those coordinates (66 and 5 are in the head).
  U0 uses the absolute slot minus one. For U1 the tail origin after a read
  is that read's absolute slot modulo 82, so at c≥4 use the current absolute
  slot minus the preceding one minus one. Treat the other 73 slots as
  formal variables. Check the linear equalities modulo 2 and 41 for a
  contradiction, or an implied equality between distinct slot variables in
  both fields. Also check the relaxation without any tail pins. Verify
  exclusions by explicit independent equation reductions and replay the
  coordinate identity on the fixed decks and random heads. Never choose
  free values or export an ordering.
* For SD, equal constant-clock ranks require that different current glyphs
  be adjacent in the initial deck. Test degree/cycle and fixed-tail
  incompatibility, and equality of known ranks (current in tail) under
  either clock. For T with unknowns, propagate necessary constraints on
  clock differences via intervals of possible rank differences around
  signed cycles. A current head index contributes its unknown position
  plus 0 or −1, with no deletion correction if the previous card is in
  the tail. Where unknown positions cancel, the remaining signed sum must
  admit zero mod 82. Certify only explicit contradictions. Check the
  constant-clock adjacency test independently and the clock equations by
  prime replay. Absence of such a proof is UNKNOWN for any-head exclusion.

Implementation note for Follow-up 2. the first C traversal spent several
minutes correcting individual masks for an M/U0 coincidence. I interrupted
my traversal, changed the order of coverage to enlarge a verified open
mask greedily before continuing, and restarted C. The same extremal
double checks remain required. No partial negatives count.

For the M check also propagate the necessary opposite parities of two
distinct slots forced equal modulo 41. This still requires no free values.
For the SD signed sums enumerate simple cycles through length four,
also allowing a lone difference of two distinct head positions to cancel
only if a nonzero feasible offset remains. Recheck any surviving candidate
negative arithmetically. Fixed pins mean D's tail throughout, with slot
numbers counted from zero. Unpinned M is a separate relaxation.

### Follow-up 6 — longer cancellations for stable deletion

The short SD cycles left T open even at d=0. Seek **dual certificates**
only. In the formal SD comparison equations with tail pins, give each
comparison an integer weight in [−3,3]. Require all coefficients of free
head positions and clocks to vanish. Collect the remaining constants and
one binary correction for each unordered head/predecessor pair, with
opposite directions complementary. Accept a witness only when its whole
integer residual interval fits strictly between two consecutive multiples
of 82. The optimizer sees equation weights only, never head positions,
clock values or text. Check the certificate separately by expanding
ordered pairs and testing every integer in the interval modulo both
primes, as well as independently replaying its copy prerequisites.
Use the same A, B and H, original and repaired, with and without R,
T only. Search d=0 upwards by bisection through the relevant fixed bound,
10 s per dual query, one thread and seed 726. Verify monotone lower
bounds only. No witness, optimizer failure or cap means UNKNOWN for
the cipher. Deduplicate identical equation sets. Test signed expansion
on randomized legal decks and verify a deliberately broken witness fails.

### Follow-up 7 — construct cancellations directly

The first CP searches for H hit 10 s caps. Keep those unknown. Work instead
in the integer kernel of the formal clock/position coefficients. Combine
short kernel rows and reduce them by integer subtraction, testing arbitrary
integer weights by exactly the same interval and prime tests as Follow-up 6.
Use all H and H+R, raw and repaired, d=0..19, only T. At most ten pivot orders
per cell, seed 726. Keep a strongest checked contradiction per layout and
premise, without interpreting a failure to find one. Cross-check accepted
weighted equations by physical stable deletion on the same random decks.

### Follow-up 8 — complete the missing integer directions

The unit-pivot heuristic can miss entire kernel directions, in particular on
the repaired set. Use integer Euclidean pivots and lattice reduction on H
and H+R, raw d=12..16 and repaired d=0..7, T. Seek the same exact separating
intervals. Also use the fact that a directed cycle of predecessor
order requirements cannot all be true or all false. Subtract the minimum
edge weight on any such cycle from both extremes of the uncertainty width
(one unit per unit-weight cycle, at each end). Rebuild these cycles and check
the charge, clock and position cancellations, prime residues and physical
rank identity independently. Allow at most 60 s per cell in the proposal
stage. Misses remain UNKNOWN. No search over orders, readings or clocks.

### Follow-up 9 — simultaneous integer lifts

Follow-up 8 showed that individual short residual intervals can admit
**exactly one** multiple of 82 each. Then all such equalities must hold
over the integers simultaneously. Seek a linear combination whose required
integer lies outside the interval of the combined binary terms. Allow the
same optional cycle correction as above. Optimize dual weights only,
round them to integers and recheck all nonzero terms by direct ordered-rank
expansion. Reproduce the kernel basis deterministically and save sparse
weights relative to it. Check all accepted constituent equations for actual
clock and position cancellation and both prime residues of the unique lift.
Apply to H and H+R, raw d=12..16 and repaired 0..7, T. A failure to find
a dual proof does not imply feasibility of the primal equations.

### Follow-up 10 — can local order consistency close the last small depth?

The simultaneous identities certify any-head SD through d=3 even after
the historical repair. To target d=4, add necessary cycle inequalities
to the dual. Along a simple directed cycle of distinct head labels, at
least one and at most length minus one of the proposed order comparisons
can hold. Include all chordless cycles of length 3..6 in the observed
correction graph. For raw T d=15 and repaired T d=4,5, H and H+R, also
enumerate possible integer lifts of short rows with at most 4 multiples
each (up to 256 combinations per cell). Ignore wider rows if needed.
A contradiction requires a checked integer separating combination for
**every** lift combination, with inequality signs respected. Never
enumerate orders. If one branch lacks proof return UNKNOWN.

During Follow-up 10 the initial indented JSON exceeded the
per-file target at serialization. I immediately moved my own output to
the allowed bulk area, wrote compact JSON with identical parsed content,
checked equality, and removed the redundant verbose copy. The writer now
checks length in memory first.

### Follow-up 11 — cover lift cases by a common inequality

A checked dual inequality can rule out every vector of multiples for
which its left side exceeds its integer upper bound. Reuse inequalities
across branches. Try the unresolved H (no R) raw d=15 and repaired d=6
next. Preserve the same T model and order-cycle constraints of lengths
3..6. Take the Cartesian box of all kernel-row multiples, cap at 500,000
vectors. Choose the most central uncovered vector by squared distance
from interval midpoints, find a separation and remove all vectors that
violate it. Limit 400 proposals or 240 seconds per case. Require a second
integer replay checking complete coverage. If even one vector remains,
give no stronger bound. As a reliability check include raw d=14 and
repaired d=5 even if the stronger attempts fail. This produces a small
reusable proof of the best common bound if successful.

### Follow-up 12 — combine worst-case decks and omitted rows

Repeat the requested 171 dropped-row settings of H+R, d=1..4, allowing
**every head with the pinned tail**. This jointly removes two assumptions
that had so far been relaxed separately. Test T first, which also covers C.
Use the M symbolic and explicit prime tests, and SD integer lifts with the
same verified order inequalities. For SD, to control cost, allow restricting
to a subset of the comparison equations, targeting at most 28 independent
kernel directions at once. Try full rows when the kernel is small and up
to three deterministic submatrices otherwise (seed 726). Only checked proof
counts. Deduplicate identical equation spans formed by the same d+1 copy
partition, and reuse proofs for stronger premise sets or shorter depths
after checking the copy prerequisites. Try d=4 first, then descend on misses.
Apply C-only proofs to remaining settings. Mark failed proof attempts, including
a cap of 90 seconds per individual SD setting or 1,200 seconds for this
follow-up, UNKNOWN. Report assumptions and passage removals that genuinely
lose universal coverage, without ranking possible keys.

</details>

<details>
<summary>Follow-ups 13–20. Alphabet size, position errors and stronger controls</summary>

### Follow-up 13 — finite-alphabet power of this comparison screen

The first open depths have zero further inverse merges. Could a small
alphabet force more history collisions there? Derive a **count only**,
using the published lengths, opening tree, copy geometry and existing
closure summaries. No letter assignment, key, digit choice, text or
fitted table is to be generated. This asks what this relaxation can
discriminate even in principle. It cannot authenticate the copy claims.

For both starts, A, B and H ±R, original and repaired, use each previously
recorded first escape under C and T. Require zero further inverse merges.
Within a history, distinct current classes must remain differently named.
Disconnected clock components need avoid at most one relative offset per
such comparison. Use the total number of these comparisons as a conservative
union bound out of 82. In C or within a connected component, previous
closure already handles equality. For any two different unpadded histories,
the probability that random names collapse them depends on the number of
independent class equalities needed to make the two strings equal. Guard
comparisons needing at most four equalities by requiring different names
on their first unequal pair. Count the rest by a union bound, using at
least five independent requirements. Use similar comparisons for histories
with equal pad length, ignore different pad lengths (special padding).
Bound the number of earlier neighbours by graph peeling. Test q=27,30,37.
Report positive lower bounds only if both counting arguments succeed,
and independently verify the graph and rank estimates. Check tiny models
by exhaustive counting. No statistical assertion about natural sources,
no choice of a particular labelling or evaluation of a free digit.

### Follow-up 14 — exact sensitivity to one or two wrong positions

Follow-up 4 gave lower bounds at fixed depths. Now find the minimum
escape depth over **all** choices of one or two released positions, on
H and repaired H without R, C and T, all 12 traces. Inside each initial
copy class require all unreleased events to agree, even if a connecting
event is released. Equivalently, making the text class-constant would
cost at most one or two positional substitutions in total. This differs
from counting aligned pairs and from deleting an entire span. No text
or edits will be fitted. For a conflict using d+1 equalities, every
release avoiding its participating events inherits the contradiction.
Use such supports to cover sets of releases. Check every signed cycle,
its support and residue independently, and verify any uncovered cases by
both complete closures. Bisect depths by monotonicity. Verify coverage
at the last failure and one unrefuted example at the next depth. If a
case requires more than 120 seconds return UNKNOWN. No claim that a
released position actually differs.

### Follow-up 15 — power and fragility under one source substitution

A conditional memory bound may be misleading if one source letter changed.
For H and the repaired H, consider an otherwise exact copy template with
**one** event changed to a different letter. At each d=0..43 mark a position
as necessarily detectable if (i) one of its original class mates still has
the same preceding d classes, without using the damaged event in either
history, and (ii) in T, the two clocks are connected by comparisons of
unaffected d+1 strings alone. C needs only (i). The true table's injectivity
then makes their adjusted ranks different. Reimposing the damaged copy
must give a contradiction. This is a sufficient condition only. Verify
the marks independently with graph and deletion-set checks.

Test these predictions on actual synthetic substitutions. For d=4, C and T,
each of 12 rank rules × EN/FI × two geometries, take one planted template
from a clean Random(726) stream, original panel lengths, copied openings,
c0 external and c1,c2 forced to 66,5 when they are payload, uniform injective
nonlinear rows. Test **every** possible single changed event once, replacing
its letter uniformly by a different one. Keep k and F fixed across mutations
of that plant. Use the original unmutated copy premises. Re-encode the changed
letter and the next d ranks within its panel, since the table depends only
on those inputs. For all cases check both closures at d=4. Check rank replay,
actual inverse and full-panel encryption on the clean templates and a
deterministic sample (first, last, every 31st mutation) of the physical
packets. Require no false rejection on clean templates, no missed marked
change and no replay discrepancy. Record conditional rejection counts for
unmarked changes. One template per cell is descriptive, not a population
estimate. No reinterpretation of an Eye contradiction.

### Follow-up 16 — distinguish invisible edits from chance cancellations

The one-edit controls often reject more than the marks require. For every
event of H and repaired H and d=0..43, study perturbations to y over the
affected d+1 positions within that panel. In an otherwise valid unedited
template, the forward equations equate y to a clock term plus a term for
each (forced history, current class). These are the edges of a bipartite
graph. Contract the edges outside the affected interval, which must carry
zero change. A changed first edge that becomes a loop guarantees rejection
by injectivity. If no such loop exists, count independent residual checks
by cycle rank of the remaining multigraph. A forest makes every rank
perturbation invisible to these **forward** equations. Otherwise, under an
idealized control of independent uniform rank changes with just the first
conditioned nonzero, a miss has probability 82 to the negative cycle rank.
Do not assume this noise model describes language or use it for an Eye
p-value. Cross-check loop marks against Follow-up 15 and the ranks by a
second method. Check tiny examples by enumerating every perturbation.
For the 96 earlier clean templates at d=4, replay the identical seed stream
and classify the actual missed changes by these predicted categories,
retaining first-round and full-closure decisions separately. This diagnoses
the old control and does not add independent samples.

### Follow-up 17 — stress the inverse implication at modulus 82

The first conflicts on the main grid and the single substitutions required
no inverse merges beyond common prefixes. Check this part of the solver
in isolation at full modulus. Plant four synthetic panels. Offset the second
and fourth copies by seven clocks. For the first pair declare only d initial
equalities and a final one, hiding n identical intervening events. Declare
the entire second pair's matching block, which supplies the clock ties.
For d=1..4 and n=1,5,21,64, both C and T and all 12 rules, use EN27 and
FI30 nonlinear planted tables and fixed frames. Require clean passage,
then corrupt the last rank of the first pair's shifted copy by 1, 2 or 41.
Both closures must reject in round n+1, in exactly the violated prime
fields. Without the second block, T has no
initial reason to bridge the hidden events and must stay open. Require
rank and inverse replay on the clean plants and physical replay on
corruptions. This is a solver control only.

The first inverse-control pilot required exactly n unions even on clean
cases with two random trailing letters. A coincidental extra clean union
gave 65 instead of 64, with both solvers agreeing and the predicted 65
rounds. End each shifted panel at the tested last position to isolate the
chain. Keep the error, agreement and round assertions unchanged.

Final audit correction to the descriptive shift null in Follow-up 1. The earlier implementation took the union of E1 and W1 coordinates
before testing either panel length. This wrongly restricted the common
upper shift to +12 instead of +16. Intersect each panel's own allowable
shift interval and check the intersection against brute-force legal
placements. Rerun the same Random(726) protocol on the specified support.
Only the corrected control is used. The rank traces, fixed-eye decisions
and all proofs are unchanged.

### Follow-up 18 — planted tests for the stronger any-head proofs

Use 96 additional known-order nonlinear plants. Cross raw H at d=4,14
and repaired H at d=4,5 with two languages, C/T, c1/c3, SD/U0/U1.
Shuffle a fresh head per case using Random(726) with c1 top 66 excluded.
Plant the same lengths, 66,5 prefix, exact copies, actual physical decks,
Kalevala rules and random row injections. Require exact physical replay,
true depth open in both primary solvers and no any-head rejection by the
applicable stronger test. For M check the symbolic forms against the
planted slots and use both modular implementations. For SD use the
adjacency/short-cycle test and the integer-lift test on a restricted
matrix of ≤28 directions from the omission method, also testing the
full simultaneous lift cases at raw d=14 and repaired d=5 where tractable.
Check the full known-order expansion directly. Caps within an auxiliary
method are recorded separately and supply no control credit for that
method. A rejection of a true witness invalidates the corresponding
generalized claim. This is a separate synthetic test without any real
unknown-order inference.

### Follow-up 19 — remove both literal runs and release up to two positions

For every head test T at d=4 on H without assuming either literal rejoin.
Check the same 171 whole-row omissions. Separately cover up to two
arbitrary released positions as defined in Follow-up 14, without dropping
whole rows at the same time. To avoid a full solve per pair, group the 363
endpoints by panel in consecutive chunks of at most 18. Release both entire
chunks and maintain the original equivalence on all other members of
each class. A checked conflict covers every smaller release inside them.
Split failed chunks in half recursively, handling pairs from the same
chunk too. Use the same two M checks and up to three SD proposal subsets
with independent exact certificate replay (seed 726). Cap at 480 seconds
total and 30 seconds per SD call. Count only verified decisions, with
uncovered release choices UNKNOWN. Store the compressed coverage receipt
and reproducible code, not hundreds of duplicate coefficient matrices.

### Follow-up 20 — small witnesses for the fixed-trace omissions

For a compact direct check of all 16,416 fixed drop decisions, try to
exhibit three signed clock cycles at d=4, each of length ≤4 and nonzero
on all 12 traces. Use only d+1 spans contained within individual rows,
without R or transitive links. Require disjoint row IDs **and** disjoint
event supports across the three cycles so the same proof addresses two
positional releases as a separate case. Search by shortest length first,
then row count and lexicographic coordinates. Verify any witnesses from
the printed coordinates, trigrams and independent physical reads, and
recount coverage over all row omissions and position pairs. Try the
same on the repaired intervals for comparison. Missing such a short
proof is inconclusive.

</details>

## What was run

All new code is in [scripts/work/W726](../../scripts/work/W726/) and all receipts
in [results/work/W726](../../results/work/W726/). Run from the repository root.
For the shortest independent check, the following commands need only the
standard library and the saved evidence.

```sh
python3 -B scripts/work/W726/verify_bounds.py
python3 -B scripts/work/W726/verify_cover.py
python3 -B scripts/work/W726/verify_counts.py
python3 -B scripts/work/W726/verify_support.py
```

The first checks 152 last-failure cycles, the main M bounds and all 171
omissions with arbitrary heads. The second checks the two strongest
full-set SD certificates and eight corruptions. The third checks 108
bounds on copy errors and 24 counts for finite alphabets. The fourth
recounts coverage from the supports of the no-R proofs. Regenerate those
proofs with `w726 robust` to check their algebra as well.

<details>
<summary>Reproduction commands, dependencies, budgets and measured runtimes</summary>

For full regeneration, use the commands below in table order. Each command
is an argument list for `w726` defined here. Times in seconds are measured
elapsed durations of completed runs, rounded, excluding interrupted attempts
and the standalone checks unless listed. At most two processes ran concurrently.
The existing loop environment provides Python 3.12.15, NumPy 2.5.4, SciPy
1.18.1 and OR-Tools 9.15.6755. The system Python used for the standard-library
checks lacks NumPy.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
w726() { local script="$1"; shift; ~/eyeloop/venv/bin/python -B "scripts/work/W726/$script.py" "$@"; }
```

| Command | Scope | Seconds |
|---|---|---:|
| `w726 controls` | Exhaustive tiny and planted controls | 5.1 |
| `w726 screen main` | Fixed grid and omissions | 21.6 |
| `w726 screen heads` | 99 heads | 77.8 |
| `w726 extend extended` | All depths through payload length, R alone | 68.3 |
| `w726 extend shifted` | Corrected 99 shifted layouts | 43.6 |
| `w726 subsets T`, `w726 subsets C` | All subsets | 58.2, 76.5 |
| `w726 trim` | 2,304 trim and repair boundaries | 20.2 |
| `w726 errors` | Common short-cycle bounds | 10.5 |
| `w726 universal`, `w726 deletion` | Symbolic M, SD necessary tests | 4.5, 1.4 |
| `w726 dual`, `w726 kernel`, `w726 lattice` | SD cancellation attempts | 140.5, 7.3, 11.4 |
| `w726 lift`, `w726 order`, `w726 cover` | Simultaneous integer constraints | 1.7, 12.7, 1.0 |
| `w726 omissions` | Arbitrary heads and 171 omissions | 9.5 |
| `w726 counting`, `w726 positions` | Finite alphabets and one/two releases | 28.9, 1.8 |
| `w726 fragility geometry`, `w726 fragility plants` | One-substitution controls | 2.6, 83.6 |
| `w726 visibility` | Second analysis of the same substitutions | 80.4 |
| `w726 inverse`, `w726 plant_universal` | Long inverse chains and new known-order controls | 43.2, 7.6 |
| `w726 audit` | Recheck all heads, opening pairs, grid vs subset proofs, damaged SD witness | 20.6 |
| `w726 robust`, then `python3 -B scripts/work/W726/verify_support.py` | No-R checks and independent support count | 66.4, 0.6 |
| `w726 short_proof` | Disjoint cycles under both layouts | 0.3 |

`inputs726.py` imports the requested W721 library. `closure.py` and
`check726.py` implement the two decision procedures. All randomness starts
with Python Random(726) per experiment. The CP proposals also use seed 726.
Only certificate discovery uses floating point or search budgets. The
headline checks need neither. No target-dependent text, F row, head order
or clock assignment was sought.

</details>

## Results

### Fixed decision

All 1,036 labels including c0 agree from JSON and CSV. D9 and D give the same
dealt tail `50 80 36 76 63 34 27 77 33` and stop at 1465118639 and 278659395.
The singleton draw gives 1914101305. All 12 traces replay physically without a
barred read. The payloads contain 1,027 or 1,009 events. SD c1 and c3 agree
on the common suffix starting at c3 on each deck. No other whole trace pair
agrees there, or on all H+R endpoints. Thus the 12 named traces have ten
different numeric restrictions to the copy support. Both starts were tested.

**First depth escaping contradiction, on every fixed trace**

| Required copies | Constant digit C | Per-clock digit T | Forward comparisons at T escape | Independent clock ties | Surplus checks |
|---|---:|---:|---:|---:|---:|
| P01–05 (A) | 28 | 15 | 45 | 45 | 0 |
| P06–17 (B) | >34, then 43 | 33 | 20 | 20 | 0 |
| All 18 (H) | >34, then 43 | 33 | 20 | 20 | 0 |

Adding both E1/W1 runs R leaves the table unchanged. Every smaller depth
fails. For C there are zero non-prefix forward comparisons at the first open depth.
For T the ties still restrict clock **differences**. They form a forest, so
arbitrary right-hand sides would pass that forward check. Equal histories
still occur. After collapsing shared-prefix aliases the spanning counts
within histories at escape are 9,10,10 for C and 57,30,31 for T respectively.
R alone escapes at zero for SD and M/U0, at one for M/U1. At one both runs
still supply 15 matching same-clock comparisons. No alphabet-size conclusion
is drawn from the R-only zero-depth cases.

The main grid gives **4,296 conflicts and 744 open**. All **16,416**
drop-one/drop-two cells fail. Of 20,712 conflicts, 20,662 fail in both fields,
46 in 41 alone and four in 2 alone. In
[cells.tsv](../../results/work/W726/cells.tsv) `241` means both. A nonzero
residual is the first failing weighted equation in traversal order. Counts
of edges in failing rounds stop there. Every original conflict occurs on
the first forward pass after identifying common prefixes. None needs an
additional inverse merge. Both solvers agree on failure, round, number of
new unions and, for open cells, clock rank. The expanded run covers 22,848
trace/mode/premise/depth cells including the original depths. Its last
failure and first escape were also checked without prefix pre-merging.

### Why these particular numbers

If copy classes agree for the current event and all d predecessors, then
the two unknown F terms cancel. Write an edge from clock u to t of weight
`y[t]−y[u]`. Its endpoints must differ by that weight. A path sum therefore
determines a difference, and a closed path must sum to zero. Under C all
clocks are a single node. Conversely, if histories agree and a path already
implies this difference, injectivity forces equal current letters. Rebuild
the histories after each batch of new equalities. This never requires
guessing a plaintext symbol. In the independent replay, eliminate explicit
clock columns in each field, merge only when both reduced expressions
agree and coalesce the raw event sets separately. Modulo 82 these two fields
are jointly exact.

Here is a short check at **d=32**. P11 and P14 overlap to require E4
c57..99 equal to E5 c58..100. P15 requires W4 c68..100 equal to E5 c66..98.
At the ends, the following three differences must sum to zero mod 82.

```
y(E5,100) − y(E4, 99)      k[100] − k[ 99]
y(E5, 99) − y(E4, 98)      k[ 99] − k[ 98]
y(E5, 98) − y(W4,100)      k[ 98] − k[100]
```

The clocks are written in c coordinates because translating them all by
the common start changes no difference. On D9 under SD the sum is
`(5−22) + (71−4) + (21−66) = 5`. For SD, U0 and U1 the sums are
**5, 62, 3 on D9** and **81, 33, 63 on D**, for either start. The stored
four-edge version splits the last difference through E4 c97. At d=33
P15 no longer supplies the entire history. For C, P11+P14 supply a 43-letter
alignment, long enough for d=42. The U0 end ranks happen to agree there,
but P10+P11+P15 also force E4 c65..107 against W4 c68..110 and those end
ranks disagree. The [full boundary table](../../results/work/W726/extended.tsv)
gives the oriented event pairs in c coordinates. In
[borders.tsv](../../results/work/W726/borders.tsv), the event IDs instead
index the flattened payloads in natural panel order.

### A short proof covering all 16,416 fixed omissions

At d=4, each line below compares the **last event of five copied
positions** on two different rows. Read a term like E1.67 as the rank
at c67. Each line's two clock differences cancel, so its sum should be
zero. The residues are in order SD, U0, U1. Slashes within a residue
give F2/F3 when they differ.

| Rows | Required zero sum | D9 residues | D residues |
|---|---|---|---|
| P01, P07 | E1.67 − E2.79 + W4.79 − E3.67 | 5, 32, 29/8 | 22, 46, 39/25 |
| P04, P08 | W1.74 − E2.84 + E5.84 − E3.74 | 45, 64, 73 | 81, 42, 38 |
| P11, P18 | E4.61 − E5.62 + W4.62 − E5.61 | 50, 26, 1 | 20, 31, 57 |

No two lines share a row or any required event. Removing two passages
cannot break all three. This works even without R, also covers d=0..3,
and needs only the forward rule. It also tolerates two released positions
instead of two rows. Among 14,092 distinct candidate row/support combinations
on H and 815 on the repair, the
[short proof](../../results/work/W726/short_proof.json) gives an independently
checked disjoint triple for **each** layout. On the repair the third cycle
takes four comparisons. Thus the fixed rank laws still fail at d≤4 when
any two repaired passages are dropped. This last result is specific to
the fixed traces.

### Dependence on the assumed copies

The published 18 windows give 515 aligned occurrences, 365 distinct pairs,
363 touched events and 252 independent plaintext equalities. Including R
gives 382 distinct pairs and 269 independent equalities. This is different
from the **246** unique pairs in the research brief, which use the historical
endpoint repair. P01–05 contribute 105 independent ties, P06–17 contribute
114, and P18 adds 33. These are ranks of equality constraints, not counts
of independent data samples.

Across 2¹⁸ subsets with and without R, two modes and 12 traces, the
12,582,912 first-depth values can be reconstructed from two frontiers.
The maximum lower bound from contained masks equals the minimum open
depth from containing masks everywhere. This uses monotonicity in the
premises and in d. A longer history can ignore the extra letters, and
any equality implied there is also implied at shorter depth by induction
over propagation rounds. Both frontiers were checked at 1,976 C and
13,787 T corner decisions, and the 21,456 direct decisions agree.
Bits 0..17 in [frontT.tsv](../../results/work/W726/frontT.tsv) and
[frontC.tsv](../../results/work/W726/frontC.tsv) select P01..18. Bit 18
adds R. All lower corners are first-round conflicts.

| d | Open subsets for T, H or H+R | Most atlas rows retainable | Most independent atlas equalities retainable |
|---:|---:|---:|---:|
| 1 | 147 | 5 | 79 |
| 2 | 149 | 5 | 79 |
| 3 | 153 | 5 | 81 |
| 4 | 153 | 5 | 81 |

The denominator is 262,144 including the empty subset for each trace
and R choice. The maxima are separate objectives. R adds 17 independent
equalities. At d=4, P03+P11–14 attain five rows, while P03+P04+P10
attain 81 ties. For C only the empty atlas subset survives d=1..4.
At d=16,24,28,30,32 the maximum T row counts are 7,12,16,17,17 without
R. P11+P14+P15 is the unique minimum-size set forcing 33 under T.
The C minimum for 43 is P11+P14 on SD/U1 and P10+P11+P15 on U0.
No extra inverse step is needed to certify any of the subset lower bounds.

### Endpoints and scattered errors

Trim both ends of each row **before** taking the union. At four off each end, H has 269 unique pairs
and C/T first open at 35/25. Step 2013's further repair leaves 246 pairs
on 278 events and lowers these to 29/20. H+R gives the same thresholds
with 21 independent clock ties at T escape, versus 20 for the untrimmed
H+R. Dropping one repaired row leaves T at 20 except removal of P09 or
P11 (17) or P15 (16). The [trim grid](../../results/work/W726/trim.tsv)
includes all twelve symmetric trims. For H, T at trim 1..11 is 33 minus
twice the trim. At trim 12 the pieces stop forming the same long alignments
and T falls to 7, C to 11.

**First open depth allowing positional substitutions, without R**

| Premise | Events released | Choices | C | T |
|---|---:|---:|---:|---:|
| H | 1 | 363 | 35 | 25 |
| H | 2 | 65,703 | 33 | 24 |
| Repair | 1 | 278 | 24–25 | 16 |
| Repair | 2 | 38,503 | 21 | 14–15 |

Each value minimizes over the indicated choices, separately by trace.
A release removes only that event, keeping all other members of the
class tied. A cycle still applies to every release set missing its
endpoints and their d predecessors. Across 538 decisions 7,166 signed
cycles sufficed, with separate prime checks, a transposed coverage check
and no inverse-only fallback conflict. The open witnesses in
[positions.tsv](../../results/work/W726/positions.tsv) name released
positions only. They are sensitivity examples, not corrected readings.

For a second error measure, keep the target depth fixed. Each entry below
is a certified minimum **number of false aligned pairs / number of event
changes needed to restore consensus**, simultaneously for all fixed traces.
These are lower bounds. Each of the two objectives has its own proof.

| d | H, T | Repair, T | H, C | Repair, C |
|---:|---:|---:|---:|---:|
| 1 | 59 / 31 | 36 / 21 | 177 / 91 | 118 / 69 |
| 2 | 40 / 21 | 24 / 14 | 118 / 59 | 75 / 44 |
| 3 | 31 / 16 | 18 / 10 | 88 / 44 | 57 / 32 |
| 4 | 25 / 13 | 13 / 8 | 69 / 34 | 45 / 25 |

The [packing proofs](../../results/work/W726/errors.json) use a comparison
only when all its d+1 paired endpoints belong to the same respective
copy components. Within a component predict equality only when the two
sites belong to the same part of its hypothetical letter partition.
Each inconsistent cycle must touch at least one component in which some
required equality is broken. Charge its weight to each such component.
For each component subtract the greatest excess of local charges over
local cost across **all** its partitions. The remaining total is a lower
bound. The optimizer only suggests weights. Scale them by 1,000,000,
round to integers, recompute the penalties, divide and round the lower
bound upwards. The replay checks every positive weight in
[packing-H.tsv](../../results/work/W726/packing-H.tsv) and
[packing-repair.tsv](../../results/work/W726/packing-repair.tsv).
All 512 tiny objective checks pass. At d=19 on the repair the short-cycle
T method gives zero, although the full closure still contradicts an exact
copy. Zero is inconclusive.

### What survives arbitrary reordering of the undealt cards

These are **necessary lower bounds**. Sufficiency stays open. Keep the
nine dealt slots fixed and allow any order of the remaining 74. These proofs
use only the forward rule on copied d+1 strings entirely inside the
specified layout. They do not need identical start padding, a small alphabet
or even injectivity of F. A top 66 makes c1 invalid before any comparison.

| Layout, without R | SD, C | M/U0, C | M/U1, C | SD, T | M/U0, T | M/U1, T |
|---|---:|---:|---:|---:|---:|---:|
| H | ≥36 | ≥43 | ≥43 | ≥15 | ≥17 | ≥16 |
| Repair | ≥27 | ≥29 | ≥21 | ≥6 | ≥8 | ≥7 |

These also apply with R. At d=4, even allowing **any** of the 18 single
or 153 double omissions from H+R, all three rules fail for every head
and both starts under T, hence also C and all shorter histories. At
this depth 36 distinct comparison systems cover the 171 choices.
Eleven SD certificates suffice, independently checked against each
choice. Both M variants were rechecked for all 171. See
[omissions.json](../../results/work/W726/omissions.json).

**The short-depth exclusion also holds without R**, for every head, in
each of two separate cases. Either drop any one or two of the 18 passages,
or keep the full set but release any one or two positions from consensus.
All 171 row choices, 363 single positions and 65,703 pairs are covered.
This does not allow simultaneous omissions *and* position errors.

The no-R run used 36 distinct row systems and 270 larger site releases
from 24 panel chunks. Each received the exact SD check plus both M checks
and the independent M reduction. The [compressed receipt](../../results/work/W726/robust.tsv)
lists the generating omissions. For sites the numbers index the sorted
363 endpoints, zero-based. The first bookkeeping pass over just uncached
site chunks left 7,305 entries out of its count (`outside_direct_chunks` in
[robust.json](../../results/work/W726/robust.json)). The
[independent count](../../results/work/W726/coverage.json) instead
reconstructs every compared d+1 string. A proof still applies if none of
those strings uses a released position. The site proofs cover all but 379
choices this way. The row proofs cover those too. The initial checker
needed distinct markers for absent sites and class representatives. Its
support assertion caught the collision before accepting any count.
No extra search over readings was used.

**M proof.** Freeze an absolute circular coordinate on the tail after c2.
The top is 5, and neither 66 nor 5 was a dealt label. Absolute slots of
the nine dealt labels are unchanged for both starts. Name each other
slot by its occupant just after c2. At a read, the previous top occupies
the absolute slot just queried. Thus the sequence of slot *names* follows
from the glyphs. Let s be the unknown absolute slot of a name. U0 gives
`y = s(current) − 1`. Under U1, the rotation advances the origin by the
queried relative slot, putting it at the last absolute read coordinate.
For c≥4 this gives `y = s(current) − s(previous read) − 1` mod 82.
All comparison endpoints are later. This identity passes 402,000 direct
rank checks.

Eliminate the linear constraints in each prime field. Two different slots
forced equal mod 41 must have opposite parities, since the 82 distinct
positions use every residue exactly once. Add these parity constraints
and check consistency again. A separate dense elimination uses different
comparison trees and tracks slot origins backwards. The full H bound at
T even without the nine slot pins is 15 for both updates. This relaxation
treats the post-c2 slot order as arbitrary.
[Machine outcomes](../../results/work/W726/machine.tsv)

**SD proof.** At constant clock, different current labels sharing a
rank must occupy adjacent positions in the deck before deletion.
Those adjacencies must form disjoint paths compatible with the tail.
This suffices for the reported C bounds. For T the short signed cycles
gave no any-head SD bound. Use
`y = position(current) − [previous precedes current]`.
A tail read is known. A head read has one unknown position and at most
one Boolean correction. Reverse comparisons of the same two labels are
complementary. Integer combinations of the copy equations can cancel
every clock and every unknown position. Each resulting signed sum must
lie at a multiple of 82 inside the interval allowed by the remaining
order bits.

The sequence of attempts matters for interpreting the negative.

* A first constraint search over weights −3..3 had 48 distinct equation sets
  across 50 queries. Fourteen queries timed out. The rest produced no witness.
  These attempts give **no** exclusion. The short integer-kernel search
  then certified d through 11 for H. That already covers H+R, even though
  searching H+R directly only got through 9. The failed direct CP attempt
  produced no witness to corrupt. The broken-witness check was instead
  applied to the successful H certificate and rejected it.
* Euclidean elimination and integer lattice reduction produced useful
  rows but no stronger single interval. Simultaneous integer lifts
  reached d=14 on H and d=3 on the repair. For a row whose interval
  contains only one multiple of 82 that value is forced. If a weighted
  combination of these required values exceeds its maximum over even
  independent Boolean corrections, there is a contradiction.
* On the repair, add that every directed cycle of strict order
  comparisons must have at least one true edge and one false edge.
  The d=5 proof rejects all 128 possible lift tuples on H's repaired
  geometry and 64 with R. A common inequality can eliminate several
  tuples. The [compact certificate](../../results/work/W726/cover.json)
  for repaired d=5 needs only 15 such inequalities, and raw d=14 needs
  one. The verifier reconstructs each original comparison from the
  coordinates, checks cancellation of all unknowns, enumerates all
  multiples in every used interval and checks the signed upper bounds
  using only integer arithmetic. It also rejects eight damaged proofs.
* At raw d=15 the sequential test separated 43 of 96 tuples before an
  unresolved case. The compact test started at a central unresolved
  tuple there and on repaired d=6 (1,920 tuples). **Both depths remain
  UNKNOWN for unrestricted heads.** No feasible deck follows from an
  unsuccessful separation.

The broader methods were tested on 96 further supplied-order positives.
All were accepted at their true depths. All 64 M cases agree on 64,000
slot reads. All 32 SD cases agree on 32,288 formal expansions and pass
the restricted lift checks. The 16 full SD proposals at the two critical
depths correctly produced no contradiction. See
[plant_universal.json](../../results/work/W726/plant_universal.json).

### Why an open boundary is not a lead

**Random heads.** Of 99 heads one starts with 66. Its three c1 rules
are invalid and all its c3 rules are retained. The other heads contribute
six rules each. There are 591 valid trace draws, shared across both deck
names. No redraw. All 7,092 valid rule/mode/premise boundaries were
independently checked at 11,820 in-range neighbouring depths.

| Group, with or without R | C, 591 draws | T, 591 draws |
|---|---|---|
| A | 589 at 28, two at 27 | 586 at 15, five at 14 |
| B or H | All fail through 34 | 583 at 33, eight at 32 |

The null grid stops at 34. Its code 35 means no escape in that grid.
With the second control, 99 jointly shifted layouts × 12 traces, T first
escapes at median 16 for A, 26 for B and 28 for H+R among finite cases.
Ranges are 9–28, 12–43 and 24–43 respectively. Four shifts put R immediately
after the common prefix and leave H+R in conflict at full history on all
12 traces. Those 48 cases have code −1. First escape equals the first
forest depth in 1,185/1,188 A, 1,179/1,188 B and 1,179/1,188 H+R cases
including matching no-escape codes. These are descriptive controls on
known windows, with dependencies across traces. No p-value or label-order
preference is inferred.

**Finite-alphabet count.** Even limiting the source to 27 named symbols
does little to distinguish the open cases. Here is a counting argument
for the unrestricted F, without generating a naming or a clock.

1. The first open cells of the main and repaired groups have no inverse
   unions after initialization. For different current classes sharing a
   history, a connected clock pair therefore already has different adjusted
   ranks. For disconnected components, equality forbids just one relative
   shift. At most 13 comparisons with distinct clocks and different classes
   occur per geometry. A uniform independent shift per component thus has
   positive probability of avoiding every forbidden shift by the union
   bound. C needs no choice.
2. Require distinct names for the different current classes of each forced
   history. To keep two *different* histories distinct, compute the rank of
   equating their names positionwise, i.e. successful class unions. Different
   pad lengths already distinguish them. For ranks 1–4, require different
   names on just the first unequal pair. The resulting inequality graph
   has degeneracy at most 3 across 52 settings. Reversing a minimum-degree
   deletion order therefore leaves at least s = alphabet size minus the
   degeneracy choices at every step.
3. For each of the J remaining history pairs, collapse requires at least
   five independent agreements. In the above order, every vertex after
   the first in each equality component must match an already assigned
   name. With uniform choice among available names, this has probability
   at most s⁻⁵, without an independence assumption between pairs.
   Each complete naming has probability at most s⁻ᴺ for N classes.
   At least `s^N − J s^(N−5)` namings therefore avoid every collision.
   On each resulting history the specified partial table is injective
   and can be extended because at most 37 of 82 outputs are required.

For H+R at T depth 33 and c3, N=647, s=25 for EN27 and J=237,523.
The bound exceeds **2³⁰⁰⁴** distinct symbol strings. These are unrestricted
strings with separately extensible tables. They have no claimed language,
source prior or common fitted key. The 120 tiny counts all respect exhaustive
totals. The independent recheck covers H+R on both layouts and starts,
both clock modes and three alphabet sizes.
[Counts](../../results/work/W726/counting.tsv)

### Controls and the role of inverse inference

* Exhaustive two-letter tables, all observed strings and all copy partitions
  for two length-3 panels mod 2 at depths 0..2 and two length-2 panels mod 6
  at depths 0..1, both clocks, give 155,712 decisions. All 74,404 reachable
  cases survive. Of the impossible ones 74,868 fail and 6,440 stay open.
  There are 768 conflicts requiring inverse propagation after prefix merging.
* All 336 initial nonlinear copy plants pass the true depth with both
  languages, all traces and both clocks. At d−1 all 240 controls with true
  d=1,2,4,12,24 reject. With true d=34, C rejects all 24 shorter tests and
  T rejects none. This is a direct power limit near the T boundary.
* The four-panel inverse controls give 768 clean acceptances and 2,304
  corruptions rejected exactly in rounds 2,6,22 or 65. Error 1 fails both
  primes, 2 only 41, and 41 only 2. Removing the second pair's clock bridge
  leaves all 1,536 T controls open. Thus the absence of an inverse-only
  Eye conflict is meaningful within this test.
* The clean d=4 source-edit controls pass 96/96. Re-encoding one letter
  affects only its own rank and the next four, even though the physical
  deck can diverge thereafter. All 30,768 altered rank packets were checked
  by both closures and 1,104 sampled mutations also passed complete physical
  encoding, rank and inverse checks.

| d=4 samples | Total | Necessarily detected | Invisible to forward equations | Actually rejected |
|---|---:|---:|---:|---:|
| H, C | 8,712 | 7,752 | 0 | 8,710 |
| H, T | 8,712 | 7,152 | 600 | 8,109 |
| Repair, C | 6,672 | 5,520 | 0 | 6,672 |
| Repair, T | 6,672 | 4,776 | 504 | 6,161 |

To see the distinction, connect each clock to a node for the forced
(history, current) combination. A single substitution changes only a
short interval of ranks. Contract all unchanged edges. A loop on the
first changed edge forces that rank change to be zero, impossible by
injectivity. A forest on the remaining edges can absorb every perturbation.
Otherwise the cycle rank r counts residual checks. In the ideal uniform
noise control a non-loop first edge has miss probability 82⁻ʳ, because
the allowable perturbations are vertex differences and that first
difference is uniform before conditioning. This is not a language model.
The loop test agrees with a separate unaffected-path calculation at
all 44 depths. An independent rank calculation and 54 exhaustive tiny
perturbation checks pass.

At d=4 the T forests occur at 25/363 raw positions and 21/278 repaired
positions. All 1,104 forest mutations escaped. Twelve further escapes
(two C and ten T) all had one residual check. None of the marked changes
escaped, and no mutation required a second-round conflict. These are
the same controls replayed for diagnosis. See
[substitutions.tsv](../../results/work/W726/substitutions.tsv) and
[visibility.json](../../results/work/W726/visibility.json).

## Limits

* These are conditional contradictions for a shared, time-invariant
  table of **consecutive** recent plaintext letters, a common clock and
  the stated rank rules. The rank data alone provide no literal reading.
  Neither an atlas isomorphism nor a literal glyph rejoin guarantees a
  plaintext copy. The cleaned geometry is another hypothesis.
* The 33 and 43 bounds apply to the two specified decks. The broader
  proofs retain the nine dealt slots and fixed updates. They do not
  rule out other head orders at the fixed-deck boundaries, independent
  panel clocks, interruptions, an additional persistent state or other
  emission laws. None of the auxiliary search failures supplies a negative.
* The finite-alphabet calculation permits arbitrary strings and freely
  varying tables across alternatives. It is not a language prior. The
  controls use overlapping events and reused templates. No trial is a
  fresh Eye holdout and no result is an independent statistical lead.
  No fitted Eye key, plaintext candidate, readability selection or
  recovery gate was attempted.
* The prescribed grid, arbitrary subset analysis, two descriptive null
  constructions, two kinds of copy damage, broader head-order proofs
  and positive controls are complete. More draws from the same head
  null cannot settle whether the copying premise is true. That is why
  this screen stops here.

Artifact check on the actual unstaged W726 files gives 58 results,
2,990,374 bytes in all and 812,961 bytes maximum. All JSON and TSV files
parse, all 31 scripts compile, and the local links resolve. The repository
budget checker sees zero staged paths. No bulk output remains. No
commit or push was made.

## Next

One possible follow-up, estimated 60–90 minutes on one CPU, is to test
whether the **repaired** 246-pair geometry still forces d>4 for every
tail-preserving order after an arbitrary single position is released.
The fixed-deck certificates and the full-atlas arbitrary-order coverage
do not jointly establish that stronger statement. A useful answer would
need a verified inequality or slot contradiction for each release.

WORK_SUMMARY id=W726 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
