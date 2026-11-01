# Pre-outcome proof / step841 / new1033 = 838-U3

Written from first principles; no external theorem or novelty claim is needed.
This is coding theory on synthetic labels, not an Eye cipher or decoder.
Throughout N>=2, labels Q={0,...,N-1}, reset r in Q, n>=0. V consists of
x in Q^n with x1!=r and xi!=x(i-1). V at n=0 is {epsilon}; |V|=(N-1)^n.
For N=1, only the empty-word case has a center; positive-length V is empty.

## Channels, exact balls, and packing

Both channels include no change (at most one substitution). F permits every
replacement of one label by any different member of Q, whether the received
word is valid or has a reset violation/double. Its ball B_F(x) is the ordinary
ambient Hamming ball, size 1+n(N-1), including n=0. Its received space is Q^n,
NOT V. For distinct centers its intersection size is N if distance=1, 2 if
distance=2, and zero if distance>=3. Indeed a common received word cannot be
within one change of both centers at distance>2; at distance1 only their
different coordinate can change, with N choices; at distance2 the only choices
are the two coordinate-wise hybrids. Thus unique correction of every F error
for EVERY codeword is equivalent to minimum Hamming distance>=3 (a singleton
has infinite minimum distance). This includes invalid received words.

Channel K retains only substitutions whose received word stays in V. Its ball
is B_K(x)=B_F(x) intersect V. For position i let F_i be its set of neighbor
labels: the left neighbor is r at i=1, otherwise x(i-1); include x(i+1) if i<n.
All these labels differ from xi. The exact number of legal changed labels is
N-1-|F_i|. Hence b_K(x)=1+sum_i(N-1-|F_i|). For n=0 this is 1; for n=1 it is
N-1, because only reset is forbidden. For n>=1 define
t(x)=#{i:1<=i<n and x(i-1)=x(i+1)}, with x0=r. Then

    b_K(x)=2+n(N-3)+t(x).

The last position contributes N-2; each earlier position contributes N-3 plus
one exactly when its two neighbors coincide. This treats the first position,
the supplied reset, endpoints, and repeated distance-two neighbors explicitly.
For N>=3 and every n>=1 the extrema are bmin=2+n(N-3), bmax=1+n(N-2):
an alternating word attains bmax and a repeating three-label cycle starting
with reset attains bmin. For N=2 the single legal wire has t=n-1 and b=1.

For distinct valid centers x,z, the K intersection at distance1 is N-|F_i|,
using the common neighbor set outside their different position. In particular
it contains x,z and is nonempty. At distance2 it is the number (0,1,2) of the
two hybrids that themselves lie in V. At distance>=3 it is zero. THESE
intersection tests, not distance3 necessity, characterize K confusability.
For N=3,r=0,n=2, (1,2) and (2,1) have distance2; their only F midpoints
(1,1),(2,2) are invalid. Their K balls {(1,2),(1,0)} and {(2,1),(2,0)} are
disjoint. Thus K correction need not require distance3; distance3 suffices.

For either channel a code corrects every allowed at-most-one error iff its
balls are pairwise disjoint. This follows directly from existence/uniqueness
of a receiver's inverse and supplies a decoder on their union, with rejection
off that union. For F, M[1+n(N-1)]<=N^n. The union U_F of all V-centered balls
may give the tighter M[1+n(N-1)]<=|U_F|, still not a V received-space bound.
For K, sum_{c in C} b_K(c)<=|V|. For any M centers their sum is at least the sum
of the M smallest volumes of ALL V centers; consequently the largest k whose
sorted-volume prefix fits |V| is a necessary cardinality upper bound. In
particular M<=floor(|V|/bmin). These are necessary limits, not achievability.
An explicit partition of the confusability graph into cliques also certifies
M<=number of cliques, since an independent set meets each in at most one point.
No equality or exact independence-number claim is made.

## Quantified rate and redundancy statements

