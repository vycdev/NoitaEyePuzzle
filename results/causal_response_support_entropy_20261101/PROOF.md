# Finite-depth response support and reachable-table law (step836)

Paper stage starts 2026-11-01T15:35:43Z. Synthetic labelled reset-query model;
one author, no person-level independence or blindness. N>=3, 1<=A<=N-1,
L>=0, labels [N], source letters [A], reset0. At a context with previous
label s the table is an ordered injection of [A] into [N]\{s}. There are
J=(N-1)!/(N-1-A)! choices. Tables are mutually independent and uniform.
P addresses source prefixes. F addresses root (0,0), then (t,s) for every
1<=t<L and s in [N], including unreachable s. Observation consists of the
deterministic outputs for epsilon and ALL source words of lengths1..L.
The leaf words alone determine the shorter outputs by prefix restriction.

## Support and fibers

Put M=sum_{t=0}^{L-1} A^t (M=0 at L0, M=L at A1). Every P prefix node is
queried, and all A next letters expose its entire ordered injection. Thus
P has J^M keys, J^M different functions, multiplicity1 and uniform mass
J^-M. Although the permitted labels depend on ancestor choices, there are
exactly J choices at each node, so the product count remains valid.

Any F function is a P function: copy each reached feedback injection into
every prefix that reaches it. Conversely a legal P function is in F iff
at each depth t all histories ending in the same output s have identical
next-letter injections (for t=0 the unique root). Necessity is the context
address; sufficiency constructs all reached tables and fills the rest freely.
This is inclusion of deterministic functions, not equality of ensemble laws,
not disjoint families and not passive-access identifiability.

Let S_t be the labels reachable after ALL length-t sources, S_0={0}.
For L>=1, K=1+N(L-1) is the padded F table count; K=0 at L0. The full
function identifies exactly the injection at each (t,s), s in S_t, t<L:
choose any prefix reaching s, then inspect its A children. Consensus above
ensures independence of that choice. It imposes NO restriction on any other
table: such contexts cannot become reachable by changing only those entries,
by induction on time. Put R=sum_{t=0}^{L-1}|S_t|. Therefore the exact fiber
size is J^(K-R), and the function's probability under padded uniform F is
J^-R. Changing unreachable entries is a legal equivalence, not null evidence.

## Reachable-set transition and counting recurrence

For S,T subsets of [N], W(S,T) counts tuples of ordered legal injections,
one for each DISTINCT state s in S, whose output union is exactly T. Define
(x)_A=x(x-1)...(x-A+1), zero for integer x<A. Inclusion-exclusion gives

    W(S,T) = sum_{U subset T} (-1)^(|T|-|U|)
                 product_{s in S} (|U|-1_{s in U})_A.

The product counts tuples whose outputs are contained in U: self-exclusion
removes s iff s in U, while falling factorials retain distinct input images
and their order. Excluding every proper output union by inclusion-exclusion
gives the expression, including T empty and impossible transitions. With S
empty, W(empty,empty)=1 and W(empty,T nonempty)=0. With S nonempty and A>=1,
W(S,empty)=0. Row sums are J^|S|. This defines a sufficient reachable-set
transition: conditional on the reached past, each new time has fresh tables;
unreached contexts never constrain this step or the future. Different tuples
at reached contexts give different full functions, so merging counts by S
does not merge functions in the count.

Let C_0({0},z)=1 and C_0(S,z)=0 otherwise. Then

    C_{t+1}(T,z) = sum_S C_t(S,z) W(S,T) z^|S|.

If c_{L,r}=[z^r] sum_T C_L(T,z), F support is sum_r c_{L,r}; its padded-key
multiplicity spectrum has c_{L,r} functions of multiplicity J^(K-r), each
of mass J^-r. Consequently sum_r c_{L,r} J^-r=1 and
sum_r c_{L,r} J^(K-r)=J^K. The exact entropy is

    H(F) = log2(J) sum_r r c_{L,r} J^-r = log2(J) E[R].

These formulas include L0: c_{0,0}=1, support1, mass1, entropy0, empty tables.
The Markov transition W(S,T)/J^|S| also computes E[R] directly, independently
of support weighting. Table entropy K log2 J differs from response entropy;
the gap is E[K-R] log2 J. P entropy is M log2 J.

## Uniformity is not a general theorem: explicit counterexample before freeze

Take N4,A2,L3. Root injection (1,2) gives S1={1,2}. At time1 choose
for state1 (0,2) and state2 (0,1), giving S2={0,1,2}, R=6.
Alternatively choose state1 (0,3) and state2 (0,3), giving S2={0,3}, R=5.
Fill all time2 reached contexts with ANY legal injection, all others freely.
These are legal complete response functions with masses 6^-6 and 6^-5,
and padded multiplicities 6^3=216 and 6^4=1296 respectively, since
K=1+4*(3-1)=9. The different R already refutes uniform F function mass.
No experiment is needed for
this counterexample. A possible four-label union also gives R7.

For A1 each S_t is a singleton, R=L: F and P supports coincide and F masses
are uniform. For A=N-1, S1 has N-1 elements, S_t=[N] for t>=2: uniform
masses again, with R=1 for L1 and R=N+N(L-2) for L>=2. This explains834's
special N3,A2,L3 R6, K7, support64, multiplicity2; it does not generalize
to intermediate A. L0/1/2 have deterministic R for every allowed N,A.

## Random-bit factories and native symbolic statements

A deterministic factory driven by b fixed fair bits has at most2^b outputs;
it realizes a target law exactly iff 2^b p_f is an integer for every function
(necessity by counting seeds, sufficiency by partitioning the seeds). Thus
support alone supplies only b>=ceil(log2 support). For L>0 the masses J^-r
with r>=1 show that if J has an odd prime factor NO finite b suffices. If
J is a power of2, the minimum fixed b is (max feasible R) log2 J for F,
and M log2 J for P. At L0 the minimum is0. These are exact function-law
factory bounds, distinct from simulating every padded table.

For any almost-surely terminating variable-length fair-bit factory, stopping
transcripts are prefix-free and have probabilities2^-length. Their entropy
equals their expected length; deterministic output cannot increase entropy.
Hence E[bits]>=H(function). An explicit upper bound is obtained by lazy
sampling only reached contexts: let k=ceil(log2 J), draw k bits repeatedly
until the integer is<J, independently at each new context. The expected
cost is (k*2^k/J) E[R] for F and that factor times M for P. Each future
context selection is determined before its independent sampler, so conditional
expectations justify the sum. At power-of-two J this attains H in expectation
even if R varies; expected length and fixed length are different quantities.

For N83,A27 or30 ONLY these universal formulas and symbolic bounds apply;
no subset DP, random native cohort or native table/function enumeration runs.
For L>=2, 1+A(L-1)<=R<=1+A+N(L-2), also R<=M and R<=K.
For L1 R1, L0 R0. Thus corresponding entropy and mass/fiber bounds follow.
No count is recovered cipher bits, a source prior, a decoder, a general-parent
non-alias theorem or a bridge from reset queries to passive Eye observations.

## What the finite checks can exercise

The four frozen (N,A) cells and L0..4 exercise all transition cells, reachable
states, zero unions, the recurrence and both uniform and nonuniform spectra.
The separate physical N3,A2,L3 catalogue exercises function identification,
padding and P inclusion only on that small domain. The general proof above
is mathematical; finite agreement cannot prove its universal quantifiers.
