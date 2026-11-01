# Independent paper derivation, step842

Written before historical841 scientific code, PROOF or certificates were opened.
Known published outcomes and the841 narrative note are disclosed. One author;
algorithmic reconstruction is not human independence or outcome blindness.
Start2026-11-01T17:25:04Z; deadline20:25:04Z; science cutoff19:55:04Z.

Let Q={0,...,N-1}, N>=1, r in Q. V(N,n,r) consists of x in Q^n with
x1!=r and xi!=x(i-1). For n=0 it contains epsilon; for N>=2 its size is
(N-1)^n. For N=1 positive lengths have no centers, while n=0 still has one.
N=0 with r in Q is not a defined reset instance. Bounds below never divide by
a zero volume or identify an empty center domain with a one-word code.

F(x)={y in Q^n:dH(x,y)<=1}. Every F ball has 1+n(N-1) elements,
including x. For distinct centers distance1,2,>=3, its intersection has N,2,0
elements. At distance1 every shared word varies only at that position; at
distance2 each shared word chooses one differing coordinate from either center.
These exhaust the possibilities by triangle inequality. Thus F correction iff
minimum distance>=3 (vacuously for <=1 center). Detection alone requires distance
at least2. M[1+n(N-1)]<=|union of all V-centered F balls|<=N^n; replacing the
right side by |V| without justification is invalid, since invalid wires arrive.

K(x)=F(x) intersect V. For n>=1 and position i, let D_i contain x(i-1),
with x0=r, and also x(i+1) if i<n. Legal changed values number N-1-|D_i|:
the old value is legal and is separately removed. Sum these and add no-change.
If t counts i=1,...,n-1 with x(i-1)=x(i+1), then
|K(x)|=2+n(N-3)+t. The last site forbids only its predecessor; no future reset
is silently imposed. At n=1 this is N-1; at n=0 use1, not the formula.
For N>=3 the extremes are 2+n(N-3) and1+n(N-2), attained by a three-cycle
from r and alternation with r. For N=2 there is a single valid center and
t=n-1, giving volume1. N=1 positive-length formulas are not applied.

For K, distance1 centers have the SAME forbidden neighbor set at their sole
different position; intersection size N-|D_i|. At distance2, count exactly
the two cross hybrids that satisfy the full reset/adjacency predicate. At
distance>=3 it is0. Hence pairwise empty intersections, not distance3, is
necessary and sufficient for universal K correction. Example N3,n2,r0:
x=12,z=21, K(x)={12,10}, K(z)={21,20}. The two F hybrids11,22 are invalid.
Both centers differ at two positions, and both K balls are disjoint.

For any K correcting code C, sum(x in C)|K(x)|<=|V|. Sorting volumes of ALL
centers as v1<=...<=vS, the largest k with sum(j<=k)vj<=S is an upper bound
on |C|, not an existence theorem. At N>=3,n>=1 this implies M<=floor(S/
[2+n(N-3)]). A partition into cliques of the confusability graph is another
upper bound: an independent set uses at most one vertex in each clique.
An explicit selected independent set is a constructive lower certificate;
verify every selected pair. Greedy choices need not be maximum or unique.

Greedily choose a V center and remove all remaining centers at distance<=2.
Each choice deletes at most D=1+n(N-1)+binom(n,2)(N-1)^2 centers, so there
exists an F correcting code with at least ceil((N-1)^n/D) centers. K inherits
it. For each FIXED N>=3, polynomial D and |V| give limiting optimal rate
log2(N-1) bits/label in BOTH channels; |C|<=|V| supplies the upper bound.
N2 has rate0 and its single-word code; N1 has no positive-length code.
This asymptotic existence gives neither efficient encoding nor short blocks.
For injectively encoding ALL A^L messages use M=A^L. F ambient redundancy
n log2 N-L log2 A >= log2[1+n(N-1)]; K relative to V has
n log2(N-1)-L log2 A >= log2[2+n(N-3)] where N>=3,n>=1.
Their reference spaces differ, so these costs cannot be added.

Immediate last-letter obstruction: fix deterministic key/reset, length L>=1,
one causal emitted label per source letter, no later flush/trailer or latency.
If a reachable prefix of length L-1 has two legal final source branches, then
losslessness requires different final emitted labels. The wires share their
first L-1 labels and are both valid; substituting the last label maps one legal
message to the other. Universal single-substitution detection fails in F AND K.
If the final labels coincide, losslessness already fails. Whole-block coding
is outside this immediate interface; restricted one-branch endings are excluded.

Native standalone witness ONLY: N83,r0, A27 or30, one externally framed
length3 block c(a)=((a+1)%83,(a+2)%83,(a+3)%83). For allowed a, the first
coordinate is nonzero and adjacent coordinates differ. Translation mod83 makes
distinct a differ in all3 coordinates. Any one substitution leaves at least2
residues y_i-(i+1) mod83 equal to a. A majority-residue decoder and separately
an agreement-of-two-coordinate decoder recover a and re-encrypt physically.
No-change is included; every3*82 actual edit, including invalid wire, is tested.
57*(1+246)=14079 native observations per catalogue. Tiny observations are1978,
giving16057; 6 full catalogues give96342 before small controls.

Framing/reset/identity naming and 3 wire labels per ONE source letter are paid
side information, not a streaming construction. Concatenation fails when
b=a+2: c(0)|c(2)=123|345 contains33. There are A-2 such ordered boundaries
among A^2 in this allowed range. No repair, separator, new code, unknown naming,
source law, flatness or mod101 property is asserted. Gate98%+equivalence unused.
