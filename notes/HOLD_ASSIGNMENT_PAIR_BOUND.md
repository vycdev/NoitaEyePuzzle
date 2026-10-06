# A stronger necessary support bound for a fixed-hold permutation cipher

This follow-up strengthens a specified support relaxation. It does not solve
for an initial deck, base permutation, plaintext key or encoded content.

## Model and bound

Each event emits a selected card, swaps it with a fixed held position, then
applies the same permutation `B`, with `B[hold]=hold`. Every body resets to
one common unknown initial deck. Relabeling coordinates by that initial deck
gauges it to identity while also relabeling the base, hold and plaintext
positions. Plaintext uses one arbitrary shared support of nonheld positions;
no guessed equality of text across messages is imposed.

Literal replay of ciphertext through hold-only swaps gives frame coordinates.
For each nonheld coordinate `x`, let `T_x` be its observed local event times,
with time zero restarting in each body. In a base cycle of length `L`, its
required plaintext addresses are a translation of `T_x mod L`. Different
coordinates in that cycle must have distinct addresses. See the original
[model derivation](GENERAL_ORBITS.md) for the frame recurrence and old
four-heavy-label relaxation.

The new method designates the eight coordinates with the largest `|T_x|`,
breaking ties by numeric coordinate. For a proposed cycle and subset of
designated labels, define `s_x = |T_x mod L|`, `I = sum s_x`, and `m_xy` as
the largest intersection of the two residue sets under any **nonzero** relative
translation. Distinct addresses require that translation to be nonzero.

If `c_r` is the incidence count at residue `r`, then
`sum c_r^2 <= I + 2 sum m_xy`. Consequently the union needs at least
`ceil(I^2 / (I + 2 sum m_xy))` positions, by the square-sum inequality.
The largest individual set size is another lower bound. Independent pair
maxima need not be attainable simultaneously; using them can only weaken
this union bound.

A subset dynamic program assigns every designated label exactly once and
covers all nonheld coordinates with arbitrary cycle lengths. For a cycle's
remaining positions, it keeps the existing order-statistic lower bound over
nondesignated labels. It permits their reuse between relaxed cycles, so it
does not enforce a full assignment or prove feasibility. The result is a
necessary lower bound on plaintext support.

The pair approximation may be weaker than the exact translated union for
four designated labels in some cases. A production caller must therefore
compute both bounds on the **same input** and explicitly take their maximum.
The new library alone does not perform that combination.

## Independent and physical controls

The producer's singleton example with 12 coordinates gives a new bound of
8, versus the four-heavy relaxation's 4; the exact support requirement is 12.
The source also checks 20 fixed-seed tiny cases against a direct oracle.

An [independent exhaustive audit](../results/hold_assignment_bound_independent_v1/review.json)
covers all 2,800 assignments of nonempty subsets of `{0,1,2}` to one through
four labels. It checks 108,983 cycle-floor cases against literal injective
address enumeration and 5,600 global bounds against complete partition/address
enumeration. All bounds remain at or below their exact oracles.

A [physical synthetic control](../results/hold_assignment_physical_calibration_v1/DESIGN.md)
uses 83 cards, a shared 27-position plaintext support and base cycles of lengths
`2,3,5,7,11,13,17,24`, with the held position fixed. Nine independently generated
messages share one shuffled initial deck and reset policy. Literal encryption
and frame replay verify all 1,027 events and observe every nonheld coordinate.
The pair bound is 15; the four-heavy bound is 12; both correctly permit the
planted support of 27.

The [physical independent audit](../results/hold_assignment_physical_independent_v1/review.json)
regenerates the frozen recipe and checks the physical moves, gauge, frame
extraction and `B^t(frame) = decoded position` recurrence. It reproduces support
27 and both bounds. Generated keys and messages were reconstructed from the
seed because the producer did not save them separately. Bound computations
invoke the reviewed implementations; their independent tiny oracle coverage
is reported separately above. No actual Eye data is part of these controls.

An [equivalent cached implementation](../results/hold_assignment_bound_optimized_v1/COMPLETION.json)
computes each pair's maximum overlap once per cycle length instead of once
per subset. It matches values and metadata on the 20 abstract controls and
the same physical fixture, reducing that fixture's bound computation from
17.49 to 6.91 seconds. A source review confirms the subset sums and integer
rounding preserve the formula. This timing is one synthetic profile, not a
guarantee for every actual candidate hold.