For every integer A>=2,L>=0,n>=0 and every injective whole-block encoder of
ALL A^L source words into V which corrects F, A^L[1+n(N-1)]<=N^n and A^L<=|V|.
Thus ambient bit redundancy n log2 N-L log2 A is at least
log2(1+n(N-1)). For K replace the sphere inequality by the sorted-volume
inequality at M=A^L; for N>=3,n>=1 the constrained-language redundancy
n log2(N-1)-L log2 A is at least log2(2+n(N-3)). These are separate reference
rates, not additive redundant penalties. At n=0 both channels permit just one
source word. N=2 permits at most one center at every length.

There is also a universal existence statement, not an optimized construction.
For every fixed N>=3 and n>=0, greedily taking an arbitrary remaining valid
wire and deleting all centers within ambient distance2 gives an F-correcting
code of size at least ceil((N-1)^n/D), where
D=1+n(N-1)+binom(n,2)(N-1)^2. Deleting at most D vertices per step proves the
claim. It is K-correcting too. Alternatively K's closed confusability
neighborhood has at most bmax^2 members (each received y has at most bmax
valid centers within one edit), yielding size>=ceil(|V|/bmax^2) for n>=1.
Consequently if M_F(N,n) or M_K(N,n) denotes the largest code size, for every
fixed N>=3 their limit (1/n)log2 M as n tends to infinity is log2(N-1):
the above polynomial denominators prove the lower limit and M<=|V| the upper.
Relative to log2 N bits per label the limit is log_N(N-1). This asymptotic
block-rate statement gives neither a short-block high-rate decoder nor an
immediate streaming construction. No random/natural source quantifier occurs.

For every deterministic causal, fixed-key/reset, immediate one-wire-per-source
encoder on a fixed source length L>=1, suppose a reachable source prefix of
length L-1 has at least two legal last-letter branches which must decode
distinctly, and there is no output after the last letter, latency, or trailer.
Those sources share the first L-1 output labels and differ in the last one.
Both complete wires are legal by contract. Substituting the final label of
one into the other is an undetectable legal single error under BOTH channels.
If their final labels coincide, injectivity already fails. Thus such an
interface cannot guarantee detection for every source in that fixed-length
domain. Earlier errors/state redundancy cannot repair these final neighbors.
Restricted terminal branching, extra output, or whole-block lookahead is a
different interface; arbitrary block coding is not excluded.

## Prospectively accepted native witness contract

For N=83,r=0,A in {27,30}, identity label coordinates, source a in [0,A),
c(a)=(a+1,a+2,a+3) mod83. The first label is in [1,30], so differs from reset;
successive labels differ, and distinct a,b differ at all three coordinates.
Thus no doubles, distance3, and exactly one source within ambient radius1 of
every no-change/single-edited observation. One decoder takes the majority of
the three residues y_i-(i+1) mod83, checks its range, re-encodes, and checks
distance<=1. A separate decoder uses a pair of agreeing inferred residues,
then verifies all three physical coordinates. The distance3 proof establishes
uniqueness; arbitrary words with no such source reject. Both F and K work.

ONE externally framed length3 codeword carries ONE source letter: three
transmitted labels, 3 log2 83 available bits versus log2 A information bits.
Reset0, supplied identity naming, exact length and starting position are side
information. No transmitted delimiter or free framing claim is made. If an
arbitrary permutation were an unknown fitted label map, log2(83!) bits would
need to be charged; no such fit is made here. Arithmetic description is public.
The construction has no flatness, copied-header, copy, or mod101 promise.

Arbitrary concatenation is NOT no-double: a=0 followed by b=2 gives
(1,2,3)|(3,4,5). For allowed a,b, a+3=b+1 mod83 iff b=a+2, so A-2 of the A^2
ordered boundaries double (25/729 and 28/900). No state/repair/separator is
added. External framing alone does not remove those physical boundary doubles.
The witness is accepted BEFORE enumeration, so no theorem-only fallback or
replacement code is authorized after outcomes. It refutes generalizing838's
tag-specific A^2 obstruction, not any Eye-facing statement.
