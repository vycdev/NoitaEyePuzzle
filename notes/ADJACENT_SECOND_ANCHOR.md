# Second-output anchor for the adjacent-swap rule

The new framing is exactly equivalent to the frozen rank-prior model. Its one
100,000-node calibration remains UNKNOWN, with no candidate key. It does not
recover any Eye plaintext or exclude the mechanism.

The rule emits the card at rank p, rotates left by p, then swaps ranks0/1.
The common initial key and deterministic update make a common ciphertext
prefix a common state path. Every original training stream has the same first
two outputs. The frozen seed 8305102 plant labels are 69/61; these labels are
derived from public training ciphertext rather than copied from the Eye data.

Let K be the original normalized cyclic order, with c0 at rank0. The state
after the first emission is D1=swap01(K), independent of the physical first
head. Write p1=D1.index(c1). The new cycle is R=rotate_left(D1,p1), with c1 at
token0. Since c0 is at rank1 in D1, its initial token in R is j=(1-p1) modN.
Thus p1 belongs to Q precisely when j belongs to J={(1-q) modN:q in Q}.
The inverse is K=swap01(rotate_right(R,(1-j) modN)). Token0 is already c1, so
the impossible j0 corresponding to p1=1 can be omitted. For frozen ASCII
Q={0,33,...,58}, J={1,26,...,51}.

Every p0 in Q remains a compatible physical first head: the original physical
key is rotate_right(K,p0). All selectors from original event 2 onward are
unchanged by the reframe. Dropping original event 0 changes 914 training events
to 906. Every original equality endpoint is later than event 1, so subtracting 1
from both endpoints retains all 122 conditional suffix-equality columns. The
new first event is a virtual c1 emission at rank0, skipped by the existing
common-first normalization. Unknown-support cardinality models are outside
this implementation: they would also have to count omitted p1 in the palette.

`SecondAnchorSearch` subclasses the unchanged Python `LazySearch`. Its c0
candidate tokens intersect J. While c0 is unassigned and unexposed, it adds
the real card variable with an empty occurrence list and the unused tokens
from J to the existing Hall/MRV step. This creates no fake event, selector,
equality class, or state transition. The base scores and ascending token order
apply unchanged. A public assertion requires c0 to occur later in training,
so the base terminal completion cannot silently leave this constrained card
unassigned. No native code or hit-budget filter is used.

The new baseline omits the original event 2 two-gap redundant arc, because the
omitted p1 is represented as a token domain rather than a selector class.
Concrete token decks still enforce that relation exactly. This is another
reason to interpret the experiment as a traversal/framing change, rather
than a stronger mathematical condition.

Default controls use an independent absolute-circular-slot simulator:

- All 116 tiny normalized-cycle bijections and 7,962 physical-head/tail replays
  pass, including first rank1 and priors without rank0.
- All 36 complete N4/N5/N6 old/new search key sets equal literal enumeration
  of 10,368 physical keys, with 108 surviving keys. Priors are respectively
  {0,1,2}, {0,2,3}, and {2,3,4}. The controls exercise 61 unexposed c0 additions
  and 19 candidate-token removals.
- The known 83-card state supplied only for inverse calibration gives p1=36 and
  c0 token 48. All 27 original heads, 906 rebased events, and 122 retained columns
  replay exactly. This control neither searches for its key nor evaluates the
  ninth stream.

After these controls passed, the one authorized alternate-framing calibration
used only public first 8 ciphertext, the original 122 equalities, and frozen Q.
The public input recipe records both original and rebased data, c0/c1, and J.
It visits exactly 100,000 nodes and remains UNKNOWN, with maximum 29 assigned
cards, zero candidates, and zero terminal completions. The unary variable is
added while unexposed six times; actual-run c0 candidate removals are zero.
The existing baseline archive has maximum 51 assigned cards at the same node
cap. No baseline was rerun. Optional elapsed telemetry comes from separate
measurements and is not an isolated speed ratio.

Candidate handling, if a candidate exists, first verifies the rebased concrete
deck, derives the ciphertext-only inverse, enumerates the original heads,
and validates original first 8 membership/equalities/literal encoding. Only
after that public validation can key truth or ninth predictions be checked.
This run has no candidate, so these private comparisons are empty. One
candidate would not establish uniqueness. No Eye search, native process,
solver dependency, budget extension, or further calibration run was made.

Reproduction separates deterministic controls from optional measurement:

```text
python scripts/adjacent_second_anchor.py
python scripts/adjacent_second_anchor.py --replay-result results/adjacent_second_anchor_attempts.json
```

The explicit optional command `--mode benchmark` runs the bounded search;
archive replay does not rerun it. Default output uses LF and contains no
elapsed timing. Source SHA256 is
8f1187d6b2f0a7dc033d5bbefb0e7014fa95430f941366ce3795c2253257de22;
default result SHA256 is
906f861315bfd62fa5551d9b88bd24779da14a70a7b3e712a48a9b7107cb15c8.
The optional attempt archive SHA256 is
59a584f5755eaae8482a5fb6534fb669de9444d5dd4564b46200b186f7b8dce3.
