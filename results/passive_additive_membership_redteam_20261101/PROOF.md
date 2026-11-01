# Independently reconstructed passive additive limitation — step857

Start 2026-11-01 21:39:45 UTC. This paper and algorithm design precede reading
step855's detailed proof, code, reports or bulk. Its headline is disclosed by
the task; this is not a blind experiment or a claim of mathematical priority.
One author writes three different algorithms. Shared literal recipes, JSON
schema/canonical serializer/strict parser, arithmetic and supervision are disclosed.

## The exact statement

Let N be prime, 3 <= A < N, D=(d_a) distinct nonzero residues, rho a SUPPLIED
bijection, q0=0 SUPPLIED, and pi a SUPPLIED full-support IID source on the
labelled alphabet. ADD sends (q,a) to r=q+d_a mod N and emits rho(r). PERM
sends it to r=q+d_sigma_q(a) and emits rho(r), with sigma_q a permutation.
The state becomes the ACTUAL output coordinate, not a source-dependent proxy.
Their entire finite wire-cylinder laws agree iff pi_a=pi_sigma_q(a) at every
reachable state q, for every a. Equivalent orientation: pi_sigma_q^{-1}(b)=pi_b.

Proof: a wire prefix determines every state by rho inverse. Given its final q,
the next-label probability at rho(q+d_b) is pi_b for ADD and
pi_sigma_q^{-1}(b) for PERM. Distinct D makes those individual, not aggregated,
probabilities. If every reachable conditional kernel agrees, products agree
for every finite cylinder, including the empty product 1 and zero cylinders.
Conversely, equality of all cylinder probabilities permits division by any
positive prefix mass reaching q, hence equality of every next-label mass and
the displayed condition. No division by a zero prefix is allowed.

Both models have the same support graph: outgoing coordinates q+D. Because
pi has full support, all these edges are positive. Repeated d0 edges reach
all N states: choose a=sigma_q^{-1}(0) at each PERM state, and use primality
and d0 != 0. Thus here every state is reachable. More generally the argument
only constrains the common reachable set; permutations at unreachable states
cannot affect a reset law. For a nonprime illustration, N=6,D={2,4} keeps
reset0 in the even coset; different permutations at odd states are invisible.
This illustration is outside the prime/A theorem and earns no domain extension.

Uniform pi permits every permutation; tied pi permits permutations within
equal-mass classes; pairwise distinct pi forces sigma_q=id at every reachable q.
Full support makes wire SUPPORT identical for all these PERMs even when masses
differ. Equal support is weaker than equal law; equal law is weaker than equal
fixed-source function. With supplied coordinates the complete exact kernel is
a decision certificate; a finite collection of short paths alone is not an
all-length proof, and finite empirical frequencies cannot prove exact equality.

## Inverse, replay, and no doubles

Given q and a physical label c, set r=rho^{-1}(c); find the unique b with
d_b=r-q. If absent, the wire is illegal. ADD recovers a=b; PERM recovers
a=sigma_q^{-1}(b). Update q=r from the received physical label. Re-encrypt
the recovered source under that supplied ORIGINAL rule and reset; every legal
wire replays exactly. Empty source/wire retain reset0 and probability1.
Since r-q is nonzero, consecutive emitted labels differ; the first output
also differs from rho(0). This uses injective rho and nonzero D.

## The particular SWAP and physical mutation contract

SWAP exchanges SOURCE INDICES 1 and 2 only at q*=d0. All other actions/states
are unchanged. Singletons at reset0 agree with ADD. Source01 reaches q* and
then emits rho(d0+d2), whereas ADD emits rho(d0+d1); these labels differ.
No other fixed additive steps with this supplied rho/reset can implement SWAP:
singletons already fix every step, and01 contradicts those steps. Its source
action T1 is noninjective: T1(q*)=q*+d2=T1(q*+d2-d1), where the latter state
is different from q*. Local a->r remains injective at each q. Thus invertible
decoding does not require each fixed-source action to be a permutation of states.

M1 SUPPRESS_SWAP: actual step index b=a in BOTH laws at every state. Original
inverse, rule and pi expectations remain ADD/SWAP respectively. M2 GLOBAL12:
let tau exchange source indices1/2; actual b=tau(a) in ADD, and
b=sigma_q(tau(a)) in SWAP. At q*, two exchanges cancel in SWAP. These are
SOURCE INDEX exchanges, never physical-label or coordinate arithmetic. Actual
coordinate r=(q+d_b)%N; actual label is r under identity naming and
(r^3+7)%N under cube naming. Original inverse expects sigma_q^{-1}(b), so
M2 returns tau(a); original replay of the SUPPLIED source differs. M1 fails
the original SWAP rule precisely when the physical path uses1/2 at q*.

Event laws are derived directly: actual edge rho(q+d_b) carries pi_a where
a is the inverse of the actual source-index map. Under M1 SWAP's pi1/pi2
edges are exchanged relative to its original rule at q*. Under M2, ADD edges
d1/d2 carry pi2/pi1 everywhere; SWAP has the same global exchange except
its trigger cancels the original exchange. Uniform/tied masses therefore can
remain exactly correct despite physical rule errors; distinct masses expose
nonzero rational differences. No summary-count change defines a correct mutant.

## Independent algorithms frozen in this paper

A: chronological forward source simulation, original supplied inverse and
source replay; exact source histograms; construct every q/action edge, then
materialize every zero and positive coordinate kernel cell.
B: reverse edge ownership by delta=(r-q)%N for every coordinate pair; weight
the resulting wire tree by recovered source ownership; only the six literal
native source paths are visited. Independently derive inverse, replay,
observers and exact law decisions. Tiny paths use all40 labelled source words.
C: independently expand a numeric catalogue, construct action lookup arrays,
simulate original paths and decode/replay separately; reconstruct every dense
kernel, mass and decision cell. Consume the ENTIRE parsed report, continue
through every expected row/cell after any mismatch or omission. Syntax-only
rejections are distinguished from physical semantic sensitivity.

All-length theorem rests on the proof above. The624-row native/tiny interface
is finite verification, not a native census. Finite selected mass totals are
not normalized; absent native source words are not assigned zero probability.
No correlated source, unknown naming/reset mixture or arbitrary hidden-state
realization claim follows. No Eye input, Eye likelihood, recovered bits,
family weights, Tier2 or recovery-gate credit follows.