## First-eight screen

The [fresh STARTED record](../results/hold_assignment_first_eight_screen_v1/STARTED.json)
declares all 83 possible held labels and the complete model before reading or
hashing the isolated input. Every candidate computes the four-heavy and new
eight-designated bounds on the same frame sets, then explicitly takes their
maximum. The runner uses three subprocesses, a 60-second limit per hold and
no retries. Missing coordinates, errors or timeouts would remain UNKNOWN
and prevent a global minimum claim.

The [completed producer run](../results/hold_assignment_first_eight_screen_v1/completion.json)
has 82 valid bounds, one forbidden hold (66), and no UNKNOWN cases. The new
bound is 20 for 81 valid holds and 21 for hold 64. Its global minimum is 20.
The freshly computed four-heavy values are 17 except for holds 8 and 54,
where they are 18. Thus the producer's same-input global comparison is
17 to 20. The historical four-heavy result of 18 used all nine bodies and
is a different input; it is not silently substituted for this comparison.

The [independent actual audit](../results/hold_assignment_actual_independent_v1/review.json)
reconstructs all frame time sets, checks every candidate hold and independently
implements the pair bound and partition dynamic program in C++. Its calculation
is clipped at 20: all 82 valid holds reach that threshold, and hold 66 independently
fails the literal nonheld-selection rule. This certifies **at least 20 for every
valid hold**, rather than independently reproducing the producer's exact value
21 for hold 64 or its exact relaxation minimum. The audit checks the reported
four-heavy values only for combination arithmetic; it does not recompute them.
Its 24 tiny synthetic controls stay below their exhaustive exact optima.

The [successful receipt](../results/hold_assignment_actual_independent_v1/COMPLETION.json)
identifies attempt 08. Earlier failed or capped attempts, source repairs and
logs remain preserved. They are not extra completed tests or exclusions.
Only the isolated first eight bodies were used, with 914 events and initial
markers omitted. These bodies have been used extensively in prior work; this
is not blind validation and does not establish ninth-message consistency.

This necessary bound rules out support sizes at most 19 **only within the
complete declared model**. A support of 20 is not a realizable-key witness,
and 27-position models remain unresolved. The bound concerns code positions,
not the inventory of a language or script under arbitrary encodings. No
complete key, plaintext or explanation of initial markers follows.

The driver source review and subsequent corrections are preserved. Before
the first actual run, root added verification of the dependency files' actual
bytes, and changed child output from a pipe to exclusive per-hold logs. The
original pipe scheduler could have waited for a child to exit while its full
JSON output blocked on the pipe buffer. No actual run used that version.
The corrected runner SHA is
`16b2ede8ddee4a082b54fbbed340d1d06662ec058f1c511a8526d790b45f82e4`.
An [independent review addendum](../results/hold_assignment_first_eight_driver_review_v1/review_addendum.json)
checks both repairs and corrects its earlier inaccurate warning about direct
child writes: the children print to logs, while the parent writes records.

## All-occupant follow-up: synthetic only

The [new bound](../scripts/hold_occupant_bound.py) counts the combined demands
of every proposed occupant inside a cycle. For a fixed designated subset H
in a length-L cycle, choose m=L-|H| distinct fillers from pool U. Let s_x be
the residue-set size and M_xy the maximum pair intersection at a nonzero
relative translation. A lower bound I_min on total incidence is the sum of
designated sizes plus the m smallest filler sizes. An upper bound M_upper
on pair intersections is the sum of H-H maxima, the m largest H-to-filler
aggregate scores, and the largest choose(m,2) filler-pair maxima.

The cycle needs at least `ceil(I_min^2/(I_min+2*M_upper))` positions. The
ratio increases with incidence and decreases with pair overlap, so separately
relaxing the two quantities is sound. Take its maximum with the existing
cycle floor. The partition program still permits filler reuse between cycles;
this is not an exact assignment or key witness.

An [independent implementation](../results/hold_global_matching_design_v1/attempt_03/review.json)
reproduces all 36 small cases, cycle tables and exact partition/address oracles.
The twelve-label singleton bound rises from 8 to 12. A non-singleton cycle
example rises from 3 to its exact minimum 4. Failed verifier attempts remain
preserved: the first omitted the H-H pair term, and a later attempt had an
incorrect repository path. The passing audit includes the missing term.

