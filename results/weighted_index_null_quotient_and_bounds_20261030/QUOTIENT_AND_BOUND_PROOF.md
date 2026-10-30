# Weighted-index orbit quotient and finite-horizon bounds

## Definitions pinned to completed506

The named static inputs and completed commit6abd22794132cb232e6f81b1778573289b72c121 are authenticated in START_AND_PINS.json. This is an extension of the definitions in completed506/QUOTIENT_ARGUMENT.md, not a re-audit of the independent theorem review in step536. No old generated input or production packet is used.

For a finite alphabet {0,...,N-1}, P[old]=new is a permutation. B is the union of the half-open windows in ORIGINAL H, including both bodies of each span. U contains every source label in B. A contains every source label at a site in B satisfying the inclusive t<=OPEN[i]; hence A is a subset of U. The base uses the original source at fixed sites, P[source] at other B sites, and unknown elsewhere. A feasible P fixes A pointwise, has no known histogram excess in any body, and has no adjacent known equal pair. Completion existence is not part of feasibility. Fixed-only sites outside B add no requirement on P. These conditions depend only on q=P|U.

A proposal draws independent domain indices a,b with probabilities w_a,w_b. It exchanges P[a],P[b] unless a=b, either index is in A, or the resulting base is infeasible. Every proposal, including rejection and self, is a tick. The mathematical iid surrogate is not a replacement for the original tagged sampler.

## PROVED: exact word bins

For an iid integer W uniform on {0,...,M-1}, floor(NW/M)=i exactly when

    iM/N <= W < (i+1)M/N.

The integer half-open bin is [ceil(iM/N),ceil((i+1)M/N)), so

    n_i = ceil((i+1)M/N)-ceil(iM/N),     w_i=n_i/M.

The ceiling at both endpoints matters. With M=kN+r, exactly r bins have k+1 words and N-r have k words. These bins need not form a contiguous interval. If M<N, zero-weight indices are possible. Production arithmetic here uses M=2^32 without a production input.

The quotient theorem below holds more generally for any fixed rational or real probability vector w. A single floor-converted uniform-word law has at most TWO exact weight classes. The three-class finite instruments therefore use an explicitly identified rational-atom law; they are not misdescribed as floor-word laws. Their fills still use floor-word Fisher–Yates at their stated modulus.

## PROVED: sufficient augmented orbit state

Let V_c={b outside U: w_b=lambda_c}, with d_c=|V_c|, where lambda_c ranges over the distinct weights (including zero). Let

    G = product_c Sym(V_c),

acting on P by P -> P composed with g^{-1}. G fixes U pointwise and preserves every domain-index weight. Define the state

    s(P)=(q, chi),
    q=P|U,
    chi(z)=class of w_(P^{-1}(z)) for every unused IMAGE z outside q(U).

Tracked images may be serialized with a sentinel instead of a class. Feasible states are precisely feasible injections q and colorings of unused images having exactly d_c entries of each class c.

The state is invariant under G. Conversely, if P,P' have the same q and chi, define g by g(P^{-1}(z))=P'^{-1}(z) for each image z. This fixes U, preserves the classes, and gives P'=P composed with g^{-1}. Thus the fibers are exactly the G-orbits. G acts freely because P is injective. Every state has exactly

    L=|G|=product_c d_c!

lifts, independent of q and chi. Equivalently, the unused images of class c can be bijected to V_c in d_c! ways. The number of colorings per feasible q is d!/(product_c d_c!), with d=N-|U|. This counts feasible full permutations, not completed packets. No minimality claim is made.

The full iid kernel is equivariant under G: a proposal (a,b) is relabeled to (g(a),g(b)) with the same probability; must-fixing and feasibility are preserved. Hence its orbit partition is strongly lumpable. Explicit equations below give an independent constructive proof and an exact surrogate without selecting a representative full lift.

## PROVED: all augmented transitions

All rates below include the two orders of distinct indices. Contributions to the same destination are added.

* Two tracked indices a,b outside A exchange q(a),q(b), with probability 2w_aw_b, provided the new q is feasible. The unused-image colors stay the same.
* Tracked a outside A and unused image z of class c exchange q(a)=y with z, with probability 2w_a lambda_c. The new q(a) is z, z ceases to be unused, and y becomes unused with color c. This uses the one hidden domain index carrying z; its weight is known even though its identity is not.
* Two unused images z,y with distinct classes c,d exchange their colors, with probability 2lambda_c lambda_d. Their two inverse domain indices are unique. q does not change, and feasibility is automatic. Omitting these moves is an error.
* Same-class unused swaps, self proposals, must-touching proposals, and infeasible proposals contribute to the diagonal. Any displayed zero-rate move contributes nothing. The diagonal is one minus the sum of off-diagonal contributions.

