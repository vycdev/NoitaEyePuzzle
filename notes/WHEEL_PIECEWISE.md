# Cyclic-wheel constraints with interior action errors

The three frozen wheel families still contradict an injective 83-position wheel
when one or two interior action-error boundaries are allowed in total. All 29
single-boundary and 406 double-boundary choices have exact signed linear
certificates, including choices in different families. The unchanged case also
has a certificate. This is a conditional result about aligned additive-action
windows; it does not identify the Eye cipher or recover plaintext.

Run `python scripts/wheel_piecewise_probe.py` to regenerate
`results/wheel_piecewise_probe.json`. The standard-library-only default takes
about one second. It preserves `scripts/wheel_constraints.py` and its result.
There are no solver dependencies, current timing fields, corpus edits or key
searches. Input SHA256 values and the original windows are saved in the result.

## Model and error timing

Let `x[label]` be one unknown injective lookup into F83. A plaintext letter
selects an additive action `a_p`; apply `state += a_p mod83`, then emit the label
whose coordinate equals the new state. The wheel order and action codebook are
arbitrary. Every window may have its own arbitrary entry state, so no common
reset, message prefix or marker selector is assumed.

For an L-output comparison, output0 anchors the final L-1 actions. Action0 may
differ between occurrences. Equal subsequent actions make

```
x[other[j]] - x[reference[j]] = offset
```

constant over the whole window. If an aligned action at relative position `j`
differs, it changes output `j` and potentially every following output. The
necessary relaxation splits immediately before output `j`, giving each segment
an independent offset. Deleting just one output equation would retain an
unjustified common offset across the error.

The finite scope is `j=1..L-2`: the entry output and final output are outside the
enumerated error locations. Each chosen boundary applies to every occurrence in
its family. Each comparison has independent offsets within each segment. This
allows more freedom than an error in only one occurrence or a particular fixed
action codebook, making the rejection conservative for this model.

The motivation is [simplesmiler's August 2, 2025 discussion](https://steamcommunity.com/app/881100/discussions/0/4700161534027181070/?ctp=1)
of possible plaintext mistakes and alphabet-chaining conflicts. The test covers
aligned substitutions and adjacent transpositions at two interior positions.
An adjacent transposition can change only the first of its two outputs under
additive actions: the two action increments have the same sum. Insertions and
deletions can change the alignment, and are outside this test. Ciphertext
repairs, another emission/update order, and non-additive actions are also outside
the result.

## Frozen correspondence pool

The producer independently rebuilds all equality-pattern windows from
`data/derived/messages.json` and checks them against
`results/wheel_constraints.json`. Starts use the original sequences, including
the leading marker in the indexing.

| Family | Width | Occurrences | Interior boundaries |
| --- | ---: | ---: | ---: |
| first_group_core | 9 | 6 | 7 |
| last_group_core | 12 | 3 | 10 |
| last_group_long_gap | 14 | 4 | 12 |

There are 29 possible boundaries. The complete two-boundary enumeration chooses
any two of them, including two in one family and choices across families.
No new windows or adjusted ciphertext values are fitted.

## Equations and replayable certificates

For a segment beginning at `b`, eliminate its independent offset by subtracting
the equation for output `b` from every subsequent output in that segment:

```
x[other[j]] - x[reference[j]]
 - x[other[b]] + x[reference[b]] = 0 mod83.
```

Sparse Gaussian elimination finds a row-space equality `x[a]-x[b]=0` for two
distinct ciphertext labels. Every case saves the pair and a sparse list of
original row indices and multipliers. A separate replay function reconstructs
the rows from the saved original windows and boundaries, then directly sums the
coefficients modulo83. It does not call elimination. A valid combination equal
to `e_a-e_b` contradicts injectivity for every possible wheel lookup.

All 436 cases replay. Certificates use only 3 to 12 original equations, and each
saved certificate can be drawn from one of the affected or unaffected last-group
families. The full system has rank61 with zero or one boundary. With two
boundaries, its ranks are 58 in 3 cases, 59 in 9, 60 in 10, and 61 in 384 cases.
A missing equality certificate would only be an incomplete necessary pass;
the method does not generally decide whether all coordinates can be distinct.

## Calibration before the conditional Eye audit

The default verifies these controls before interpreting the Eye equations:

- Thirteen known collision problems over F3/F5 reject, with all 1,218 literal
  coordinate permutations independently checked. Six true injective tiny-wheel
  problems pass with zero, one or two boundaries.
- One hundred actual additive-action plants use a shuffled 83-label wheel and a
  wrong interior action. Their 3,936 emissions verify the exact boundary timing:
  one offset before the changed action, a different constant offset afterward.
- Six full nine-message plants match all 1,036 original event lengths, use
  independent message initial states, and give every occurrence in a family a
  distinct entry action. They test one error in each family, two errors in one
  family, two in different families, and an adjacent transposition. All 6,216
  emissions satisfy the true injective wheel equations after segmentation.
  Comparison to an uncorrupted literal trajectory verifies every cumulative
  action difference; the transposition changes exactly one output.

These controls validate the necessary relation and certificates. Their true
coordinates are used only for calibration, and no hidden wheel recovery or
held-out decoder claim is made. The result leaves other corruption alignments,
larger error counts, and other state-action groups open.

A separate reviewer reconstructed all original windows from the raw numeric
CSV without importing the producer. All 436 signed certificates, their 2,037
terms, and every dense rank/histogram match. Independent physical controls
include 800 changed-action comparisons with differing entry actions, 800
final-action errors and 800 adjacent transpositions. They confirm the timing
and the stated exclusion of final-action errors. The frozen source and result
remain unchanged after review.
