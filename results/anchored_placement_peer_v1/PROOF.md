# Anchored placement predicate: proof and scope

At `expand(bi,left,right,lo,hi)`, the matched interior is `body[left+1:right]`
and already emits exactly `source[lo:hi]`. The remaining relaxed checks are
independent:

- the prefix `body[:left+1]` must emit some string ending at boundary `lo`;
- the suffix `body[right:]` must emit some string starting at boundary `hi`.

A label in the partial key always emits its assigned literal string. Each
unassigned token occurrence is relaxed independently to any width 1 through 3
substring. Repeated unassigned occurrences may consequently disagree; that only
adds false positives.

## Necessary-condition proof

Suppose a full shared-key placement exists. Its source interval has the same
interior `[lo,hi)` as the current expansion. In that witness, every token before
the interior occupies a contiguous positive-width substring ending at `lo`, and
every token after it occupies a contiguous positive-width substring starting at
`hi`. If a token label is already assigned, the witness uses precisely that
assigned literal. Every other occurrence uses a key unit of width 1..3, which is
among the independent choices allowed by the relaxation. Thus the witness's
prefix segmentation is accepted by the anchored-prefix predicate and its
suffix segmentation by the anchored-suffix predicate. Their conjunction is
therefore necessary for any full witness. The relaxation can reject only when
no such half-segmentation exists, so it is safe as a pruning condition.

This argument also covers an empty half: its only emission is the empty string,
so it is feasible iff its anchor is a valid source boundary in `[0,len(source)]`.
No requirement is imposed that prefix and suffix choices agree for repeated
unassigned labels; equality is deferred to later search.

## Scalar oracle

`oracle.py` is an independent recursive oracle. Prefix recursion walks tokens
backward from `lo`; suffix recursion walks forward from `hi`. It reads no files
and uses no occurrence index, bitset, regular expression, or production helper.
`both_halves` is just the conjunction. `CASES` is a frozen finite synthetic menu
covering empty halves, invalid boundaries, literal assigned units, independent
width choices, too-short regions, and combined failures. Its run is recorded
separately in `EXECUTION.json` and `COMPLETION.json`.
