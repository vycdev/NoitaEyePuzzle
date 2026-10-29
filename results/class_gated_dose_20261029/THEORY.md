# Step328 theory, fixed before synthetic packets

Let the persistent permutation deck be D, direct read sites R_a, and the shared
right action S. Put U_a=TC8_a for a in G and U_a=S otherwise. Emit through the
injective reader with317's ephemeral previous-face exclusion, then D'=D U_a.
There is no new key entropy. Common inputs apply the same right permutation,
so unequal persistent decks cannot merge on a common input. Different actions
can cancel previous differences. A gate is fixed from complete public books,
never from a generated packet, output score or Eye array.

For independent letters with law p, write g=sum_G p_a, h=1-g,
c=sum_a p_a^2 and h2=sum_notG p_a^2. An ordered pair conditioned on disagreement
has probability q=(h^2-h2)/(1-c) that both letters are outside G. For a general
joint pair law J, q=sum_{a!=b,a,b notin G} J_ab / sum_{a!=b} J_ab.
Thirteen independent *differing* ticks avoid every gated disagreement with
probability q^13. A13-clock window containing m differing ticks has q^m under
independent conditional pair draws; common ticks impose no gate restriction.
With nonstationary independent pair laws use product q_t. With correlated
natural strings the exact event probability is a joint expectation of indicator
products, not a product of marginal probabilities. Full book frequency alone
cannot provide that joint expectation. Conditional on an actual source path,
the indicator is computed exactly. Union bounds over windows need not be sharp.

Starting with equal decks, absence of gated disagreements is sufficient to keep
them equal. It is not necessary: gated actions may coincide or cancel. Moreover,
it is not itself a ciphertext13-run: emissions at differing source letters are
unequal when the banks agree. For four forced differences followed by13 common
inputs, q^4 is a sufficient *deck persistence* probability. With universally
inactive guards it is a lower bound on the output-run probability. Without that
certificate multiply by the conditional probability rho that the first common
emission synchronizes the last-face register. Given equal decks and two distinct
last faces, first-common equality has probability1 minus the common-letter mass
at the read sites occupied by those last faces. Once both deck and last agree,
common continuations agree exactly. No fixed burn-in is presumed for production.
The317 tiny CG8 fixture has inactive guards and is reproduced at N9/A4.

An explicit approximation separates a persistence component from mixed states.
At lag k, let c_k be source equality probability, M_k the number of preceding
source differences including the fork, and rho_k the reader synchronization
factor. Put a_k=E[1{source_equal_at_k} rho_k q^M_k]. With a mixed-state chance
return r_k, r_k+(1-r_k)a_k approximates Pr(output_equal_at_k).
Then E[S2] approximately sums these over all36 pairs and lags1..32.
The exact expression is the same sum of actual pair-state return probabilities;
near-class finite-support residuals and cancellations are omitted by this closure.
For fixed source and rho/r, increasing nested G decreases each a_k, predicts
lower S2 and fewer persistence13-runs, and increases the action mixing dose.
Mass alone does not predict histogram/card containment; that is measured.

The late fraction uses lags17..32: ratio of summed return probabilities there to
summed return probabilities at1..32. This is a ratio-of-expectations approximation,
not E[observed ratio]. A nearly constant persistence term has an opportunity-
weighted late fraction; if M_k grows with k, its late fraction decreases with dose.
If source equality instead starts late, or the near-class residual has a delayed
return profile, the direction may reverse. Thus no universal monotone late-fraction
law follows from g. We predeclare reporting both this closure and source-path
persistence diagnostics, with residuals explicit; no late-fraction sign is a kill.
A strongly reversed S2 dose trend (rank correlation>=+.5 across six nested ranked
arms) rejects the stated qualitative S2 closure; weak deviations are finite-screen
uncertainty. Exact identity/oracle or covariance failures cause THEORY_FAIL.

Tiny validation reuses317's exhaustive covariance and killed pair-state checker,
with N6/A2,N7/A3,N8/A4,N9/A4. S swaps each reader with its paired nonreader.
An active letter a cancels the swap at reader(a+1)mod A; this is exactly317's
CG8 action when a=3 at A4. This ensures every possible previous emitted face is
ejected from the reader bank. Every arm is a fixed right-action family. LF4 has
its declared3-letter register burn-in. Every relative face permutation and every
next input is enumerated; every pair of length2 prefixes receives the fixed32
common continuation with317's exact face-symmetry reduction at N7–N9.
Weights(6,4),(5,3,2),(4,3,2,1),(4,3,2,1) define the independent source laws.
The exact full49 equality mask and four-different+13-common endpoint are checked
against an independent inverse-location DP. A separate short brute enumerator
and a binomial-category enumeration check q^13 exactly, retaining integer
numerators/denominators. Finite toys establish conditional mechanics only.
