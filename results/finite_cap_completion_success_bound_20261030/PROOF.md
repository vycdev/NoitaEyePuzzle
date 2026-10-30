# A feasibility-aware finite-cap completion-success certificate

## Law, support and scope

The law is exactly the mathematical iid surrogate in completed step534. Alphabet
size N; P[old]=new; identity start; original H contributes the union B of both
half-open windows. U is its source-label set. Sites t<=OPEN[i] are fixed,
including fixed sites outside B. Labels A at fixed/protected sites must be fixed
by P. A base uses source values at fixed sites, P[source] at other B sites and
unknown values elsewhere. Feasibility means no known histogram excess and no
adjacent known equality. It does **not** mean there is a completion.

Each of h ordered proposals draws two independent domain indices, exchanges
their images unless self, must-touching, or infeasible, and counts every tick.
Each body copies the ascending residual multiset, uses descending Fisher–Yates
with indices at bounds m,...,2, accepts the first no-double completed body in
at most C attempts, and otherwise returns FAIL and stops the packet. No fallback,
redraw of P, changed proposal, altered cap, or modified residual sampler is used.

There are two laws: independent uniform indices at every requested bound; and
independent uniform integer words W in {0,...,M-1}, converted by floor(nW/M).
All potential words, across proposals, attempts and bodies, are independent.
The floor-bin counts are ceil((j+1)M/n)-ceil(jM/n). Zero bins are allowed.
These are probability models, not probabilities of a fixed literal PRNG tag.

## Exact uniform legal mass for a fixed placement

Fix the complete partial row, including all gaps and their known neighbors.
Subtract the known labels from the original histogram to obtain residual counts
r_x, m=sum r_x. Negative residual counts are infeasible and contribute zero.
Let K be the number of distinct residual sequences, inserted in increasing
unknown-site order, yielding a completed row with unequal adjacent labels.
Let D=m!/prod_x r_x! (D=1 for m=0). Then uniform-index Fisher–Yates gives

    u=K/D.

The distinction between paths and distinct words is essential: descending
Fisher–Yates has m! indexed paths (one when m<=1); each distinct residual word
has exactly prod r_x! paths. Counting legal words without this denominator is
not the shuffle probability.

An exact counting DP scans the whole row left to right. Its state is
(site t, remaining residual count vector r, previous label z). At a known site
v the value is zero if v=z and otherwise the value of the next state with
unchanged residual counts and previous v. At an unknown site it sums, once per
available label x!=z, the next-state count after decrementing r_x. At the end
it is one exactly when all residual counts are zero. Induction on sites proves
the recurrence counts every legal distinct residual sequence once. Known
neighbors, multiple gaps, repeated labels and known/known adjacency are included.
Zero K is an exact noncompletion certificate, including feasible partial rows.

The state-space bound is (L+1)(d+1)prod_x(r_x+1), where L is row length and d
the number of distinct residual labels plus known labels; reachable states can
be much fewer. No polynomial-time claim in the number of labels is made.

## Unequal indexed-shuffle weights

Write w_(n,j) for the floor-bin probability. The likelihood ratio of an indexed
shuffle path relative to uniform indices is prod_(n=2..m) n*w_(n,j_n).
Consequently every path has ratio at least

    rho_m=prod_(n=2..m) n*floor(M/n)/M.

Summing the legal paths gives p_floor>=rho_m*u, with no assertion that distinct
words have equal weighted mass. Similarly every path ratio is at most
eta_m=prod_(n=2..m) n*ceil(M/n)/M. Bounding the illegal paths from above gives
p_floor>=1-eta_m*(1-u), which is exactly1 when all residual orders are legal.
Independently maximal-couple each shuffle call
to its ideal index. With delta(n,M)=(M mod n)(n-M mod n)/(nM), the single-attempt
law discrepancy is at most d_m=sum_(n=2..m)delta(n,M). Thus p_floor>=u-d_m.
The certified legal-attempt bound is

    ell=max(0, rho_m*u, 1-eta_m*(1-u), u-d_m).

It is <=p_floor and <=u. It is zero for K=0; zero support can force it to zero
even when K>0. No positivity is assumed without a supported legal path. The
independent literal oracle sums exact indexed-path masses rather than using
this lower bound, and aggregates duplicate words only after enumeration.

## Cap, bodies and history

Conditional on a fixed endpoint placement, attempts are iid with legal mass p_i.
Body success by C is f_C(p_i)=1-(1-p_i)^C. This follows by C failures being the
intersection of C independent events of probability 1-p_i. f_C is increasing.
For a legal body word T of single-attempt mass beta_i(T), its first-success mass
is beta_i(T)sum_(j=0..C-1)(1-p_i)^j, valid also when p_i=0 without division.

