# Guard-free full-strength tapes (pre-cohort theorem)

Use pull permutations: D_next(i)=D(S(T_b(i)))=D(U_b(i)); emit D(r)
before that update. The just-emitted card has next site U_b^-1(r).
For the actual reachable transition triples (r,b,R_next), the necessary and
sufficient condition is U_b^-1(r) not in R_next, equivalently
r not in S(T_b(R_next)). This is the exact condition, even when queues
correlate r,b and the next bank. If each site in R is an admissible old and
next read with each action, its robust bank form is

    R intersect S(T_b(R)) = empty, for every legal committed b (including blank).

A union-of-reachable-sites test is sufficient, but need not be necessary for
a smaller correlated set of triples. We use the stronger bank form, avoiding
any assumption about a natural-language transition probability.

## Capacity and a construction

N=83, R={0,2,...,80}, S(i)=i+1 mod83. Write X=R and Y=X^c
(41 and 42 sites). Then S^-1(Y)=X union {81}. Every product of disjoint
transpositions T preserving X and Y satisfies the condition. Take a maximal
matching in X (20 pairs, one singleton) and a perfect matching in Y (21
pairs): **41 disjoint pairs per letter**. No disjoint-pair tape on 83 sites
can exceed floor(83/2)=41, so this is sharp and exceeds RAIL's two pairs.
Blank commits use T=identity and satisfy the same condition.

There is a second allowed class of full matchings: pair any x in X with81,
perfectly match the other40 X sites, and maximally match the other41 Y
sites. These are the only possible cross-rail edges. T(X) must lie in
X union {81}; conversely this containment suffices. The bridge family is
also 41 pairs and satisfies the exact same robust condition.

With R all83 sites, U_b^-1(r) is always reachable next: impossible. More
generally 2|R|<=N is necessary for disjoint R and U_b(R). This is a
bank-universal result; a phased restricted bank must instead use the exact
transition-triple criterion above, and is not an 83-site universal bank.

## Action bits, carefully distinguished from seed bits

For k disjoint pairs in n sites let M(n,k)=n!/((n-2k)! 2^k k!).
The rail-only maximum has M(41,20) M(42,21) formal distinct tapes per
letter. Each factor is41!!, giving 2 log2(41!!) action bits/letter.
The bridge count is the same, so the complete admissible maximum class has
one more bit/letter. A fixed structural no-double rule costs no secret bit
by itself. Relative to unconstrained maximal matchings, the restriction
costs log2 M(83,41) minus the admissible log-count (computed in BITS.json).
A public rule has zero action bits; a freely chosen matching has the
formal counts above; the implemented deterministic 32-bit seed sampler
has at most32 effective random bits per whole key, not this formal entropy.
Initial deck labelling adds log2(83!) formal mechanical bits but is a gauge
for equality-only scores. No bits are inferred in this experiment.

## Covariance and the queue bound

For any two states with the same auxiliary queue h, E=sigma D implies
E U_b=sigma D U_b for any common future committed b. Their read sites are
the same deterministic functions of h and the current decoded letter.
Therefore output_E=sigma(output_D), exactly, without a last-output guard
exception. A d-letter FIFO agrees after d common input letters; at the
next emission E D^-1 is a fixed map forever. For d=0 it is immediate.
The sum reader uses 2*((a+sum(q_j+1)) mod41), blank entries contributing0.
For an isolated unequal-letter fork, queue sums differ by a-b for the
following d ticks, the decks are still identical, and a-b is nonzero
mod41 for both EN27 and FI30: zero aligned returns during those ticks.
Multiple unequal letters can cancel, so this is not a whole-card zero law.

A common plaintext block of length L guarantees only its last max(0,L-d)
outputs follow the fixed map. All detector quality/length/triangle support
conditions must be measured again. Thus removal of the guard removes its
specific covariance failure: any remaining **mechanical covariance** floor
loss relative to K0 comes from queue trimming and read-site restriction.
This does not prove a numerical floor-rate inequality: action-dependent
label diversity, accidental passages, shared-source edits, and the detector
filters also affect the counted floors. No causal attribution of a floor
rate gap to a guard follows from comparing different action/reader laws.

## Two-class flatness and output statistic

If within-class output labels are uniform in fixed disjoint classes F,N of
sizes41,42, two outputs agree with probability wFF/41+wNN/42, where wFF
and wNN are their joint class probabilities. It is not generally1/83.
A single-output F weight p has collision mass p^2/41+(1-p)^2/42 and
Pearson noncentral contribution n*83^2*(p-41/83)^2/(41*42).
The exact observed two-class Pearson statistic is
(nF-n*41/83)^2/(n*41/83)+(nN-n*42/83)^2/(n*42/83).
Report it for all/b/bc using the same masks as flatness, and F fraction.
The partition is frozen as initial-deck labels in X for rail arms, and
initial F-region labels for K0/LF/QT. Labels are not learned from outputs.

A rail restriction does not by itself create a permanent 41-label output
alphabet: the common S moves read-site labels out, and all83 sites can
feed the reader at later times. Here S does not preserve X/Y, and a fixed
label partition need not be dynamically invariant. The formula above is
conditional on within-class uniformity; our statistic detects persistent
initial-class bias without assuming that hypothesis. For a uniform random
initial labelling every single output marginal is exactly1/83 after key
averaging; finite fixed-key time averages and cross-body correlations can
still have bias. The inherited K0 class-mixed warning therefore remains a
testable qualification, not a reason to assume either flatness or bias.
