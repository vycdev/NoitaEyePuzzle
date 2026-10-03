# Fixed-Q wholeword difference constraints: source and mathematics only

This note studies the declared model, not any observed word or numerical
result. No actual input, graph, receipt, private/ninth record, solver or custom
function was read or executed. The frozen core and calibration sources remain
unchanged. Every proposed extra constraint below would require a separately
reviewed implementation and proof scope before it could affect a search.

The source premises are the immutable
`plaintext_difference_wholeword_csp_source_design.md` (SHA
`554964470b8f3395a2e73224b90ab451d44fde00fa578c229eeaf1896d13b1d1`),
`plaintext_difference_wholeword_csp_core.py` (SHA
`c2145ed85f24f3915ab723b6a1403943569db0c06c0aea54ea4552e29d1b28f7`),
and the source-only successor-union model definition. The fixed model has

    Q = {0} union I, I = {33,...,58}, M = 83,
    D_c = f^(-1)(c), q_i - q_(i-1) = D_(c_i) mod83, i>=1.

The production premise that all 83 labels occur among interior outputs forces
the common deterministic f to be bijective. First-memory seeds are unrestricted
and separate for every body. No first-output equality or shared seed follows.

## There is no universal coordinate gauge

First consider an affine map q -> a*q+b that preserves Q, with a nonzero.
The sum of Q is 1183 = 21 mod83. Since |Q|=27 and 27^(-1)=40 mod83,
its field centroid is 10. Any affine permutation of Q fixes that centroid,
so it induces multiplication by a on Q-10. None of those 27 elements is zero,
because 10 is not in Q. The order h of a divides82, and every nonzero orbit
under multiplication by a has exactly h elements. Preservation of the
27-element set therefore also implies h divides27. As gcd(82,27)=1,
h=1, a=1 and b=0.

This also excludes a more general universal relabeling of plaintext states.
Suppose a permutation pi of Q and a common difference relabeling rho obey

    pi(y)-pi(x) = rho(y-x) for every ordered x,y in Q.

Consecutive interval states show that pi(t+1)-pi(t)=rho(1)=a for every
t=33,...,57. Injectivity makes a nonzero, so pi(t)=a*t+b throughout I.
Put z=pi(0). Difference33 has representations (x,y)=(0,33) and (50,0).
Their images give

    33*a+b-z = z-50*a-b,

and hence 2*(b-z)=0 in F83. Thus z=b and pi is affine on all Q.
Since Q-Q=F83, rho(d)=a*d for every field difference. The preceding argument
forces both relabelings to be identities.

Consequently fixing a first rank, D of an arbitrary label to zero, a scale, or
a sign is not a generic sound symmetry reduction. This is a theorem about
transformations preserving the entire declared model. It does not rule out
accidental symmetries of a particular finite input or translations of a
particular rankword whose visited states happen to remain inside Q.

The core already avoids an independent search over rank starts once D is
fixed. For a body, define s_0=0 and
s_i=sum_(j=1..i) D_(c_j). Its feasible first ranks are exactly

    K = intersection_(i=0..n-1) (Q-s_i).

Each member of K determines its complete rankword and its unrestricted first
seed. Choosing the smallest surviving start loses no D feasibility. With
singleton D, the path arc consistency used by the core proves exactly this
extension property. Different bodies may have different K; common first
cipher labels do not justify tying their first ranks.

## Exact degree capacities for a proposed inverse difference

Build a graph only from adjacent interior outputs within each body; never
include the first-output edge or a cross-reset edge. For a label assigned
d=D_c, let

    Y(d) = Q intersect (Q+d),
    T(d) = Q-Y(d),
    P(d) = (Y(d)-d)-Q.

Every observed successor's inverse difference belongs to T(d): the state
immediately after c must be some y in Y(d), and a next state z in Q gives
the next increment z-y. Every observed predecessor's inverse difference
belongs to P(d). Bijection of f therefore proves

    outdegree(c) <= k(d), indegree(c) <= k(d),
    k(d) = |T(d)| = |P(d)|.

The cardinalities have the following closed form; signed residues are mod83.

