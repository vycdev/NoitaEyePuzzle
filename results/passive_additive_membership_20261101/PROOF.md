# Passive membership theorem, paper before outcomes

Start 2026-11-01T20:52:51Z. Paper written before any synthetic execution.

Let N be prime, 3<=A<N, D=(d_a) distinct nonzero residues, rho a supplied
bijection from Z_N to physical wire labels, and reset q0=0 with rho(0) supplied.
ADD emits rho(q+d_a) and sets q'=q+d_a. PERM emits rho(q+d_sigma_q(a))
and makes the same update, where each sigma_q is a permutation of source names.
Each source letter is iid from a SPECIFIED full-support probability vector pi.
The two models have the SAME D,rho,reset and iid pi; no unknown coordinate
relabeling, hidden reset mixture or correlated source is included in this claim.

Both maps are causal injections on finite reset sources. Given q and next label,
invert rho, subtract q, find the unique step index b and return b (ADD), or
sigma_q^-1(b) (PERM). Update to the actual observed coordinate, not a guessed
source state. Empty source is its own inverse. A repeated wire, including the
supplied reset as preceding label, would require a zero step, impossible.

THEOREM. All finite wire-cylinder probabilities agree if and only if
pi(a)=pi(sigma_q(a)) for every a at every reachable q. Reachability is in the
common directed support graph with edges q -> q+d_b. All states are reachable:
source index for step d0 can be selected at every state under either model;
full support gives every finite such path positive mass and prime N makes d0
an N-cycle. More generally the criterion is only required at reachable states.
Primality is useful for that simple reachability argument, not for the local
kernel proof.

For b in the step menu, the ADD coordinate kernel entry at q -> q+d_b is
pi(b); PERM's is pi(sigma_q^-1(b)); all other entries, including self edges,
are zero. The proposed criterion is equivalent to equality of these kernels.
Sufficiency: multiply equal conditional probabilities along each physical wire
path from the common reset; invalid paths have zero mass in both. This proves
ALL lengths, including epsilon, not only the fixture lengths.
Necessity: for any reachable q choose one positive-mass wire prefix ending q.
Equality of all cylinder masses makes this prefix mass equal in both models.
Divide each equal extended-cylinder mass by this strictly positive mass. This
identifies every outgoing kernel entry and forces pi(b)=pi(sigma_q^-1(b)).
Bijection and known coordinate interface prevent hidden-state aggregation here.
Without common supplied rho/reset/steps or with correlated sources the theorem
is not an identifiability assertion; those are different questions.

For uniform pi all local source permutations preserve mass. For repeated masses
the invisible permutations are exactly the within-mass-class permutations at
reachable states. For known distinct masses only identity sigma_q is invisible.
An EXACT SUPPLIED output transition kernel plus known distinct pi and the known
coordinates identifies sigma_q by matching masses to source names. This is a
strictly stronger interface than any finite passive sample or unknown natural
language distribution. It identifies actions in this stated class, not arbitrary
hidden-state realizations of the same law.

852 SWAP sets sigma_q=(1 2) only at q=d0, identity elsewhere. Its entire active
anchor0^(N-1) and singleton-reset calibration agrees with ADD. Nevertheless its
fixed-source function differs on 01: first coordinate d0, next ADD d0+d1 versus
SWAP d0+d2. Injective rho and distinct steps make this a physical inequality.
Even allowing a different additive step menu with the SAME supplied coordinates,
singletons fix that menu; thus this is not an additive source-to-wire function
in this interface. In fact the source1 action alone is not injective on states:
its target at q=d0 coincides with the unchanged source1 target at
q=d0+d2-d1, so it cannot be conjugate to a translation by ANY bijective renaming.
That second state differs from d0 because d1!=d2.

For pi1=pi2 this non-additive function has EXACTLY the same entire passive wire
law as ADD. With full support their finite wire SUPPORTS agree for every pi,
including distinct pi: each local permutation merely reorders the same allowed
successors. Equal support does not imply equal masses; equal passive laws do
not imply equal fixed-source functions or recovery of source names. At uniform
pi passive evidence cannot distinguish the pair even with arbitrarily long
observations or infinitely many reset bodies: every measurable output event has
the same probability. No passive test has differential power, and no sound
output-law certificate can assert ADD functional membership against this pair.
It can at most certify a law-equivalence class under these assumptions.

Every finite supported observation has positive likelihood under both models,
so a finite sample alone cannot supply an infallible separation even for known
distinct pi. Distinct pi can allow statistical separation and a supplied exact
kernel allows exact separation. Neither is furnished by unknown Eye prose.
This is not a claim that all passive additive tests fail, that all sources are
uniform, or that any Eye family is excluded. No theorem is claimed for general
correlated-source families. No new source model or recovery gate is proposed.

Nearest-prior review: 852 S1 already exhibits calibration-identical SWAP and
explicitly leaves passive access unpaid. This extension proves the fixed-iid
kernel criterion and all-length invisible alternative, not a new active learner.
834 separates fixed-source functions, key ensembles and interventions; no P/F
key entropy or source census is repeated. Focused IDEAS and map searches cover
passive/additive/iid/permutation/orbit/reset antecedents. No prior exact criterion
for this supplied-coordinate pair was found. This is scoped novelty, not a
mathematical priority claim. Proof review passes; dependent science may proceed
only after the complete protocol, implementation, controls and bounds freeze.