These probabilities depend only on s. They account for every ordered proposal. In particular a hidden domain matching is unnecessary. The equations remain valid with zero weights and fixed labels.

Equal weights leave only one unused class; chi is then determined by q, L=d!, unused swaps stay on the diagonal, and the completed506 uniform quotient is recovered. If every untracked class has size at most one, L=1 and s identifies the full P. In between, q plus colors can be materially larger than q, and can approach full-state size.

## PROVED: stationary measures, components and identity start

For distinct full P,P', a nonzero transition between them is a unique domain transposition, with probability 2w_aw_b in either direction. The full kernel is symmetric, including feasibility rejection. Uniform counting measure is reversible globally, and uniform P within each positive-support connected component is stationary. A self-loop of at least sum_a w_a^2>0 makes each finite component aperiodic. This proves neither a mixing time nor global connectivity.

For an orbit state s, the reversible pushforward has mass proportional to its actual lift count L. Here all L are equal because the action is free, so the augmented kernel is symmetric and uniform on each augmented component is stationary. This equality is proved, not inferred from treating arbitrary orbit states as equiprobable. In a different action with varying orbit sizes one must use their sizes instead.

If all weights on untracked domains are positive, transpositions inside every V_c connect the entire lift fiber. Lifting any augmented path and using these fiber moves proves a bijection of full and augmented components, with size ratio L.

For zero weights, write d_0 for the number of zero-weight untracked domains (zero if absent). Their image assignment never changes. Each augmented component has d_0! distinct full components lying above it; each intersects every fiber in L_+=product_(lambda_c>0) d_c! states. Positive same-class transpositions connect these intersections, and lifted paths connect them across the component. Thus its full component sizes are L_+ times the augmented size. Zero-weight TRACKED domains also remain fixed along a path; those restrictions already split the augmented components. A full component's uniform law pushes to uniform on its augmented component, because these intersection counts are constant. Uniformity inside a whole fiber at finite time is not assumed.

Identity start is the point mass at q(u)=u, with each unused image z colored by w_z. Strong lumpability proves equality of its full pushforward and the augmented Markov law at EVERY finite horizon, even though the initial full point mass is not orbit-uniform.

## PROVED: iid proposal path total variation, uniformly over feasibility

Write delta=TV(w,Uniform_N). From the two bin sizes,

    delta = r(N-r)/(NM).

The EXACT ordered-pair discrepancy is

    epsilon = (1/2) sum_(x,y in {k,k+1}) c_x c_y
                         |xy/M^2 - 1/N^2|,
    c_k=N-r, c_(k+1)=r.

Equivalently, expand LL, two mixed terms, and HH; the absolute values handle either mixed-term sign. This is a rational number, not an asymptotic O(N/M). Independently coupling each index gives epsilon<=2delta-delta^2, but evaluating epsilon itself is sharper.

Maximally couple an iid weighted ORDERED PAIR with an iid ideal pair at each tick, independently across ticks. No disagreement through h ticks has probability (1-epsilon)^h. On that event, identical starting states and the same original-H feasibility predicate yield identical whole P paths, including all rejections/self/must touches. Therefore, uniformly over every such predicate,

    TV(full proposal paths through h) <= 1-(1-epsilon)^h
                                      <= min(1,h epsilon).

Any pre-fill endpoint or deterministic statistic is a measurable pushforward and obeys the same bound. No quotient is needed for this proof; it remains valid if a proposed quotient failed. This does not assert mixing or equality to a stationary measure. The recorded production upper bounds use the exact rational h epsilon; no exponential floating-point approximation is used.

At N83,M2^32: k=51746593,r=77,

    delta   = 231/178241142784,
    epsilon = 76394583347313/31769904980946275270656.

At h2048, h epsilon=76394583347313/15512648916477673472
                       <=0.000004924663979610.
At h8192, h epsilon=76394583347313/3878162229119418368
                       <=0.000019698655918440.

The decimals round UP. They concern iid surrogate paths, not measured production errors.

## PROVED: fills, adaptive stopping and conditioning

A body with m_i free sites makes exactly one indexed call at each bound n=m_i,...,2 per attempted descending Fisher–Yates shuffle; m_i<=1 makes none. The ascending residual multiset is copied each attempt. Rejected attempts consume every one of these calls. Body order is fixed; success stops that body's attempts, and cap failure stops all later bodies. A cap is a FAIL output, never a replacement packet.

