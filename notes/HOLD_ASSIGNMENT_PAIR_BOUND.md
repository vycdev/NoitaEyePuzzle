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