Given the endpoint, separate bodies' potential call arrays are independent. A
fixed schedule can expose only the slots needed by sequential stopping; that
does not change the iid observed law. Therefore all-body success is exactly
prod_i f_C(p_i), and at least prod_i f_C(ell_i). Under the ideal law it is
exactly prod_i f_C(u_i). FAIL retains all remaining probability. This product
is taken **before averaging over the endpoint**, because shared placements
otherwise correlate bodies. The control with placements (success masses1,0)
and (0,1), each half, has total success0 but product of marginal successes1/4.

For genuinely history-dependent stages, if for every reachable successful
history the next stage's success probability is >=a_i, the tower rule gives
P(all stages succeed)>=prod_i a_i. If any such history has zero legal mass,
its conditional contribution is zero; marginal successes cannot substitute for
these conditional lower bounds. The separate sequential control verifies this.

## Placement aggregation and subset mass

For each law l, let mu_l,h be its actual endpoint distribution after h ticks.
The finite study independently enumerates every feasible full P and propagates
integer transition masses exactly, including self/rejection ticks. It uses

    alpha_floor=sum_P mu_floor,h(P)prod_i f_C(ell_i(P)),
    alpha_ideal=sum_P mu_ideal,h(P)prod_i f_C(u_i(P)).

These are respectively lower bounds (the ideal one exact) on packet success.
Zero-completion endpoints contribute zero. No quotient lumping is assumed under
unequal weights. Full annotations yielding the same completed packet are summed.
The reported common certificate is min(alpha_floor,alpha_ideal), conservative
because the conditioning theorem needs a lower bound on only one success mass.

More generally enumerate a certified subset S of feasible placements and prove
mu_l,h(S)>=s_l. If a_l is a lower bound for completion success uniformly on S,
then success>=s_l*a_l; outside S contributes zero to this bound. A single
favorable placement without its distributional mass is insufficient. A
uniform minimum over **all** feasible placements needs no endpoint law (mass1).

The separate synthetic N83 panel enumerates all feasible injections q on U,
using necessary candidate-image intersections of source supports, then the
exact original-H feasibility predicate. Every full permutation's q is in this
enumeration, and every retained injection has a full permutation extension.
All-body lower minima over these placements give a valid mass1 certificate.

For the declared one-tracked-label panels, additionally certify the subset
q(u)=u. There are k enumerated feasible alternate images. Conditional on any
full history staying in this subset, a change to a particular alternate image
requires exchanging tracked u with that image's unique inverse domain b.
Its two-order rate is 2*w_u*w_b<=2*w_u*w_max. Thus the total escape rate is
<=e=min(1,2*k*w_u*w_max), uniformly over hidden permutations and their history.
Induction gives subset endpoint mass at least (1-e)^h. The ideal e is 2k/N^2.
Paths that leave and return are omitted and only improve the actual mass.
This is a survival-event bound, not a claim that q is a Markov chain under floor
weights. The minimum and subset certificates may be maximized **within each
law**, then the two laws' certificates minimized for the common lower.

## Conditioning and its exact meaning

Reuse step534's proved all-output bound, including FAIL:

    B=min(1, h*epsilon(N,M)+C*sum_i sum_(n=2..m_i)delta(n,M)),
    epsilon=TV(w_N tensor w_N, uniform_N tensor uniform_N).

This counts every potential indexed call, including rejected attempts and
adaptively unused slots. With two positive success masses p,q and any lower
alpha<=max(p,q), successful-packet TV is <=min(1,B/alpha). For q>=p, the
unnormalized overlap on success is >=q-B, and normalization divides overlap by
at most q; hence conditional overlap >=1-B/q. If either success mass is zero
its conditional law is undefined, regardless of the displayed vacuous upper1.
The controls explicitly retain that case. The finite truth uses distinct packet
laws and their exact rational TV, not a proxy on permutations or annotations.

The old all-self/original-order lower N^(-h)prod_(i,n)floor(M/n)/M is retained
for comparison under the declared no-double originals. C does not improve that
particular event because it only requires the first attempt.

## Limits

The finite theorem is exact under these iid/support assumptions, and remains
valid with disconnected proposal components and zero completions. It is not
a mixing, stationarity, uniform distinct-packet, production-null repair,
literal-PRNG probability or historical Eye p-value theorem. The N83 panel has
nine deliberately short length9 bodies over labels0,1,2 inside alphabet83; it
does not use Eye geometry or production packets. Whole-P/output-law enumeration
at83 is outside the scalability computation; small protected injection sets and
body count DPs are what makes those particular certificates tractable. No fitted
recovery, gate, family comparison, weight change or Eye run is authorized here.
