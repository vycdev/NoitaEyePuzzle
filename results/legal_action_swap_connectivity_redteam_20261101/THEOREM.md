# Independently derived fixed-reader action theorem

Written before any step862 detailed proof, code, arithmetic, controls or receipts.
Start: 2026-11-01T23:25:23Z. Disclosed numerical targets are known, not blind.

Let X={0,...,N-1}, N>=1. Let r_0,...,r_(A-1) be distinct fixed
sites, 1<=A<=N, and R their set. A deck D is a bijection from sites to
labels. On source a, emit D(r_a), then replace D by D o U_a. Every U_a
is an arbitrary permutation of X. This is the domain-action convention.

For consecutive sources a,b, the two labels are D(r_a) and
D(U_a(r_b)). Since D is injective they agree iff U_a(r_b)=r_a.
Consequently an individual action is universally no-double legal iff
U_a^-1(r_a) is outside R. Necessity uses the actual source b whose reader
is that inverse, and the two-letter word ab, with ANY bijective entering
deck. Sufficiency uses every b in the FULL source bank, not just the
binary words tested below. This includes the native A=27 and A=30 banks.
No assumptions about a source prior, cycle type, ciphertext conditioning,
varying readers or inverse actions enter this equivalence.

At any state, a->D(r_a) is injective. Given the reset deck and complete
action menu, a supplied-key prefix inverse locates the received label in
the current deck, checks that its site is in R, returns the unique source,
and makes the same update. Induction proves exact source and state
recovery and replay for every finite source word, including epsilon.
All intermediate decks are bijective because they compose bijections.
This is stateful prefix inversion, not an output-window inverse.

Fix a, put t=r_a and m=N-A. A vertex is an image array for a permutation
U. Swapping two DOMAIN entries i,j means right composition U o (i j).
The distinguished value t has position x=U^-1(t). Legal vertices have
x in B=X\R. A swap not touching x is always legal; a swap touching x
is legal exactly when the other position is in B. Both endpoints must
be legal: illegal vertices and their candidate swaps still exist in the
catalogue but are not graph edges.

There are V=m(N-1)! legal and A(N-1)! rejected vertices. If m=0 the graph
is empty. If m>0 each vertex has degree d=C(N-1,2)+m-1=C(N,2)-A, so
there are V*d/2 undirected edges. A vertex verifier checks the array is
a permutation and locates t. An edge verifier checks exactly two array
positions differ, the values are exchanged, and both vertices pass that
test. These tests do not trust an asserted edge or component identifier.

For two legal endpoints U,V, let x=U^-1(t), y=V^-1(t). If x!=y, swap x,y.
Both are in B, the new token is at its target y, and that target position
is now fixed correctly. Then repeatedly take the smallest incorrect
position i, find j with current[j]=V[i], and swap i,j. Neither is y;
every swap fixes at least i and never unfixes a previously correct site.
Sorting the N-1 remaining positions takes at most N-2 swaps (each cycle
of length k costs k-1). The initial token swap costs at most one.
Thus every pair has a legal path of length <=N-1. If the token was
already at y, the stronger N-2 bound applies. Each transition is verified
by the independent endpoint/edge test; the final full array must equal V.
This proves connectivity, not a mixing-time bound or conditional-fibre
connectivity result. The upper bound need not be a shortest path.

For N=1 (necessarily A=N=1) there are no legal vertices. For A=N there
are none for every N. With m>0, a singleton occurs exactly for N=2,A=1;
its unique legal action exchanges the two sites and its degree is zero.
For A=N-1 the token position is fixed and the graph is S_(N-1) with all
domain transpositions of the other positions; the preceding proof and
degree C(N-1,2) apply. N=2,A=1 has the zero-length canonical path.
Zero-size computational domains are an interface case, not N=0 theorem.

For an INDEPENDENT full menu, the legal menu set is the Cartesian product
of A individual legal sets. Changing one action by one legal domain swap
gives the Cartesian product graph. If any factor is empty it is empty;
otherwise it is connected, has [m(N-1)!]^A vertices, degree A*d and
edge count [m(N-1)!]^A*A*d/2. Concatenating factor paths has length
at most A(N-1). No coupled prior or fixed cycle type is covered.

Whole naming: h(i)=i+1 mod N on sites and g(l)=l+1 mod N on labels.
Readers become h(r_a), actions h o U_a o h^-1 and decks g o D o h^-1.
Every emitted label becomes g(old label), every state the named old state,
and every domain swap becomes (h(i),h(j)). Source names stay unchanged.
Independent copies and resets obey the same identity. These are exact
covariances and provide no statistical null or likelihood credit.
