# Paper first: EOF reset, Take1014 (step835)

Written before transduction outcomes; start 2026-11-01T14:36:41Z. This is a
universal algebraic construction, followed by a finite implementation audit.
No empirical source distribution, Eye input, block phase, first-return or PF
prerequisite is used. Permutations are functions, composition acts rightmost
first, and a deck D maps slots to globally named labels.

Let R={0,...,A-1}, h=floor(N/2), C(i)=(i+h) mod N. T_0 is identity;
for a>0, T_a exchanges a and (a+1) mod A, fixing every other slot.
U_a=C o T_a. The only parameter cells are (7,2),(11,3),(83,27),(83,30).
In all four, C(R) and R are disjoint. D_0 is a supplied permutation of all N
labels, reset once per externally framed body. Body length/EOF is supplied;
no delimiter, virtual state, reset marker or boundary is emitted as a label.

## Forward physical law B and inverse

At source a, emit D(a), then pull D <- D o U_a. This is literally a
permutation of physical deck slots. Write P_t=U_a0 o ... o U_a(t-1).
The output at t is D_0(P_t(a_t)). On a wire label z, find its unique slot
a=D^-1(z); reject if a not in R, otherwise emit that source letter and do
the same pull. Induction shows inverse states agree after every symbol.
Re-encryption therefore reproduces every admitted wire exactly; empty input
has empty output and the reset deck, and every source has exactly L labels.

No doubles, universally: if the previous source is a and the next is b,
their labels are D(a) and D(U_a(b)). U_a(b)=C(T_a(b)) is outside R whereas
a is inside R. A permutation D cannot give equal labels. This holds for
every source, deck and length, rather than just the finite corpus.

## Full reversal E and physical inverse

E(w)=rev(B(rev(w))), resetting D_0 at the right external body boundary.
Process source positions i=L-1,...,0, emit into wire position i before
pulling by U_ai. Define G_i=D_0 o U_a(L-1) o ... o U_ai, G_L=D_0.
Then e_i=G_(i+1)(a_i), G_i=G_(i+1) o U_ai. Decode wire right to left
using the same slot inverse; source position i is determined before its
pull. This is the reversal of B's proven inverse, so both directions and
re-encryption are exact, including epsilon. Reversing a no-double word
preserves no doubles. Omitting E's input or output reversal changes this
specified law; reversing short input blocks alone is not this construction.

## Arbitrary copied contiguous source blocks

For two B bodies p v s and q v t, let H_p=D_0 o P_p and H_q=D_0 o P_q.
The block outputs are H_p(K_j(v_j)) and H_q(K_j(v_j)), where
K_j=U_v0 o ... o U_v(j-1). The SINGLE full-label permutation
lambda=H_q o H_p^-1 maps every output of the first copied block to the
second. Arbitrary left and right surroundings and different offsets are
allowed; right surroundings do not influence B's block at all.

For E, let H_s=D_0 o U_s(last) o ... o U_s(first) and similarly H_t.
At block position j, the outputs are H_s(J_j(v_j)), H_t(J_j(v_j)),
J_j=U_v(last) o ... o U_v(j+1). Again ONE full-deck correspondence
lambda=H_t o H_s^-1 works for the entire block, regardless of both
surroundings. Store its two complete boundary decks and the inverse-image
composition rule; no exponential search for fitted partial names is needed.
Empty blocks have the same valid full correspondence and vacuous checks.

Consequently copied blocks have the same equality partition: positions
have equal labels in one block iff they do in the other. A fixed full-label
relabel exists for each OCCURRENCE PAIR. There is no claim that one universal
lambda handles all occurrence pairs, or that lambda is identity. Conversely,
two finite words with the same equality partition admit a bijection on used
labels extendible to N labels, but that alone does not make them literal
copies or identify their source words. Global naming of the WHOLE rule and
all deck labels commutes with both laws and earns no sensitivity credit.

## Exact literal opening / ending conditions

For a common E source opening v followed by suffixes s,t, define the queried
slot set Z_v={J_j(v_j):0<=j<|v|}. The two wire openings are literally equal
IFF H_s(x)=H_t(x) for every x in Z_v; equivalently lambda fixes every used
wire label H_s(Z_v). Equal partition and existence of a fixed relabel do
NOT imply this fixed-point condition. This is an exact necessary AND
sufficient condition, not a genericity claim about random decks.