Two [physical plants](../results/hold_occupant_physical_v1/bound_apply_v1/COMPLETION.json)
each use 83 cards, eight reset bodies, 914 events and a shared support of 27.
Their base partitions are 2+3+5+7+11+13+17+24 and 2+3+77. Global bounds rise
from 20 to 22 and from 20 to 23, respectively. All per-cycle floors remain
below the literal planted support, and both frame recurrences pass. These
values describe constructed plants, not the Eye messages.

A separate [common-prefix equivalence](../results/hold_common_prefix_normalization_v1/DESIGN.md)
shows that if every body starts with the same card c, its common post-event
deck can be the suffix reset. Relabeling positions by that deck makes the
reset identity and the held label c. Support size is preserved; a constructive
converse prepends c using one code position in the nonempty support. Four
forward and four converse physical cases check this transform. It need not
preserve extra constraints on a known initial deck or first plaintext.
A separate [source review](../results/hold_common_prefix_source_review_v1/review.json)
confirms the algebra; its [correction](../results/hold_common_prefix_source_review_v1/CORRECTION.json)
notes that unequal first outputs necessarily leave unequal cards at the hold.
No actual shared-prefix check or suffix-bound run was performed here.

The competing [single-residue incidence relaxation](../results/hold_all_label_incidence_design_v1/DESIGN.md)
cannot improve the current actual bound: its admissible single-82-cycle
candidate costs at most `sum ceil(n_b/82) <= 19` for eight nonempty bodies
totalling 914 events. This is a ceiling on the proposed relaxation, not on
the true required support. It is deferred without an Eye experiment.

## Normalized first-eight screen: support at least 24

The [new protocol](../results/hold_normalized_actual_v1/STARTED.json) freezes
one shared-prefix check and the reviewed all-occupant bound before reading
the isolated first-eight input. Every body starts with card 66. Removing
exactly that first event from each body leaves 906 events; hold-only replay
from identity with hold 66 observes all 82 other frame positions. Local time
restarts at zero for each suffix. Ciphertext card 66 can recur; selecting
frame position 66 is forbidden. The independent replay counted 13 permitted
recurrences of card 66 and no forbidden frame selections.

The [producer](../results/hold_normalized_actual_v1/COMPLETION.json) and a
separate [independent implementation](../results/hold_normalized_independent_v1/COMPLETION.json)
both give baseline 20 and enhanced lower bound **24**. The independent result
was frozen before the worker saw producer values. Its extractor uses literal
deck searches and its overlap calculation uses explicit residue sets. It
passed 36 exact tiny controls and a fresh 83-card physical normalization plant.
Early independent fixture/guard failures were preserved and repaired before
the actual run. Producer runtime was 4.375 seconds with an external 60-second
deadline; no cap or error supplied the bound.

The subsequent [frozen-result comparison](../results/hold_normalized_independent_v1/comparison_v1/comparison.json)
matches every one of the 82 time sets, eight frame sequences, 42,496 baseline
and enhanced table cells, designated labels, global floors and both DP paths.
It rereads only the fresh result artifacts, without reopening the actual input.

By the shared-prefix equivalence, the support bound applies to the original
common-reset fixed-hold body model for every possible initial held-card label.
It excludes **supports of 23 or fewer** under exactly that model. A
27-position support remains open. The mathematical relaxation's minimizing
path uses lengths 8,37,37 with floors 8,8,8; that path is not a valid full
assignment because filler identities may be reused between cycles.

This screen uses the same extensively reused first eight bodies, with initial
markers omitted. It provides neither a key nor content, does not validate the
ninth message or explain markers, and is not a general language/script
exclusion. The earlier bound of 20 remains a separate completed experiment;
the new value comes from the normalized suffix and stronger constraint.

## Group all cycles of each length

The first [grouped-cycle implementation](../results/hold_cycle_group_design_v1/group_bound_controls.py)
kept single-cycle transitions available beside grouped transitions. Its local
cut was valid but globally dominated by the cheaper single-cycle path. The
[independent audit](../results/hold_cycle_group_review_v1/COMPLETION.json)
confirmed that behavior; that implementation did not improve the global bound.

