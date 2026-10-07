# Finite source-text test for fixed-depth insertion

## Claim and scope

This is a prospective source-only test for the fixed-depth insertion operation
whose repeated-output ranks have the affine form in
`results/fixed_insertion_design_v1/AFFINE_RANK_THEOREM.md`. It uses no Eye
plaintext or cipher run. A result can reject the conjunction of (a) the frozen
source pool and normalizations below, (b) the stated excerpt lengths and
framing, and (c) a common-reset deterministic insertion deck with one
injective stationary plaintext-character-to-rank map. It cannot identify the
author's source or exclude other editions, texts, encodings, or mechanisms.

Under that mechanism, equal plaintext prefixes from the common reset produce
equal ciphertext prefixes. At their first different plaintext character, an
injective rank map selects different ranks, and a permutation deck emits
different labels. Thus the recorded E1/W1/E2 24-character common prefix and
three pairwise distinct characters at index 24 are valid source filters.
This fact does not authorize the old action-window equalities
`E2[46:53]=E2[81:88]` or the 14 trimmed equalities: those belonged to another
action hypothesis.

## Frozen finite pool and candidate generation

Use only the complete archived Project Gutenberg 45046 Finnish stream and
the four policies already pinned in `notes/WHOLE_FINNISH_SOURCE.md`: uppercase
and retain A-Z plus Å/Ä/Ö, or fold those three one-to-one to A/A/O; in each
case run both letters-only and letters-with-collapsed-spaces. Apply the
documented trimming and boundary rules exactly. Admit every contiguous
normalized excerpt of lengths 98 (E1), 102 (W1), and 117 (E2), including
paratext and boundary-crossing excerpts; preserve different offsets as
different candidates even when their contents match. Do not add source
rewriting, padding, story-only restrictions, or extra normalization.

For each policy, index length-24 prefixes at all valid starts. For each E2
start `z`, retrieve all E1 starts `x` and W1 starts `y` with the same 24-unit
prefix. Retain the ordered triple `(x,y,z)` only if the three units at relative
index 24 are pairwise different. This is a complete enumeration of the frozen
pool under the stated prefix premise: every qualifying source triple has
exactly one such set of starts and will be visited. Prefix/hash indexes may
accelerate lookup, but byte-for-byte normalized substring checks must resolve
hash matches. The saved Finnish note's 28/48/28/48 old triples are not counts
for this new test; its preliminary repeat filter must not be applied.

For every retained triple, materialize only the character observations at the
registered body offsets that enter the new constraints. For each body reset,
derive the affine rank form for every ciphertext event to which the theorem
applies: a repeated label other than the current pivot. An immediate repeat
of the pivot supplies rank `k`; a first occurrence has no affine rank form
because its side-local initial order is unknown. Use ciphertext history alone
to build the theorem's owner routing, recent-label set `S`, and coefficients.
The side bits are shared across all bodies because the reset deck and insertion
depth are common.

For events `i,j` with affine rank forms, impose equality of their ranks whenever
the candidate source characters at those positions are equal. The forms are
affine in uncentered side bits `L`, so retain their constant terms. Substitute
`x_s=2L_s-1` using the theorem before forming the matrix: the common centered
constant cancels in a pairwise rank difference, giving homogeneous equations
`D x=0`. Do not drop affine constants before this transformation. This is the
new source-conditioned constraint.
Also require distinct source characters to have distinct ranks whenever both
events have determined ranks; these are injectivity inequalities, checked on
sign assignments rather than added to the linear system. Immediate-pivot
rank-`k` observations can participate in these equality/inequality checks.
Do not infer plaintext equality from repeated ciphertext labels. The candidate
text supplies the equality relation; ciphertext history supplies the rank
forms.

Reduce the homogeneous centered system over the declared prime from the
recovery design (or another recorded prime greater than 83). Full rank 82
rejects the triple, since no sign vector lies in its nullspace. For nullity
`d` from 1 through 17, enumerate all projective free-coordinate sign
assignments (fix one free coordinate to +1, enumerate the rest in {-1,+1},
and test both global orientations); this is exhaustive for sign vectors in
that nullspace. For larger nullity, an imposed enumeration cap makes the
result **unresolved**, not rejected. For every sign vector, verify the
original integer rank equalities, all rank bounds, the exact number `k` of
left-side bits, and all source-character injectivity inequalities. Any
modular exclusion must be based on correctly constructed centered equations.

This is a necessary-condition screen, not a complete known-plaintext decoder.
A surviving sign vector still needs compatible ranks for every used
character, initial-order bindings for first occurrences, and literal
full-body reencryption under a single recovered deck, rank map, insertion
depth, and common reset. Only that literal replay can certify a witness.

## Cost and reporting

Let `M` be the normalized stream length, `T` the number of prefix-supported
triples after divergence filtering, and `q` the number of eligible affine
events across the three bodies. Normalization and indexing are linear in `M`;
prefix lookup is linear in the index construction plus matches returned.
Constructing forms is linear in the ciphertext event count with suitable
last-time/owner indexes. A dense Gaussian elimination costs at most
`O(82^3)` per triple (sparse elimination can be used without changing the
test); the constraint matrix has at most `q-1` independent comparison rows
per plaintext symbol grouping. Sign-vector verification costs `O(q)` per
candidate. Report per policy: pool lengths and hashes, triple count, counts by
modular rank/nullity, rejected/accepted/unresolved counts, and a certificate
for each rejection. A rejection certificate records the source offsets and
excerpt hashes, matrix rank and prime, and enough row provenance to reproduce
the rank/equality calculation; do not export source text.

Independent validation should implement normalized offset enumeration and
the affine forms separately from the producer, then compare (1) all four
normalized lengths and prefix-supported offset sets, (2) every generated
event form against literal selected ranks on small synthetic decks, (3) the
side-bit equality equations and modular ranks, and (4) any proposed witness
against an independently written literal insertion/re-encryption routine.
Include tiny exhaustive controls covering left/right sides, pivot repeats,
first occurrences, immediate repeats, and at least two resets sharing the
same deck. Calibration text and decks should be generated in memory and must
not be reported as source or Eye evidence. No actual Eye run is part of this
protocol.

## Additional archived constraints safe to carry forward

The shared-prefix/divergence condition above is the additional saved
constraint. Equality at a character position implies equal ciphertext only
when the full pre-event states are equal. A sufficient condition is a common
reset and identical entire preceding plaintext prefixes; a separately proved
equality of full states also suffices. Equal characters at arbitrary
corresponding positions after different prefixes do not imply equal outputs.
Likewise, unequal characters imply unequal outputs only from equal pre-event
states, by injectivity and the permutation deck. No old guessed equalities
between action windows carry forward as unconditional invariants for
fixed-depth insertion.
