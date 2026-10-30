# Report-only method and scope

The primary gate, validation and later Eye protocol were committed before
Stage5 began. STAGE5_PLAN.json records that primary commit, the dial grid,
source/null seeds and600-second arbitrary-deck budgets. Neither experiment
alters the frozen40-cell catalogue or authorizes another Eye reading.

## Wider WF dials

Take the literal WF construction and replace only its hole count h and initial
offset g. The canonical finite grid is h=0..41 and g=0..40. Offsets reduce
modulo41; any larger hole count already removes every rail site and adds no
new geometry. Every generator preserves both parity rails and fixes82.
All nonempty alphabets1..41 therefore satisfy no-double; A42 fails anchor0.
The constructor additionally requires distinct later generator/inverse
choices. Their active cycle length is41-h, so h<=38 admits the full1..41
range. At h39/40/41 the two later choices coincide and A>=4 is illegal under
the unchanged injectivity check; A1..3 remains legal.

Thus there are1,599 full-range cells and123 small-alphabet cells. Hole0 has
one offset-independent full-rail cycle; holes40/41 both give the identity
generator. Exact action signatures identify1,601 distinct legal geometries
among1,722 dial cells. All four original WF cells match the frozen serialized
actions exactly. The same compiled affine solver searches the two alphabet
ranges on the preselected main uniform_1 null. This is a timing sweep of a
known null, not a fresh inferential test or a target exclusion.

The conditional timing proxies multiply the mean search time of the four
original WF cells by1,599, separately under each main null law. These are
heuristics: new hole widths can change branching drastically. The directly
measured full-grid uniform-null process time is also reported, including
loading the larger geometry table. No Eye data enters the forecast.

## Arbitrary initial deck

The fresh EN TB3/A+BE3 plaintext and WF11 actions come from the same source
and action factory. Only the initial deck is replaced by a reproducible
uniform-shuffle draw. The unknown search has the public WF11 actions and
maximum41-reader bank, with every later selector unknown and the alphabet
inferred canonically. It is given neither the original27-letter alphabet nor
any deck entries. One independently seeded uniform no-double group at the
same body lengths is the null. Budgets are600seconds each, serially.

The search keeps a partial bijection between named faces and **initial**
sites, plus the exact prefix permutation P from current sites to initial
sites. Emission of a at a prefix requires D(P(2a))=c. If c already has an
initial site j, P inverse determines its sole current site and reader. If c
is unassigned, branch over readers whose initial sites are unassigned,
install that card constraint, and branch on a selector only at first use.
Update Pprime=P o U_a and restore the shared card/selector assignments on
backtracking. The ciphertext trie shares common reset prefixes; the fixed
body-first order is used, without a language score or a source crib.

A complete leaf fills unused cards by any remaining bijection and is
independently physically re-encrypted and decoded. The search stops at the
first complete leaf or its clock cap; it does not claim to enumerate all
arbitrary-deck keys. Supplied-full-key positive and a nonreader-face negative
control run before the unknown cases. These controls validate physical
consumer wiring, not unknown-key completeness or practical recovery power.

Reported depth is the largest number of consistent edges in the fixed trie
order, along with maximum physical body depth, assigned cards and selector
counts. Reader and selector option counts are actual explored branches.
No incomplete index sequence is projected into a plaintext or scored. A
capped search remains UNKNOWN even when rough key-bit/constraint counts
suggest an overdetermined system; those tick constraints are dependent.