The corrected [once-per-length implementation](../scripts/hold_length_group_bound.py)
processes each cycle length exactly once. For a group of `r` length-`L` cycles
containing designated labels `H`, it assigns `m = rL - |H|` distinct filler
labels within that group. The group moment bound uses all `H-H` pair maxima,
the largest `m` filler cross-scores, and the largest `K` distinct filler-pair
maxima, where `K = floor(m/L) * choose(L,2) + choose(m mod L,2)`. A min-plus
allocation computes the group baseline over distributions of `H` among its
cycles. The outer DP snapshots states before each length, preventing repeated
use of that length. Filler identities may be reused between different lengths,
so this remains a necessary-bound relaxation, not a full assignment solver.

Independent [tiny controls](../results/hold_length_group_independent_v1/COMPLETION.json)
cover 36 seeded cases with exact partition/address oracles. A fixed exhaustive
four-label search found a strict global witness: the old bound is 1, the
once-per-length bound is 2, and the exact optimum is 2. The producer's
[controls](../results/hold_length_group_controls_v1/COMPLETION.json) also pass
36 cases plus this witness. A separate [source and table audit](../results/hold_length_group_root_review_v1/attempt_03/COMPLETION.json)
matched all individual and grouped table cells, bounds and traces on both
36-case menus and the strict witness.

The producer's two [physical calibrations](../results/hold_length_group_physical_v1/COMPLETION.json)
use constructed 83-card keys with support 27. Across both, 906 recurrence
checks pass; one plant with cycle lengths `7,7,17,17,17,17` raises the bound
from 18 to 20, while the mixed-length plant leaves it at 21. An independent
frame extraction replay of the first plant also gives 18 to 20 and checks all
906 suffix events. These are synthetic capability checks only.

For the isolated first eight bodies, the independently frozen
[actual result](../results/hold_length_group_actual_independent_v1/attempt_05/COMPLETION.json)
and producer result give baseline 24 and grouped bound 25. The input hash
matches the brief; all eight first cards are 66, and dropping that shared
event leaves 906 suffix events and 82 nonheld frame positions. The grouped
minimizing path uses five length-2 cycles at cost 9, one length-35 cycle at
cost 8 and one length-37 cycle at cost 8. The [artifact comparison](../results/hold_length_group_actual_independent_v1/attempt_05/comparison/attempt_02/comparison.json)
matches all 82 frame-time sets, 20,992 individual-table cells and 96,512
grouped-table cells, designated labels, bounds and the grouped path. The
independent result did not retain per-body extracted sequences or a baseline
path, so those were not independently compared; no input was reread for the
comparison.

A separate [baseline-path cell check](../results/hold_length_group_actual_independent_v1/attempt_05/comparison/pathcheck_v1/result.json)
confirms that each of the producer's three baseline path entries matches its
independently rebuilt individual-table cell. The entries cover 82 positions,
cover designated labels once, and sum to 24. This establishes path validity
against those cells only; it is not independent baseline-path equality or an
independently recomputed minimum.

Thus this result excludes support sizes at most **24** only under the declared
fixed-hold model with the shared first-card normalization. A support of 25 is
not a key witness, and support 27 remains open. The grouped path permits filler
reuse across lengths and proves neither a realizable assignment nor a
plaintext. These extensively reused first-eight bodies do not validate the
ninth message or explain initial markers.

## Cross-length filler prices: controlled follow-up

Simply subtracting the largest possible filler-price sum from each existing
identity-independent group floor cannot improve the bound. Every valid filler
partition is already among the independent choices and uses each price once;
after the price sum is restored, the relaxed minimum is at most the old path
cost. The [finite dominance audit](../results/hold_cross_length_prices_design_v1/attempt_02/COMPLETION.json)
confirms this accounting on 48 constructed cases. No Eye run was needed.

A different bound retains each filler's incidence size. For a fixed group
overlap upper bound `M`, the function `f(I)=I^2/(I+2M)` is convex. Its lower
tangent at `x0` has slope `x0*(x0+4M)/(x0+2M)^2` and intercept
`-2M*x0^2/(x0+2M)^2`. Subtract filler prices, choose the required number of
smallest tangent coefficients, and combine this floor with the priced old
group floor. Minimize over the same once-per-length partition program, restore
the sum of all filler prices and round up only at the end. The zero-denominator
case uses the continuous `M=0` identity. The
[root proof review](../results/hold_cross_length_prices_root_review_v1/result.json)
records why this is sound; it does not require the priced objective to be
concave in prices.