For the mathematical iid-word law, fill words following the proposal prefix are independent of that prefix. Exact single-attempt masses are the SUM of indexed-path probabilities leading to a given residual ordering, retaining duplicate labels. Legal completed-body word T has mass beta_i(T). Put p_i=sum_legal beta_i(T). With cap C, first-success mass of T is

    beta_i(T) * sum_(j=0..C-1) (1-p_i)^j.

For p_i>0 this equals [1-(1-p_i)^C] beta_i(T)/p_i. For p_i=0 the body has no successful output under that law, even if some combinatorially legal orders have zero shuffle mass. For independent bodies, multiply first-success masses. Sum over all full/augmented endpoint annotations yielding each distinct packet; annotation multiplicity is not packet identity. Under nonuniform word conversion beta_i is generally not uniform on distinct orders. This is why proposal endpoint uniformity does not imply uniform completed packets.

On agreeing proposal/fill histories, both algorithms request the same next shuffle bound. Couple that next index maximally at discrepancy delta(n,M). Pad each body/attempt's unused iid calls in a fixed potential slot schedule; revealing fewer slots because of success or cap failure cannot increase the disagreement union. No alteration of the observed sequential iid law is needed. With fixed free counts m_i (the base's known-site COUNT does not depend on q), the full algorithm, including FAIL, obeys

    B = min(1, h epsilon(N,M)
                 + C sum_i sum_(n=2..m_i) delta(n,M)).

A sharper valid upper is 1-[(1-epsilon)^h product_i product_(n=2..m_i) (1-delta(n,M))^C]. The union upper B is used in the exact checker. This accounts for EVERY possible indexed call, including rejected proposals and attempts and all adaptively unvisited slots. For general rational-atom proposal instruments use their actual pair discrepancy in place of epsilon; their fill calls are still floor-word calls at the stated modulus. No proposal-only bound is silently applied to the actual weighted fill algorithm.

Let mu,nu be the two unconditioned output laws including FAIL, with TV<=B. Let A mean success, p=mu(A)>0,q=nu(A)>0. Then

    TV(mu(.|A),nu(.|A)) <= min(1,B/max(p,q)).

Proof: suppose q>=p. The unnormalized overlap on A is at least q-B. Also min(f/p,g/q)>=min(f,g)/q on A. The conditional overlap is at least 1-B/q, proving the claim. An explicit lower bound alpha on either success probability yields min(1,B/alpha). If either success probability is zero, that conditional law is undefined. An unsupported estimate of alpha cannot be substituted.

A symbolic, extremely conservative production lower bound is available under the declared well-formed-original assumptions: original total length<=1027, original no doubles, identity feasible, M=2^32, C>=1. All h proposals self with probability at least83^(-h). At identity, each body's original residual ordering is legal and has at least one Fisher–Yates choice path. Every relevant bin has at least floor(M/1027) words; there are at most1027 fill calls on the first attempts. Thus BOTH iid algorithms have success probability at least

    alpha_h=83^(-h) * (floor(2^32/1027)/2^32)^1027 > 0.

This uses static framing, not a production packet. It is far too small: even the proposal-only upper divided by alpha_h exceeds1 at both horizons. The complete-fill B also cannot supply an informative conditional bound this way. The report therefore supplies no informative production successful-packet estimate. The finite cases instead use explicitly enumerated positive p,q and separately verify the lower-bound construction. A sharper production success lower bound or exact success mass would be additional work.

## Literal PRNG and remaining scope

A literal fixed tag determines one entire word sequence. Neither the group equivariance of an iid kernel nor a maximal iid coupling supplies a probability law, stationarity, independence, mixing rate or error bound for that deterministic object. Completing a quotient theorem does not change the original sampler, certify its literal mixing, or authorize Eye inference.

The exact mathematical conclusions are PROVED under their stated iid/feasibility assumptions. Exhaustive finite certificate checks are FINITE_VALIDATED instruments, not an N83 enumeration or empirical proof of the theorem. The deliberately unaugmented q chain and false-TV certificate are COUNTEREXAMPLES to specific incorrect statements. No N83 mixing time, meaningful success-conditioned bound, uniform-packet law or literal-tag probability claim is supplied; these are outside this completed task's proved scope. No Eye p-value/regrade, family-weight, recovery-gate or cipher SIGNAL follows.
