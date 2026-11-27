# Step 1911 · Frozen glyph-selected deck test

## Model and exact condition

The frame is the nine header-stripped bodies of lengths 98, 102, 117, 101,
136, 123, 118, 119 and 113. Use one common reset naming of 83 cards and
one common 27-site bank, with no cyclic neighbors, as in step 1908's
728.93-bit shortlist. Each letter selects its unique reader. Emit the glyph
at that reader, advance all cards left one site, then apply residual
permutation 0 or 1 according to the bit of the emitted glyph. Each residual
permutation moves exactly seven sites. The two rows may coincide, and a
constant assignment is allowed. A collapse to one effective row therefore
counts as feasible and would be reported explicitly. The practice carrier
uses physically distinct rows and requires both rows to be selected by
actual updates.

Define `D[i,t]` as the glyph at each site in body `i` before emission
`t`. Let `U[b]` be the pull permutation for the advance followed by
residual row `b`. Thus `D[i,t+1] = D[i,t] U[bit(g[i,t])]`, with
composition right to left. A glyph's reader is
`x[i,t] = D[i,t]^-1(g[i,t])`. Every such site must belong to the
common bank. The two cells of a literal copy require equal sites.
A fork requires distinct sites. The complete observed history fixes
the sequence of row selections once the glyph bits are given.

For window cells on paths A and B, define `M[k] = D[B,k] D[A,k]^-1`.
An observed arrow `g[k] -> h[k]` is legal exactly when `M[k](g[k]) = h[k]`.
If `a = bit(g[k])` and `b = bit(h[k])`, then

```text
M[k+1] = D[B,k] U[b] U[a]^-1 D[A,k]^-1
       = (D[B,k] U[b] U[a]^-1 D[B,k]^-1) M[k].
```

Equal bits keep the chart. With different bits, the error factor moves at
most 14 glyphs. In `U[b] U[a]^-1`, the common advance conjugates the
product of the two residual pulls. The product differs from the identity
only in the union of their seven-site supports. For any single bijection completing the
observed partial chart, each aligned read must land where its actual
time-indexed chart agrees with that bijection on the read glyph. A past
mismatch may avoid every later relevant read, or later errors may cancel.
The last emission places no constraint on the update after that read.
Forcing equal bits for every arrow would lose legal keys.

The exact encoding uses an uninterpreted two-row push function with all
166 concrete entries constrained to legal permutations, plus predicates
counting their residual supports and the bank. Symbolic push applications
on the finite domain therefore implement exactly those tables. The
observed glyph trie shares each common history. Track each needed glyph
from its unique reset location until its last downstream read.
Constrain the opening and window site equalities and all 36 fork pairs.
Satisfiability is necessary by direct replay of a legal key. It is
sufficient because the satisfying reset, rows, glyph bits and bank
determine all required sites. Assign arbitrary distinct letters to the
bank sites, which yields a legal source and regenerates every observed
glyph. This proof assumes every selected literal window really is a copy.
The solver does not assume a global glyph relabelling for a body pair,
mark any individual glyph bit known, or use letter-frequency evidence.

Premise A asserts every literal cell in all 18 raw windows. Premise B
asserts only 1251's IDs 0,1,2,3,4,5,6,7,8,13,16,17. Both include
the openings, forks, common bank and full observed wire. The 1251
backbone was selected under a fixed-letter-action closure and is a
conditional sensitivity premise here. No extra mask, proposed edits,
or closure arrows from that model enter the solver. Practice both
premises with the same frozen clauses and controls.

The earlier fixed-rule census was narrower. [1804](../../notes/FORBID_20261126.md)
excluded advance-then-front and 12 particular powered local shapes.
[1863](../../notes/FORBIDMENU_20261126.md) excluded R5, a read-anchored
menu. [1865](../../notes/SHAPE4_20261126.md) derived 36 fixed read-anchored
exclusions from W2's `010` core. [1866](../../notes/SHAPELONG_20261126.md)
found no additional powered rules at 16, 20 or 24. Those results cover
their declared shape families and do not exhaust a seven-site fixed
absolute row.

## Frozen pilot and release

The stage 0 panel uses 12 disjoint sources per language and pairs
one unselected key each at 41/42, 70/13 and 80/3 with L1249 and W4 on the
same installed copy passages. Measure the longest consistent bijective
prefix of each window, stopping at its first forward or inverse
collision. Stage 1 checks independent physical replay on 2,048 toy
wire packets with two bit assignments each and checks all bit assignments on a
separate 2,048 toy packets. It compares the exact decisions with an
exhaustive four-card catalogue.

The pilot uses 10 fresh matched FORM/QUOTE sources per language under
prefix `gr1911/v1/pilot`. Reserve every drawn interval, including
failures, and replay the frozen stage 0 exclusions. Draw up to 10 sources
per case and up to 1,024 keys per physical arm per source. Two independently
chosen seven-site supports and independent uniform derangements are used
for glyph rows. The pilot draws uniformly placed minority labels with
a fixed 80/3 split, then conditions on the unchanged 1904/1907/1908 wire
admissions (83-glyph coverage, exact opening tree and forks, zero
adjacent doubles, raw and trimmed charts with the one-release rule).
The row relabel uses the plant as carrier and independently renames
each body's glyphs while preserving opening through last fork,
within-row equality, and all admissions. Use at most 128 relabel draws.

The projected prose uses the 1888 passage layout. The 1–3 split edits
are placed only at offsets whose two physical cells are not tied by the
all-18 copy assertions. The old synthetic edit band falls entirely
inside tied cells. Book pins, historical reservations, added reservations
and geometric conditioning counts are recorded with the results.

Solve each of 80 pilot packets under each premise with up to seven
elapsed seconds including build, using Z3 QF_UFBV, seed 1911 and one
worker. Blind satisfiability plus physical replay is acceptance.
Supplied-key certificates of the true plants are a separate soundness
control. UNSAT is a rejection and solver UNKNOWN is capped. The
release requires 10/10 blind accepts per true-plant language cell
and at least 8/10 proved rejections in each of the six matched control
cells, under both premises. A true-plant refutation stops the run.
Following a pushed freeze and passed pilot, read the corrected
public glyph source once and apply both premises, at most 30 elapsed
seconds each. If feasible, report a witnessed support pair and probe
forced bit equality classes and support site domains within the same
cap, explicitly marking unresolved probes. Make no language fit or
reading. A failed pilot leaves both Eye verdicts unrun.
