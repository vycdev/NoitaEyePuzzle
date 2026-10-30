# Step 504: sufficient conveyor condition, costs, and exact prediction law

All claims here are synthetic. Emission is before update. A deck maps sites to
labels, products mean composition, and time0 is the first unequal plaintext pair.
K includes time0. The first requested lag is time1. The initial shared deck
cancels from Delta=D^{-1}E. Therefore

    equality iff Delta(r_b)=r_a;  Delta_next=U_a^{-1} Delta U_b.

Under common inputs the relative state is conjugated. Equivalently if F is the
fixed-site set of Delta at the end of the differing run and v is a common word,
the return at its next symbol c is equivalent to P_v(r_c) in F. Here P_v is the
composition of that word's right actions in chronological product order.

## Sufficient condition (not a necessity)

Condition on the complete differing word pair and K. Let F be its relative
fixed-site set. Form the directed labelled site graph i -> U_a(i). Suppose:

1. The weighted average probability of a return while the pair is still
   differing, over early lags1..4, is bounded by e_d. This condition explicitly
   includes the unequal letter law; K alone supplies no such bound.
2. For each common-phase early lag, every positive-probability reader path
   P_v(r_c) avoids F, except a total weighted mass at most e_s.
3. For common-phase late lags5..8, positive-probability paths transport a
   weighted mass at least eta_{K,ell} of readers into F.

Take e_d and e_s as *unconditional per-bin contributions* after integrating
the complete fork distribution, not maxima that are accidentally averaged
twice. Define

    e = e_d+e_s
    L = (1/4) sum_{ell=5}^8 sum_{k<=ell} Pr(K=k)
                         E[eta_{k,ell} | K=k].

Then o_[1,4] <= e and o_[5,8] >= L. Thus L>e proves a rise, and
L>=1.5e proves the requested ratio bound when early occupancy is nonzero.
For e=0,L>0, the ratio is infinite and the difference formulation remains
well-defined. **Proof:** split the return expectation by K and phase; early
contributions are bounded by1–2, late common contributions by3, and all omitted
late differing contributions are nonnegative. Sum and divide by4. No
independence is needed for this geometric sufficient condition if its path
probabilities are computed under the actual source.

A literal conveyor is the special case where the graph distance from every
reader to F is at least four, while a positive weighted collection of paths
has lengths4..7 into F. This prohibits early common returns after an isolated
K=1 fork and admits late ones. For general K, the clock is ell-K, and the
K mixture in L is essential. Natural K has substantial mass beyond8, so it
dilutes the effect. No argument here turns a K=1 picture into a prose forecast.

## Costs and obstructions

The moved set must cover the whole union of reader images for every excluded
path length. It has size at least A for zero early shared returns; if the
reader image union covers all83 sites, no nonempty F can satisfy the condition.
For U_a=S T_a with at most m transpositions per T_a, a one-letter fork moves
at most4m sites, so covering A distinct readers already needs m>=ceil(A/4).
The true graph-union demand can be stronger. This is a support requirement,
not a sufficient condition or a fitted lower key bound.

There is no automatic S2 guarantee. With36 pairs and no censoring through64,

    E[S2] = 144 o_[1,4] + 144 o_[5,8] + 864 o_[9,32].

At the published early/late example4/144,11/144, S2 in[45,95] requires the
remaining mean occupancy to be in[30/864,80/864]=[.0347222,.0925926].
Suppressing everything forever misses S2; a large fixed corridor exposed
early can overshoot it. For the toy ideal o_E=0,o_L=1, the first8 lags alone
give S2>=144, so that extreme positive control cannot be an S2 candidate.

For an isolated fixed K followed forever by iid common letters, the common
site transport M is doubly stochastic. If it is irreducible and aperiodic,
transport converges to uniform, and occupancy converges to |F|/83. Averaging
over forks gives E|F|/83. This costs the same late33–64 plateau once mixing
has occurred; it cannot be called a finite33–64 bound without a mixing-time
bound. Reducibility, periodicity, additional forks and prose memory can all
prevent that conclusion. Our exact finite recursions therefore report the
33–64 tail rather than inferring it from support alone.

## Isomorph preservation (198 equality-kernel criterion)

For every deck in the menu, if E=sigma D before a common word, then
E U_a=sigma D U_a. By induction every output in that word differs by the
same fixed bijection sigma, including nonliteral repeated labels. Thus all
pairwise equality statuses are identical. Arbitrary right permutations have
this property; it does not impose a hazard shape. Reader injectivity and
no-double constraints are separate. Our two-rail lift sends all even readers
to odd sites before emission at the next tick, proving universal no doubles.

For D41 and Q80 registers, state g emits D[g r_a] and updates g<-g u_a.
Starting at g,h, the fixed map D L_{h g^{-1}} D^{-1} carries every output of
the first common word to the second. Extend it by any bijection on unused
labels. Group associativity proves covariance. Parity changes each tick:
D41's reflection bit, or Q80's Z10 parity; readers have parity0, so adjacent
outputs differ universally. The output banks are injective.

ADD83 is a translation register, with distinct nonzero steps. A constant
translation carries all paired common outputs; nonzero steps prohibit doubles.
AFF83 composes affine state maps on the right; the fixed map h g^{-1}
conjugated by D carries every common output. Its excluded beta values are
exactly those giving U_a(r_b)=r_a. All register formulas therefore satisfy
the equality-kernel criterion universally, not merely on short sampled words.
They are implemented as registers; their permutation representations are
used only for exact prediction and validation. This is an implementation
distinction, not a claim that group registers are disjoint from right actions.

## Exact N^2 prediction, before any physical plants

For H(i,j)=Pr(Delta(j)=i), define common operator C_pi and unequal operator B_pi:

    C(H)(i,j) = sum_a pi_a H(U_a(i),U_a(j))
    B(H)(i,j) = [sum_ab pi_a pi_b H(U_a(i),U_b(j))
                - sum_a pi_a^2 H(U_a(i),U_a(j))] / (1-sum_a pi_a^2).

Rewards are respectively sum_a pi_a H(r_a,r_a) and the analogous unequal
off-diagonal sum divided by1-sum pi^2. The squared weights in B differ
from C's weights; replacing the former by C is incorrect for natural pi.
Let p_k be the measured K law, D_1=B(I), S_1=p_1 D_1 and q_1=1-p_1.
At lag ell reward S_ell by the common reward and q_ell D_ell by the unequal
reward. Then

    D_{ell+1}=B(D_ell)
    S_{ell+1}=C(S_ell)+p_{ell+1}D_{ell+1}
    q_{ell+1}=q_ell-p_{ell+1}.

Induction on K proves these are the exact finite expectations. Evaluation
uses Float64 over exact integer-count rational source probabilities, never
Monte Carlo. Each book's K and pi stay paired; books are averaged uniformly
within language and the two language means equally. The censored K>=128
bin remains differing through64, so its exact duration is unnecessary.

These are isolated-fork, order0, independent-K/letters predictions. Canonical
K0-NAT groups contain subsequent forks, correlated prose and planted motifs.
Their observed means need not equal these surrogate predictions. Separately
computed text-conditional relative-state forecasts will check each physical
group exactly if the selection gate allows physical generation.
