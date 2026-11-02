I_ARC constraints and information accounting

Let D_t[p] be the face at site p before output t in one reset body. B[j] is
the ordered independent read bank; P_a is the involution formed from three
disjoint swaps on each of the two confined supports. For the FIFO contents
q_t=(a_max(0,t-3),...,a_(t-1)), put h_t=sum(a+1 for a in q_t).

    c_t = D_t[B[(a_t+h_t) mod A]]
    D_(t+1)[p] = D_t[(P_(a_(t-3))[p]+1) mod N]   (t>=3)
    D_(t+1)[p] = D_t[(p+1) mod N]                 (t<3).

The current output is emitted before the delayed action. In physical card
coordinates, a card at p first moves to p-1 modulo N and then through P of
the leaving letter. Thus the letter emitted at t first changes the deck in
the transition from t+3 to t+4. All bodies reset both deck and FIFO.

With D_t known, inverse face location fixes the bank index and then a_t;
outside-bank positions refute that state. With partial P, a card path adds
only the queried images P_a[p]. Each query image is identity or a same-side
mate; mates are reciprocal and endpoint-disjoint, with exactly six moved
sites per side. Repeated occurrences constrain the same action variable,
and shared-key bodies propagate together. Supplying the initial labels does
not supply later deck states. The unknown letter is decoded only after its
whole card path has been determined. The first four outputs of each body
are available without any action guesses, since the first commit occurs
after output3. First-use sparse action branching is still large.

There are M(m)=choose(m,6)*15 unordered three-edge matchings on m sites.
At14/13 sites, M=45045/25740, giving30.1108037883 nominal action bits/letter,
and812.991702283 for A27. Site labels contribute log2(83!)=413.899300670.
The number of independent A-subsets of C_N is N/(N-A)*choose(N-A,A);
for83/27 its log2 is53.281192650. A cyclic naming origin adds log2(27)=
4.754887502. No further arbitrary letter permutation is in this family.
Coordinate0 is the public support reference; no independent log2(83)
origin is added. The initial deck already accounts for face labelling.

Nominal unknown key descriptions by rung:

|Rung|Unknown components|Bits, N83/A27|
|---|---|---:|
|R0|none|0|
|R1|actions|812.991702283|
|R2|actions, with language prior|812.991702283|
|R3|actions and deck labels|1226.891002954|
|R4|same, with language prior|1226.891002954|
|R5|same plus bank and cyclic origin|1284.927083106|

1027 raw N83 outputs carry at most1027*log2(83)=6547.1655 bits (exact
computed values are in INFORMATION.json). No-doubles and shared openings
reduce that ceiling. The text, if unconstrained and independent, contributes
1027*log2(27) bits; it must not be counted as an additional known crib.
A crude known-label bank-membership heuristic yields1027*log2(83/27)
bits of constraint, but is not an independence theorem: paths, FIFO,
openings, repeated letters and repeated source classes couple observations.
No entropy lower bound, unique recovery guarantee, or Eye key reduction follows
from these description lengths. R2/R4 introduce a prior, not extra measured
ciphertext bits. Repeated-map constraints can be used only at their stated rung.

This route stores at most A*(14+13) partial images and nine card histories,
not full permutation selector CNF layers. It has exponential search in the
unknown action choices; feasibility of the representation is not a search
guarantee. A full-key replay and separately written physical encoder test
the delayed action order and the final witness, including all body resets.