The identical criterion applies to ANY copied E interval using its two
suffix-induced right boundary states. For a shared ending, the suffixes
are both empty, H_s=H_t=D_0, so the entire ending is literally identical
regardless of the prefixes. More strongly, under the same fixed supplied
key/reset, equality of the last k wire symbols IFF equality of the last k
source symbols, by the right-to-left inverse. This also covers k=0.

For B the mirror statement uses H_p,H_q and the prefix-action query set
{K_j(v_j)}: equality iff boundary decks agree on it. Common source openings
are literally identical, and equality of first k wire symbols IFF equality
of first k source symbols. Common source endings in B are only guaranteed
isomorphic, unless their left boundary decks satisfy the fixed-point test.
These conditions keep length-one, no-change and zero cases.

## Strict forward prefix consistency fails: finite witness

For EVERY cell, use same-length sources 00 and 0(A-1). Their first source
letter agrees and their EOF/length both equal 2. With identity naming,
E(00)=(h,0), E(0(A-1))=(h+A-1,A-1). Indeed T_0(0)=0, whereas
T_(A-1)(0)=A-1. The first wire labels differ. At (7,2), these are (3,0)
and (4,1). Even known length does not restore forward prefix consistency.
A fixed-key, fixed-reset strictly forward causal transducer cannot equal E
on all bodies: such a machine must give the same first output for the same
first source prefix under the same length and reset. B passes this test.
This witness does not distinguish E from ALL buffered or framed systems.

## Equivalent forward representation and exact price of the boundary

Initialize a forward deck to F_0=G_0=D_0 o U_a(L-1) o ... o U_a0.
At position i PRE-update F_(i+1)=F_i o U_ai^-1, then emit F_(i+1)(a_i).
Induction gives F_i=G_i and hence exactly E's wire; after the last symbol
F_L=D_0. Each inverse action is T_ai^-1 o C^-1. The initial boundary
depends on the complete source, not an independent fixed key/reset. Giving
this boundary to a forward implementation is an anticipatory per-body
side input, with a consistency obligation to the entire source. An upper
description bound is ceil(log2(N!)) bits per body as a permutation; a
reachable-product code could cost less, but is not supplied for free or
asserted source-independent. The same-length witness proves the dependency
cannot be removed for this representation under a fixed reset.

R E R = B is an exact whole-body reversal conjugacy (R is involutive).
E is therefore ALIAS_SCOPED to a reverse-oriented deck representation,
not a new general parent family. Conjugacy is distinct from equality with
a fixed-reset forward causal transducer; the latter is disproved above.

## Storage, latency and full description costs

A straightforward sequential interface buffers L source symbols and L wire
labels, costing L ceil(log2 A)+L ceil(log2 N) bits, plus N ceil(log2 N)
bits for the deck, position/length counters and fixed program. This is a
conservative construction, not a memory lower bound: storage can be reused
or external random access charged instead. Forward-order emission generally
waits for EOF and all L source symbols (worst-case latency L input reads).
The inverse also requires reverse access or buffering of the framed wire.

If arbitrary, initial deck D_0 costs log2(N!) ideal bits (ceil for a fixed
binary description); its physical array costs N ceil(log2 N). Global label
naming is the SAME degree of freedom as D_0 here, not a second independent
N! key. Identity/reversal recipes use one declared naming choice, not an
unreported fitted permutation. Readers are the fixed first A slots with a
fixed source alphabet; arbitrary source-letter naming would add log2(A!).
Our action table is completely described by N,A,h and the displayed formula,
with fixed program description cost. An unconstrained A-permutation action
table would instead require A log2(N!) ideal bits; it is NOT silently used.
External framing must convey L (or an actual externally supplied EOF, with
its channel cost) and the orientation/reset convention. No encoded delimiter
or iid key/source law is proved here. The anticipatory forward initial
boundary is an ADDITIONAL conditional per-body object, not the fixed D_0.

No finite balance, natural-source law, mod101 sum, general-parent non-alias,
Eye likelihood, family points or recovered bits follows. Prior710's
FAILED_CONTROL and phase-specific block3/block5 findings remain unchanged;
this boundary proof cannot repair them. First-return/PF remain rested after
832/831, 823/824 native aggregate NOT_RUN and 822 PILOT_TOO_SLOW are preserved.
