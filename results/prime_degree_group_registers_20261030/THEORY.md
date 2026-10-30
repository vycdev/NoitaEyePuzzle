# Classification, counting and exact transfer law

## Prime degree and the intransitive boundary

Burnside's prime-degree theorem says that a transitive group of prime degree
is affine with a normal regular C_p, or is doubly transitive. The CFSG list,
in Dobson--Witte (2002), Theorems1--2, leaves A_p,S_p, projective actions
PSL_d(q)<=G<=PΓL_d(q), and exceptional degrees11,23. Reference:
https://deductivepress.ca/dmorris/papers/Permp2.pdf (pages43--44).
The affine groups containing C83 correspond to divisors of82, hence exactly
C83, C83:C2=D83 (order166), C83:C41 (3403), and AGL(1,83) (6806),
up to conjugacy in S83. A83 and S83 complete the list; these are the existing
large permutation/deck families and are not newly tested here.

For projective degree, q is a PRIME POWER, d>=2. The lower bound2^d-1<=83
gives d<=6. A prime geometric sum requires prime d, since a proper divisor
of d factors the sum. Thus d=2,3,5. For d=2, q=82, which is not a prime
power. For d=3 the discriminant329 is strictly between18² and19². For d=5,
q=2 gives31 and q>=3 gives at least121. Thus there is no prime-power solution.
The unqualified statement "no integer solution" would be false: (82,2) is one.
Neither exceptional degree11 nor23 applies. This classification depends on CFSG;
Burnside alone would not exclude nonsolvable doubly transitive groups.

For arbitrary intransitive G, let H=<h_x> and B={r_x}. From one initial
state g0 the possible labels are g0(union_x H r_x), a subset of the G-orbits
met by B. Full83-label coverage therefore requires B to meet every H-orbit.
In a touched orbit O with A_O readers, universal no doubles requires
r_x not in h_x(B), so A_O<|O| for every reader in that orbit. In particular,
singleton orbits cannot be used, and full coverage forbids singleton orbits.
Every touched orbit needs at least one reader and one spare. These are necessary,
not sufficient, conditions for an arbitrary prescribed group/update set.
They do NOT force transitivity: independent cyclic actions on41+42 labels,
with readers and nonzero shifts chosen within each orbit, give counterexamples.
Full coverage and no doubles therefore do not exclude all intransitive registers.

## Mechanical key counts and collisions

Fix an affine coordinate chart and G_k={(a,b): a in H_k<=F83*, b in F83},
where |H_k|=k in{1,2,41,82}. Its action is z->az+b. Readers are an ordered
injection of A plaintext symbols into83 sites. Each update h_x must obey
r_x not in h_x(B); this is exactly the universal no-double condition, independent
of g. For each multiplier a, precisely A translations b are forbidden, namely
{r_x-a*r_y:y in alphabet}. Thus each letter has exactly k(83-A) legal updates.
There are exactly

    (83)_A * [k(83-A)]^A * 83k

legal mechanical tuples (readers, independent updates, initial state), with
initial-state bits log2(83k). CLASSIFICATION.json gives integer counts and bits
for A27 andA30. This counts permitted ambient-G tuples, including updates
generating proper subgroups; requiring H=G further reduces the count. It is not
an effective cryptanalytic key count. A separate unrestricted output-label
lookup contributes a factor83! before parameterization equivalences; it is
not included in the chart-fixed formula.

For a specified collision partition π, a block C sharing one update has

    M(C)=sum_{a in H_k}[83-|union_{x in C}{r_x-a*r_y:y in alphabet}|]

allowed updates. Exact equality partition π, including DISTINCT updates for
different blocks, is counted by partition-lattice inclusion--exclusion:

    sum_{ρ coarser than π} μ(π,ρ) product_{C in ρ} M(C).

Here μ(π,ρ)=product_{D inρ}(-1)^(j_D-1)(j_D-1)!, with j_D the number of π
blocks inD. Under uniform ordered unequal letters the update collision dose is
sum_C |C|(|C|-1)/[A(A-1)]. Under a source pair law w_ab it is instead
sum_{a!=b} w_ab 1[h_a=h_b]. Dose alone omits the noncollision relative
elements and their alignment with the reader bank, so does not identify S2.

## The orientation correction and the exact chain

Composition is (uv)(z)=u(v(z)); state update is g<-g h_x. The task's
σ=g_b g_a^-1 obeys σ'=g_b h_b h_a^-1 g_a^-1. This depends on g_a as well
asσ for unequal inputs. It is constant under a common input. It is NOT,
in general, a closed chain onG driven just by the letter pair.

The inverse-relative element d=g_a^-1 g_b DOES close:

    d'=h_a^-1 d h_b;       reward(d,a,b)=1[r_a=d(r_b)].

For an affine d=(u,v), h_x=(a_x,b_x), its exact update is

    u'=a_a^-1 u a_b;
    v'=a_a^-1 (u b_b+v-b_a)   (all inF83).

