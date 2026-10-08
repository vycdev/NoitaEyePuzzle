# One observed fixed CLEAR label in growing LZW

## Hypothesis and novelty

Test a specific control operation: exactly one of the 83 observed labels is a
fixed CLEAR code. Every occurrence emits no plaintext and resets the LZW
dictionary. Each body also starts from the same reset dictionary. All remaining
labels use one injective label-to-dictionary-index map shared across bodies and
segments. The initial dictionary has common size `m`. There is no end code.

This is a new, finite-control branch relative to the saved arbitrary reset
interval tests: reset positions are determined by occurrences of one observed
label, not chosen freely to hit repeated-pair intervals. It does not assume a
historical connection. It tests the explicitly stated compression mechanism.

## Necessary tests for one candidate clear label

For each candidate label `c`, split each body at every occurrence of `c`,
discard the clear events, and retain empty segments. The body boundary is also a
reset. Clear events do not advance the data-event position.

1. **Pair uniqueness.** Each reset-free segment must contain no repeated
   directed adjacent pair of data labels. Under canonical greedy LZW with a
   stable injective code-label map, a repeated pair cannot be emitted twice in
   one uninterrupted segment: its first occurrence would have caused the
   greedy encoder to consume the later occurrence as a longer phrase. A clear
   resets this invariant, so pairs may recur across segments.
2. **Shared-index availability.** At zero-based data-event position `t` after
   the most recent reset, the emitted code index must be at most `m+t-1`.
   Thus the first data code needs an initial index (`<=m-1`); the CLEAR code
   itself is excluded from this count.

For a fixed clear candidate, let `d(a)` be the earliest local data-event
position among all occurrences of each non-clear label `a`, across every
segment and body. All occurrences of `a` require its one shared index to be
`<=m+d(a)-1`. Sort the `k` labels by `d`, obtaining
`d_0 <= ... <= d_(k-1)`. The exact minimum `m` for this injective-index
relaxation is

`m_min = max(1, max_{0 <= j < k}(j + 1 - d_j))`.

Necessity: among the `j+1` labels with earliest positions at most `d_j`, their
distinct nonnegative indices must fit below the common upper bound
`m+d_j-1`, which gives at least `j+1` available indices. Sufficiency for this
relaxation: assign index `j` to the label at sorted position `j`; the displayed
bound makes every assignment legal. Ties may be ordered arbitrarily. If there
are no data labels, use `m_min=1` by convention. This is not full LZW validity:
it ignores phrase-table contents, dictionary updates, and the encoder's
canonicality beyond pair uniqueness.

## Frozen controls and result

Before running controls, `STARTED.json` froze seed 20261007, four alphabet
sizes (`m=2,3,4,5`), eight bodies, four 48-symbol source segments per body,
the sweep over all 83 clear-label values, and the positive/negative checks.
`controls.py` implements an independent literal encoder and decoder for each
segment, inserts CLEAR events between segments, and maps emitted code indices
through one shared injective label map excluding the chosen clear label.

The generated run passed 332 `(m, clear-label)` plants and 2,656 full body
roundtrips. Every positive passed within-segment pair uniqueness, the planted
index-availability bounds, and `m_min <= planted m`. The sorted formula matched
an exhaustive distinct-index assignment oracle on all 780 tiny cases for up
to four labels with earliest positions 0 through 4. A duplicate-pair negative
was rejected; a two-label, two-reset case needing `m>=2` was rejected at
`m=1`. Leading, consecutive, and trailing CLEAR events were separately checked
to preserve the decoded data around empty segments. Output is saved in
`CONTROLS_RESULT.json`.

## Actual-screen readiness and limits

The next Eye screen is a finite 83-candidate necessary-condition pass: for
each candidate, report any within-segment duplicate-pair witness and the exact
`m_min` from the shared-index relaxation. Do not rank survivors as likely
clear codes, and do not infer plaintext. A candidate that fails pair
uniqueness is excluded for this model regardless of `m`; a survivor with
`m_min` is only compatible with the two relaxations. A finite plausible range
for `m` would need independent justification before using the capacity bound
as an exclusion. The result here is generated calibration only; no Eye input
was opened or tested.

The model excludes multiple clear labels, message-specific code maps,
non-emitting controls other than CLEAR, emitted resets, reset clocks,
end codes, noncanonical decoder-accepted code streams, and dictionary
relabeling. These should be separate hypotheses, not silently added when a
candidate fails.