The initial six-case menu had five already-exact baselines, so its failure to
improve supplied little capability evidence. A separately frozen sparse menu
then found two strict improvements from 2 to exact optimum 3, but both used an
empty time set. A subsequent [all-nonempty menu](../results/hold_nonempty_tangent_controls_v1/COMPLETION.json)
sampled 19 schedules and selected six with a real baseline gap. One improved
from 3 to exact optimum 4. Root [independently enumerated all 120 base permutations](../results/hold_cross_length_prices_root_review_v1/nonempty_v1/COMPLETION.json)
for that five-label witness, confirming the optimum without the subset-partition
oracle. Earlier failures and fixed menus remain preserved.

The scalable [fixed-point implementation](../scripts/hold_priced_bound_v3.py)
precomputes group transitions and floors each rational transition at scale
1,000,000 before integer min-plus DP. Since each transition is rounded down,
the DP cannot overstate the priced lower bound; it restores the exactly scaled
total filler price and rounds up only at the end. The [tiny parity menu](../results/hold_priced_scalable_v1/attempt_06/tiny_checkpoint.json)
matches the earlier rational implementation on 126 vectors across four cases,
including the all-nonempty 3-to-4 strict witness.

On a constructed 83-card, support-27 plant with 906 events, the heterogeneous
even-label price vector completed in 38.484 seconds. Its priced bound was 5
(fixed-point value 9/2), weaker than the unpriced grouped bound 20; combining
the bounds therefore still gives 20. Two true group floors were checked. The
[independent review](../results/hold_priced_independent_v1/attempt_08_review.json)
verified the frozen hashes, values, support ceiling and runtime. This is a
full-size synthetic runtime/capability check, not a strict full-size
improvement. Uniform prices cancel because every complete allocation uses the
same total number of filler slots, so that price vector cannot improve the
unpriced global bound. No priced run was made on the isolated first-eight
input; its previously established fixed-hold lower bound remains **25**.

An optional integer-occupancy line gives another valid group floor. If `v_j`
is the positive occupancy of a used residue, then for each integer `q >= 1`,
`choose(v_j, 2) >= q*v_j - q*(q+1)/2`. Summing and using the pair-overlap
upper bound `M` yields `U >= 2*(q*I-M)/(q*(q+1))`, where `I` is incidence and
`U` is the number of occupied residues. A realizable scalar example with
`I=14`, `M=3`, `U=11` raises the rounded floor from 10 to 11; 50,624 scalar
checks passed. However, a separate 60-schedule small-case menu changed zero
group cells and zero global bounds. The [independent inequality audit](../results/hold_priced_independent_v1/integer_occupancy_v1/COMPLETION.json)
checked 3,905 finite vectors. Thus the inequality is sound, but useful
strengthening in the hold-bound schedules has not been demonstrated.

Before any actual-data priced run, the next gate is a principled full-size
synthetic plant where the heterogeneous priced DP strictly improves the
unpriced grouped global bound, with independent validation of the resulting
path and bound. Earlier failed and capped attempts remain preserved in their
attempt directories; none is treated as a pass or used to change the frozen
menu retroactively.

The next [synthetic price-search attempts](../results/hold_price_search_design_v1/attempt_05/COMPLETION.json)
did not pass that gate. A path-use half-step produced a bound of -11 instead
of 20. A policy that freezes each transition's best branch at zero prices
selected the old floor in all 89,387 transitions; it retained the zero vector
and bound 20. That latter attempt took 74.375 seconds against its 60-second
cap and is recorded as UNKNOWN_CAP. Stale output prose and a post-write print
error are disclosed separately; its saved values are diagnostics only.

There is a general reason to stop that zero-price branch-selection policy.
At zero prices, each tangent has nonnegative slope, so minimizing its cost
over the filler subset evaluates it at the smallest possible incidence,
`I_min`. The tangent is at most `f(I_min)`, while the existing group floor is
already at least `ceil(f(I_min))` with the same pair bound. Thus an old-first
tie rule always selects the old floor, for every input. Fixing those choices
reduces the search to the already dominated identity-blind price model.
The [independent source proof and exact controls](../results/hold_zero_branch_dominance_review_v1/review.json)
check 24 small cases and 612 group records. This prevents an ineffective
optimization route; it does not rule out heterogeneous prices that activate
tangents, other branch choices, or a stronger bound. The actual Eye bound is
still **25**, and no new actual price run was made.