| Difference d | k(d) |
| --- | ---: |
| 0 | 83 |
| +j or -j, 1<=j<=24 | 77-2j |
| 25 or58 | 52 |
| 26..32 or51..57 | 27 |
| 33..50 | 52 |

For 1<=j<=24, Y(j)=[33+j,58]. The differences I-Y(j) form the interval
[-25,25-j], with 51-j residues. The additional set {0}-Y(j)=[25,50-j]
has 26-j residues and is disjoint from that interval modulo 83. Their total
is 77-2j. Since Y(-j)=Y(j)-j, T(-j)=T(j)+j and has the same size.
For d=25, Y={0,58}; the two translated copies of Q have overlap 2, so
k=54-2=52. The negative difference58 has the same size. For 26..32,
Y={0}; for51..57, Y={d}; both give 27. For 33..50, Y={0,d} and the overlap
of Q and Q-d is2, again giving 52. Finally T(0)=Q-Q=F83.

Thus the capacity multiset consists of 14 entries 27, two entries at each odd
value29,31,...,75, twenty entries 52, and one entry 83. A common inverse
permutation must assign each label to a different capacity. In particular,
at least 14 distinct labels must simultaneously have in- and out-degree<=27.
More generally, for every integer threshold v,

    number of labels with max(indegree,outdegree)>v
       <= number of field differences with k(d)>v.

These threshold inequalities are the exact feasibility condition for the
degree-only nested capacity domains. They remain necessary, not sufficient,
for the full difference model. No graph degrees have been measured here.

## The fourteen rigid transitions have a common structural restriction

For26<=d<=32, the only legal rank transition is -d ->0. For51<=d<=57,
it is0 ->d. In either case

    T(d) intersect P(d) = {0,-d}.

For example, in the first case T=Q and P=-d-Q. Their intersection asks for
two Q elements summing to -d in 51..57. Only the two space/nonspace orders
are possible: interval/interval sums cannot reach those residues. The
second case is the translated version of the same argument.

Therefore a rigid-transition cipher label has at most two distinct
bidirected neighbors. More precisely, they can only be the one common
zero-increment label f(0) and its inverse partner f(-d). This common-zero
restriction couples different graph rows; independent degree bounds omit it.

Write E=f({26,..,32}) and F=f({51,..,57}). They are disjoint seven-label
sets. Inside their induced graph there are no E->E or F->F edges. E->F
edges may occur freely, but F->E edges can only be the seven inverse-pair
edges. Indeed an F event ends at its nonzero rank d, while a following E
event can start only at the rank -e; equality requires e=-d. This strengthens
the earlier separate successor/predecessor small-union conditions without
assuming plaintext templates, a common first seed, or a guessed table.

## Full difference support forces substantial plaintext-state use

Conditionally on all 83 inverse differences occurring in interiors, state 0
and all states 51..57 must occur: each difference in26..32 or51..57 has
one of the rigid transitions just described. State 58 must also occur,
because every legal transition of difference25 uses 58.

For each d in33..50, the only legal transitions are0->d and -d->0.
Hence at least one member of each of the nine disjoint pairs

    {33,50},{34,49},...,{41,42}

must occur somewhere among the bodies. These pairs are disjoint from
{0,51,..,58}. At least 18 different plaintext states are therefore used
globally. This is a necessary aggregate statement, not a plaintext assignment
or evidence that any particular body uses 18 states.

## Limits and relation to the existing core

No transition-pair count is a bound on a label's total occurrence frequency:
the same legal state transition can be reused arbitrarily often after a
return. Occurrence ordering, rather than counts alone, supplies that extra
information. The degree/rigid-graph constraints above account for distinct
neighbor labels, not token frequency.

The immutable core's literal ternary GAC, singleton AllDifferent, D-only
branching and complete-D path reconstruction remain sound under these
premises; this source review identified no additional soundness defect.
The extra graph capacities and rigid-pair constraints are not implemented
in that frozen solver. They cannot alter its current run or proof contract.
Nonempty local capacities do not establish a common inverse, a complete
rankword, selected Eye mechanism, meaningful plaintext, or an all-nine
solution. This note grants no new input access or scientific execution.
