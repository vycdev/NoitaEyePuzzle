# Fixed-route class projection

Write the disjoint coordinate set as the union of blocks B_j, one for each
voice. Its state g_j, reader r_a and multiplication table all belong to G_j.
For a fixed output bijection D define P(D(x))=j for x in B_j. The factory's
route[a] and read[a] are sampled once, then remain fixed in the key. At every
tick the native encoder emits

    c_t = D[offset_j + mul_j[g_j(t)][read[a_t]]],  j=route[a_t].

The multiplication result is an element of that same voice. Therefore
P(c_t)=route[a_t], independently of every state coordinate, preceding input,
opening/fork, common or different reset state, and subsequent update. This
proves the requested projection for arbitrary D; no sampled label naming is
needed in the proof. A change of D conjugates the partition rather than
destroying it. The output block sequence is a fixed many-to-one substitution
of plaintext letters, not a plaintext decoder or a recovery claim.

|Factory arm|Exact output block sizes|EN letters per block|FI letters per block|
|---|---|---|---|
|DICE24|24,24,24,11|8,8,8,3|9,9,9,3|
|DP24|24,24,24,11|8,8,8,3|9,9,9,3|
|HARP83|27,24,32|9,9,9|9,10,11|
|DUET83|41,42|13,14|15,15|
|LOCK18|18,18,18,18,11|6,6,6,6,3|7,7,7,6,3|

The output-block sizes must not be confused with numbers of input letters in
each class. DP24's parity-free reader/update pools change neither the route
nor the coordinate blocks. The literal copied factory and native codec are
pinned in INPUT_PINS; design698 changes only the factory's seed namespace and
common-module import. LEMMA records all 30,480 toy word/initial-state cases
(154,080 characters), and ten full-size carriers (10,270 characters) with
independent physical encryption and decode. Toys use two cyclic voices at
N=7,8,9, not a claim to exhaust the full nonabelian state product. Every full
size local group state/letter emission is additionally checked for membership
in its specified block.

## Reach and escape conditions

A machine escapes this particular lemma only if there is no fixed output
partition and fixed letter map whose quotient emission is state-independent.
State-dependent voice routing can break the premise, but merely renaming
voices or routing through a moving partition need not destroy an alternative
fixed quotient. An escape must be checked against all possible invariant
partitions rather than assumed from its implementation syntax.

Decodability requires a distinct output bank for the input alphabet at every
reachable state, and a deterministic reproducible update after recovering a
letter. Fixed routing is sufficient for the copied machines' distinct banks;
it is not necessary for invertibility. A state-dependent routing design could
still satisfy injectivity. No doubles separately requires that the next
reachable bank omit the just emitted label for every next letter. It does not
follow from state-dependent routing or from injectivity alone.

Continuation covariance is stronger: for any two states there must be one
fixed label bijection intertwining every common continuation. Arbitrary
state-dependent rerouting usually violates that identity. It can survive
only when the routing/banks and transitions are equivariant under an output
action that moves the relevant blocks consistently, with the no-double guard
and injectivity proved separately. Permuting equal-sized blocks or a more
transitive output action is a theoretical possibility, not a new arm here.
Thus these three properties are logically compatible with avoiding this
projection, but none is automatically preserved by changing the route.

## New statistics and limits

X optimizes a subset of canonical detected passages by sum of aligned
lengths. Every selected arrow forces equal class at its endpoints. Q uses
directed within-body adjacent-class mutual information after those equalities
are imposed. X and Q are **not** step662's parity/OCT statistics or step638's
filtered-arrow component maximum F. A passage whose aligned plaintexts differ
can nevertheless be block-compatible; compatibility is not a truth witness.

Report-only X32 allows any number of blocks of size at most32. Five capacity32
bins suffice without loss: merge any two fitting bins. If six nonempty bins
remained, every pair would sum above32; summing their15 pair inequalities
would imply five times the total above480, hence total above96, impossible
with83 labels. Each final bin is a permissible block; empty solver bins do not
count. No secret block count is inferred from this representation.

Exact X-optimality is claimed only when its independently checked feasible
score equals the CP-SAT certified upper bound. Otherwise Q is labelled
incumbent-conditioned and receives the frozen conservative decision handling.
All Q values are searched lower bounds from the fixed budget, not global MI
optima. Choosing a different optimal passage subset can change Q; the frozen
rule chooses the deterministic incumbent returned by the pinned algorithm.

The repeat-map names differ between notes: step661's R/J/M denote constrained
positions, nontrivial components and rank. Step662's table uses R for rank,
J for the number of within-component position pairs and M for the largest
component, with explicit long names alongside them. None of those symbols is
reused as this study's X or Q.

An eventual output-only reading would need the **unchanged** canonical
detector, primary sizes24/24/24/11, CP/search budgets, conservative X interval
and Q-certification rule, and the two frozen split thresholds from this study.
Compute only X bounds and Q_hat, then discard every fitted partition, selected
passage identity and class sequence. No reading is proposed or performed here;
the lead owns any later decision. This study moves no family weight, removes
no key bits and earns no recovery-gate credit.
