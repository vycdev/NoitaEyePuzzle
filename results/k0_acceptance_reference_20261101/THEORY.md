# Independent uniform-word reference, unchanged eight-swap law

This theorem concerns a substituted draw law, not the actual seeded stream.
All lists and the supplied frame are fixed before independent uniform32-bit
words are drawn. The binary64 operations and list order are in SPEC.md.
The restricted reference uses W=WF followed by WN, preserving788's orbit
filter order. The original unrestricted RA12 reference uses numeric W and
the original region lists. Their floor buckets need not assign identical
masses to a particular site. Neither list is silently sorted.

Write B=2^32. For a pool of length n≤83, multiplication of the dyadic u/B
by n has an exact numerator smaller than2^39, hence is exactly representable
in binary64. Its bucket counts are therefore

    b_n(i)=ceil((i+1)B/n)-ceil(iB/n), 0≤i<n.

The large below(1e9) multiplication can round, so it is NOT replaced by that
general exact-product argument. Let k* be the first integer k for which the
actual binary64 expression k/1e9 < .015673386 is false. Determine k* by
integer binary search using this comparison, then h, the first u for which
the actual below(1e9)/1e9 comparison is false. Monotonicity of binary64
multiply, floor and division makes two neighboring boundary checks sufficient
to certify h. The independently executed JavaScript and physical observer
check these boundaries and the constant's exact binary representation.
Thus the cross branch has mass h/B, and the same branch (B-h)/B. It is not
assumed to equal the printed decimal constant.

For x=W[i], selected pool L_b(x), and y in its x-deleted ordered list
Y_b(x) at index j, the ordered pair probability is exactly

    q(x,y)=sum_b b_|W|(i) c_b b_|Y_b(x)|(j) / B^3,
    c_cross=h, c_same=B-h.

Missing x,y terms are zero. Every selected pool must be nonempty. In the
two-pool law with positive same and cross branches this is equivalent to
both pool sizes being at least2, in addition to distinct legal sites and a
correct W list. Invalid domains do not have kernels, even if an individual
draw would happen to avoid the undefined branch. Because each bucket
partition sums to B and c_same+c_cross=B, summing q gives1. q(x,x)=0;
q is generally not symmetric and unordered pairs are not equiprobable.

For a distinguished card at location z, the next transposition sends it to
w≠z iff its ordered pair is (z,w) or (w,z). Thus, with rows as starting
locations and columns as ending locations,

    M[z,w]=q(z,w)+q(w,z), w≠z;
    M[z,z]=1-sum_(w≠z) M[z,w].

The diagonal includes every swap not touching z, not just hypothetical
self-swaps. An unsupported card has diagonal1. The matrix is nonnegative,
row-stochastic and symmetric; in particular its uniform stationary measure
does not imply uniformity after eight steps or of the endpoint permutation.

Let τ_j be the transposition of sites at step j. Exchanging array entries
is right composition: T_j=T_(j-1)∘τ_j. Therefore
T_j^-1=τ_j∘T_(j-1)^-1: the physical location of original card t evolves by
applying each next τ to its current location. For U=S∘T and target r_a,
U[p]=r_a iff T[p]=S^-1(r_a)=t, iff p=T^-1(t). The rejection predicate is
therefore exactly T^-1(t)∈R. Under independent fresh triples the physical
location is Markov with M at every step, so

    p_a=sum_(z outside R) (M^8)[S^-1(r_a),z].

This also proves the backward-vector implementation M^8 1_(outside R).
It never substitutes S(r_a), T(t), or a uniform unordered-pair law.
Since B^3 is a common denominator, integer K=B^3 M gives exact numerators
with denominator B^24; no floating arithmetic is needed after draw boundaries.

Each proposal uses24 fresh independent words. Disjoint proposals are iid,
so C independent attempts give cap probability1-(1-p_a)^C, including exact
zeros and ones. If, separately, each letter has its own mutually independent
infinite word stream, simultaneous one-proposal acceptance is product_a p_a
and simultaneous cap success is product_a[1-(1-p_a)^C]. The product is for
that expressly stipulated reference only. The actual stateful seeded stream
has neither this stipulated independence nor a measured success probability.
Even though fresh iid streams can equivalently be coupled by stopping-time
arguments, that is not a license to multiply deterministic seeded probabilities.

The full accepted permutation law would require all endpoint probabilities
conditioned on acceptance. The reported p values, or one card's eight-step
endpoint marginal alone, do not determine the joint
positions of the other cards, the accepted permutation law, dependencies
among its cycles, or accepted-key entropy. Many joint laws share a marginal.
This is not an identifiability claim about the fully specified iid model:
the complete q and independence assumptions do specify its permutation law
in principle. Indeed the full one-step M determines the unordered-pair law
M[x,y] for x<y. Propagating that law on the full permutation group and
conditioning would determine the reference accepted law, but the saved83-site
calculation here does not perform that propagation or measure its entropy.
Even the complete iid endpoint law would not establish32-bit seeded reachability,
hash-weighted trial probabilities, carried RNG phase across rejections and
letters, finite-seed entropy, recoverable bits or source-conditioned tie rates.

Existence and iid likelihood are now different, computable quantities in this
reference. Existence implies positive p only within a valid domain with every
legal pair of positive mass; positivity alone gives no useful cap lower bound.
The remaining literal seeded question is which24-word proposal blocks occur
on the actual32-bit state orbit, and how their accepted-state sets intersect
successive proposal phases and the states carried between letters before the
100000 cap, under an explicitly specified initial-state/trial prior.

Native bounds use exact integer p numerators and directed100-digit Decimal
division, complement, integer power and products. Complement endpoints are
reversed before exponentiation. Exact zeros/ones are retained. Tiny lower
failure bounds remain positive with an expanded exponent range; rounded cap
upper1 is reported as an interval endpoint, never as exact certainty. A
separate integer, directed significant-digit power validates every native
cap interval during closeout. All serialized numbers and strata are checked.
