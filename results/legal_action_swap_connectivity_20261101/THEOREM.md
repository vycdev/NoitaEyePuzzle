# Fixed-reader legal domain, paper checkpoint

Written before any scientific catalogue. Convention: N>=1, 1<=A<=N,
distinct ordered readers R=(r_0,...,r_{A-1}), and a fixed source a. A deck
D is a bijection from sites to labels. Emit D(r_a), then replace D by
D composed U_a. Composition is (D composed U)(q)=D(U(q)). A domain swap
is U' = U composed (i j), i.e. exchange entries U[i], U[j].

For any next source b the next output is D(U_a(r_b)). Consequently universal
no adjacent doubles, for every entering deck and every source pair, is
equivalent to r_a not in U_a(R). Necessity uses that pair, sufficiency uses
injectivity of D. This is not the inverse-action convention.

## Connectivity theorem and explicit algorithm

Put S=sites minus R. A legal U is equivalently a permutation whose
distinguished preimage p=U^{-1}(r_a) belongs to S. There are exactly
L=(N-A)(N-1)! legal permutations. If A=N, L=0: the graph is empty, with zero
components, not a claim that an empty graph is connected. Otherwise it has
exactly one component. Under the stated A>=1 domain the sole singleton is
N=2,A=1 (N=1,A=1 is empty). Every other nonempty case has edges; every legal
vertex has degree binom(N,2)-A. The number of undirected edges is L times
that degree divided by two. These counts are consequences, not the proof.

For two legal permutations U,V, let p=U^{-1}(r_a), q=V^{-1}(r_a).
If p!=q, exchange domain sites p,q. Both lie in S; the distinguished
preimage becomes q and legality is preserved. Then, in increasing site order,
for each i!=q with U[i]!=V[i], find the unique j with U[j]=V[i] and exchange
i,j. Neither site is q. Previously fixed sites are not disturbed: V is
injective, so j cannot be a different already fixed site. The distinguished
preimage remains q, every state is bijective, and the procedure terminates at
V. At most N-2 of these latter swaps are needed, since a permutation of the
N-1 remaining entries is sorted with at most N-2 swaps (each nontrivial cycle
of length k takes k-1). The total length is at most N-1, or N-2 when p=q.
In particular, if |S|=1 the bound is N-2. At N=2,A=1 this is zero.

A certificate includes BOTH exact endpoints, every full permutation, and each
domain pair. A verifier tests that all states are permutations of 0..N-1,
every state excludes r_a from its image of R, successive arrays differ by
exactly the recorded transposition, and the final state equals V. The finite
study supplies a path from every legal tiny vertex to the named canonical
vertex (identity with r_a exchanged with the least site outside R), and four
native endpoint-to-endpoint paths. BFS component results must agree with these
certificates and this theorem; BFS at small N does not establish the theorem.

An independent matching description places token r_a in one of the |S|
allowed columns, and matches all other N-1 distinct tokens bijectively to the
remaining columns. Exchanges either keep that column fixed or move it within
S. This is the same graph, including its rejected permutations.

## Independent full menu, and limits

With the ordered readers fixed and every U_a independently legal, and moves
changing one action by one legal domain transposition, the full menu graph is
the Cartesian product of A copies of the corresponding single-action graph.
Its vertex count is L^A. If A<N it is connected, with constructive path bound
A(N-1), sharpened to A(N-2) if |S|=1; its regular degree is
A[binom(N,2)-A], hence L^A times that degree /2 undirected edges. If A=N the
menu domain is empty. N=2,A=1 gives its only singleton. Supplied reader,
reset, naming and key information is not inferred or charged as recovered.

No conclusion covers coupled action priors, distinct-action restrictions,
fixed cycle types, known ciphertext, variable readers or inverse conventions.
Connectivity alone gives no conductance, mixing time, posterior connectivity,
scoring quality, recovery algorithm, recovered bits or Eye evidence.

## Native endpoints

For N=83, A=27 or30, R=(0,2,...,2(A-1)), r_0=0, let C(q)=q+1 mod83.
C(R) consists of odd sites 1..2A-1; C^3(R) consists of odd sites 3..2A+1.
Since 2A+1<=61<83, neither contains 0. Both U_0 endpoints are legal.
All other U_a=C are legal since their readers are even, outside C(R).
There are exactly four path cases: two A times two whole-rule names, from C
to C^3. Physical rows use BOTH endpoints, not additional graph enumeration.
There is no 83! enumeration. Per-factor L=(83-A)82!, full count L^A, and
product path bound82A. The finite paths are instances of the general algorithm.

## Physical consequences and naming

At every state D, the bank {D(r_b)} has A distinct labels. The supplied inverse
looks for the unique b with D(r_b)=y, emits that source, then makes the same
after-emit update. Induction proves source recovery and exact replay for every
finite source word, not just the seven fixtures. Each update preserves a
bijective deck. The legality argument above proves no doubles for every pair
of source letters in the FULL27/30 native bank, although the seven physical
fixtures use only source indices0,1. Reset repeats the same word exactly.
If E=sigma composed D, common right actions preserve E=sigma composed D at
every tick and all copied outputs are sigma-related. This is conditional
copy covariance, not a frequency or source law.

Whole-rule name pi(q)=q+1 modN sends sites AND labels through pi:
R'=pi(R), U'=pi U pi^{-1}, D'=pi D pi^{-1}, y'=pi(y). Source indices do
not change. The two names are covariant copies, not independent evidence or
a null. The reset is D(q)=N-1-q and its conjugate, and the additional copy
deck is sigma D for sigma(label)=label+1 modN.

## Independently derived full false-rule equations (before launch)

M1 uses V_0=id and V_b=U_b for b!=0, in the ACTUAL physical route only.
For a word x, entering state at tick t is D V_{x_0}...V_{x_{t-1}}, output
is that state(r_{x_t}), and exit state multiplies V_{x_t}. Original graph,
supplied inverse and replay still use U. In particular00 emits D(r_0) twice;
its second original inverse cannot find the label because U_0^{-1}(r_0)
is outside R. Exactly the four words containing0 have changed physical
rows, including terminal states; epsilon,1,11 are unchanged. U_0 cannot be
identity in ANY legal row. Predictions for1140 configurations:4560 changed
rows,3420 unchanged,1140 doubles, at least1140 source/inverse/replay failures.

M2 first applies U_b, then emits. Its tick output is
D U_{x_0}...U_{x_t}(r_{x_t}); the exit deck equals that product. For two
letters a,b its equality condition is r_a=U_b(r_b), because the common
left factor D U_a is injective. Every nonempty row has an incorrect FIRST
output since U_b(r_b)!=r_b by legality. The original inverse's first source
is therefore wrong or missing. Predictions:6840 changed rows,1140 unchanged
epsilon,6840 first-source failures. Doubles arise from01 at N3 (4 rows)
and10 when U_0(0)=2: per name sum_{N=3..6}(N-2)(N-2)!=119, total238.
Thus242 doubles; no native doubles. This mutant preserves terminal states
and the entire graph despite its wrong outputs. Under pi all these equations
are conjugated, labels become pi(y), coordinates pi(r), sources remain0/1;
the same exact counts hold jointly across both names. No statistic of graph
equality or no-doubles alone validates the physical rule.