For a conditional pair law W_t(a,b|s), augment with the source state s.
The transition sends (d,s) to(h_a^-1 d h_b,s') with that law. The reward
above gives occupancy. The initial distribution after the unequal fork is
the push-forward of W_0 under(a,b)->h_a^-1 h_b. Then

    S2=36 sum_{ell=1}^32 o_ell;
    E8=sum_{ell=1}^8 o_ell / sum_{ell=1}^32 o_ell;
    occupancy[l..u]=sum_{ell=l}^u o_ell/(u-l+1).

These are occupancy, NOT first-return hazards. No independent opportunities
claim is made for overlapping forks. Natural K alone does not specify this
chain; its letter identities and correlations must be retained or a surrogate
must be explicitly declared.

## Frozen exact cells and source laws

The finite experiment uses a HOMOGENEOUS multiplier α of order1,2,41,82
respectively, at least two distinct translations, and collision blocks with
sizes balanced into2,4,8 blocks, or(A-1,1). Legal readers are constructed
with a one-worker CP-SAT feasibility problem, without source or return scores.
Each selected pair of distinct translations yields a nonzero translation in
<h_x>; conjugating by α generates the full declared affine group. Thus every
cell's actual update-generated action is transitive, not just its ambientG.
Every bank is checked for all A² adjacent input pairs.

From a common reset and the same number of steps, d always has u=1 in these
cells, so its exact state is v inF83 and v'=(v+b_b-b_a)/α. A common input
scales v byα^-1: it neither creates nor removes v=0. A collision at the
fork has v=0, but later unequal inputs can separate the two states again.
Equating fork dose c with a permanent rejoin is valid ONLY for K=1.

Three pinned finite source laws are reported. Each is uniform over books
within language, with EN andFI weight1/2, and over eligible occurrence pairs
within book. Eligible pairs have identical preceding10 letters, unequal fork
letters and128 following characters, exactly as step490. Complete natural
paths retain every actual subsequent pair. Absorbed paths retain actual unequal
pairs until the first agreement K, then use the earlier occurrence's continuation
on both branches forever. Uniform paths use the same exact empirical K mixture,
but independent uniform ordered unequal pairs beforeK and uniform common letters
afterK. These are different laws; no approximation between them is asserted.

For complete and absorbed paths, exact511.cpp enumerates ALL eligible pairs
and computes restarted physical affine outputs from independent global prefix
sums. Equality at lagK determines whether the absorbed path has v=0; if so
every later common output agrees. Integer numerators and per-book denominators
give exact expectations, subsequently combined as Fractions.

For uniform paths, let D=A(A-1), I(z)=#{a!=b:b_b-b_a=z}, and
R(v)=#{a!=b:r_a-r_b=v}. Start n_0(0)=1 and use

    n_{t+1}((v+z)/α) += n_t(v) I(z).

Aftert unequal inputs its denominator isD^t. If K<=ell, occupancy is
n_K(0)/D^K. If K>ell, occupancy is sum_v n_ell(v)R(v)/D^(ell+1).
Mix these values over the pinned integer K histogram. Every operation is exact
integer/rational arithmetic; there is no Monte Carlo in these expectations.
For the separate K=1 uniform companion all curves are the collision dose,
S2=1152c and E8=1/4 when c>0, for every homogeneous-multiplier cell.

The unrestricted family permits arbitrary multipliers, readers, collision
partitions and correlated sources. This finite menu does not optimize over
them. Its maxima are explicitly MENU maxima, not global maxima. The only
source-free trivial ceiling is1152; it is attained by a fully colliding C83
register with a nonzero common translation and K=1, and by the same update
choice in each larger ambient affine group (then H is a proper subgroup).
This proves no blanket solvable exclusion. The requested exact global maxima
cannot be replaced by menu maxima or a c-only bound.

## A certified global S2 maximum for the uniform companion

There is a stronger result for the explicitly independent UNIFORM companion
(not the actual correlated natural paths). It covers arbitrary multipliers
and arbitrary reader/update structures in each of the four ambient affine
groups, beyond the finite homogeneous-multiplier menu.

Let c be the uniform unequal-letter update-collision probability, δ=1-c,
and q_t the probability that the two registers have different group states
aftert independent unequal letter pairs. If δ>0, discreteness of a partition
of A letters implies δ>=2/A. If m(h) counts letters selecting updateh, then
from a nonidentity relative state d the probability of reaching identity is

    sum_h m(dh)m(h)/[A(A-1)] <= sum_h m(h)^2/[A(A-1)]
                               = c+1/(A-1).

The inequality is Cauchy--Schwarz, since left multiplication permutesG.
From identity that probability isc. Thus q_t>=δ-1/(A-1)>=κδ, where
κ=(A-2)/[2(A-1)], for everyt>=1. Conversely, if every paired input so far
selected the same update then states are identical, hence q_t<=tδ by a union
bound. No reversibility or commutation assumption enters either bound.

During an unequal input tick, an injective bank gives at mostA matching
ordered unequal reader pairs out ofA(A-1), while identity gives none.
Its expected reward is therefore at mostq_t/(A-1). AfterK, current common
uniform input is independent of state. A nonidentity affine permutation fixes
at most one of the A readers, and identity is invariant under common update
conjugation. Thus occupancy at each shared tick is at most
1-(1-1/A)q_K. With w_K the pinned independent duration law, put

    F=sum_{ell=1}^32 P(K<=ell),
    T=sum_{ell=1}^32 ell*P(K>ell).

Relative to a fully colliding key, total occupancy gain is at most

    δ { T/(A-1) - (1-1/A) κ F }.

Exact rational arithmetic gives the bracket -5.038812766842455 for EN27
and -5.319429989557905 for FI30 (equal books within language). It is strictly
negative. A constant update therefore maximizes S2 globally for this source
law, in every ambient solvable affine group. Readers0..A-1 and common
translation z->z+A attain the bound and are universally no-double. The common
translation generatesC83 and covers every label. The initial state may lie in
any of the larger ambient groups as allowed by the stated model.

If "G" instead means the EXACT update-generated group, the same attained
maximum applies toC83. Noncyclic groups must haveδ>0, and the displayed
inequality yields a strict upper bound, not an exact attained maximum for
each of them. This distinction cannot be silently removed. Likewise the
rise ratio at the S2 maximizer is not a proof of the independently maximum
possible rise ratio. UNIFORM_GLOBAL_MAXIMUM.json preserves these qualifications.
