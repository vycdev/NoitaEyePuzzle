# Public-clock sparse-bank theory —1091

This is a Noita puzzle construction, not a claim about the actual source text.
Let C(x)=x+1 on83 sites, B[a] be an ordered27-site bank, and sigma an arbitrary
bijection from sites to glyphs. Every cyclic bank gap is3 or4. The public clock
is q(t)=t for six retained recipes and q(t)=t+floor(t/p) for six diagnostic
extensions. Before t=49 output sigma(C^q(t)(B[a])). Thereafter output
sigma(F_b(C^q(t)(B[a]))), with an explicitly fixed permutation F_b for body b.
The clock resets to0 for each body; sigma is shared. There is no hidden clock
reset, nonce fit, action selector, source-dependent update or fitted bank.

## No doubles, openings and flatness

Every clock increment is1 or2. Since all cyclic bank gaps are at least3,
(B+q(t)) and (B+q(t+1)) are disjoint. After the switch, applying the same
bijection F_b preserves disjointness. At the switch F_b fixes B+q(49)
pointwise, so that boundary is safe too. This is a universal27-by27 adjacent
source-letter proof, not merely the observed absence of doubles. Direct checks
cover all1215 body/clock transitions through the largest body length.

All body charts are identical before49, and each reading bank is injective.
At any common prefix clock, glyph equality is therefore equivalent to equality
of source rank. This preserves all36 opening forks. The source constructor
places pointwise-different natural four-character windows at24 and32 in W1,
then equal source at28..31 and36..48; it realizes24=/4!=/4=/4!=/13= exactly.
Those imposed source joins and the use of public switch49 are disclosed
conditioning on known all-nine facts, not independent predictions.

The full83-cycle supplies a spreading mechanism, not an unconditional theorem
about natural-text histograms. Admission separately requires all83 labels and
Pearson<=180 on at least3/4 fixed source plants, without source/key redraw.

## Source-copy transport

Consider equal source ranks a_k at times s+k in body i and u+k in body j, both
in the constant-chart tail. If delta=q(u+k)-q(s+k) is constant over the copied
span, the physical relabelling is F_j C^delta F_i^-1. Under free glyph names it
is sigma F_j C^delta F_i^-1 sigma^-1. It maps the entire span, including its
first character; no source-context flush is necessary. Distinct body charts
permit noncommuting partial maps even though the clock itself is cyclic.

For q(t)=t, delta=u-s always. For the jitter extensions it is constant whenever
p divides u-s and may vary otherwise. This supplies an exact reason to expect
loss of transport on the pinned2/3-offset source copies. No detected Eye map is
asserted to be a true plaintext copy, so transport measurements never become
additional decoder constraints or a universal family exclusion.

## Exact free-naming census

For each observed glyph y, let P_y be the intersection of the public occupied
site sets over *every* occurrence (b,t) of y. A legal key must map y to one site
in P_y. Conversely, every injective choice x_y in P_y extends to a complete
bijection by filling unused sites with unused glyphs; every source rank is then
uniquely the index of x_y in that occurrence's public ordered bank. Thus an
injective matching is necessary and sufficient for a full legal decoding.

The production census uses singleton propagation, exact Hall matching and DFS,
then emits and deduplicates complete plaintexts. The reduced oracle enumerates
every n! naming independently. Distinct assignments to *observed* glyphs give
distinct plaintexts: take any occurrence of a changed glyph; the injective
ordered bank gives a different source rank there. Unused naming completions
change no plaintext and are quotiented. A separate component-permanent counter
can therefore count plaintext classes without materializing them. A production
cap remains UNRESOLVED and is never regraded by that posthoc diagnostic.

Public movement means exactly one possible update at each ciphertext index:
log2(1)=0 hidden update bits per letter. The27 unknown source ranks and83!
initial glyph namings remain real inference work. Zero hidden update bits do
not by themselves imply a unique or cheap plaintext census.

Normalize C to+1 and B[0]=0. A coordinate conjugacy preserving C is a translation;
fixing B[0] removes it. The six distinct ordered gap sequences therefore give
distinct fixed recipes under this residual gauge. They remain related members
of one clocked-bank family, not six independent sources of evidence.
