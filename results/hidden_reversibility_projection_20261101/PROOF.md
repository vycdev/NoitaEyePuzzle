# Full finite-path projection theorem (prospective, step830)

Let S be finite, P a stochastic matrix, and pi a probability vector. Assume
pi_i P_ij = pi_j P_ji for every i,j. Start X_0 with law pi. Let g:S->A be
deterministic, used at every time, and time-even: reversing a trajectory does
not change the meaning of g at a state. Put Y_t=g(X_t). Then for every m>=0
and every a_0,...,a_(m-1), including zero-mass words,

  Pr(Y_0...Y_(m-1)=a) = Pr(Y_0...Y_(m-1)=reverse(a)).

For m=0 both sides are 1. No irreducibility, aperiodicity, positive pi, or
Markov property of Y is required. The statement is about the stationary law,
not a realized finite histogram, a reset trajectory, or an unknown source.

Proof. Detailed balance implies pi P=pi by summing over i. A hidden path
x_0,...,x_(m-1) has mass pi_(x_0) product P_(x_t,x_(t+1)). This equals the
reverse path mass. One proof avoiding division by zero is induction: replace
pi_(x_0)P_(x_0,x_1) by pi_(x_1)P_(x_1,x_0), move pi through the successive
edges, and commute scalar factors. Thus even zero-support paths agree.
Reversal is a bijection between the hidden paths emitting a and those emitting
reverse(a). Summing proves the assertion, with no lumpability step. In matrix
notation the same probability is pi D_(a0) P D_(a1)...P D_(a_(m-1)) 1.
This is a consequence of path reversal, not merely symmetry of pi_i P_ij.

## Exact boundaries and transformed laws

1. **Reset.** With initial rho instead of pi, stationary path reversal is not
available. If rho is supported on positive pi, each path's forward-minus-reverse
mass is its stationary path mass times
rho_(x0)/pi_(x0)-rho_(xlast)/pi_(xlast). There is no reason for this to cancel
within an emission fiber. More generally, for a fixed horizon T, let mu_t=rho P^t.
The reversed chain starts at mu_T and uses time-dependent transitions
Q_t(j,i)=mu_t(i)P_ij/mu_(t+1)(j) (arbitrary at a zero denominator). Its emission
is g at the corresponding reversed time. This gives the correct reversed law;
it need not be the original reset experiment. Constant emission can hide all
reset asymmetry. A different stationary rho with detailed balance also works.

2. **Edges.** For Z_t=e(X_t,X_(t+1)), stationary ordinary reversal changes the
emission to e^R(i,j)=e(j,i). Under detailed balance,
Pr_e(word)=Pr_(e^R)(reverse(word)); equality within the same emission law
requires reversal invariance of e on positive-flow edges, or a separate
cancellation argument. An asymmetric edge reader is not an even state reader.
If emissions at edges are stochastic and conditionally independent given the
hidden path, transpose the entire edge-emission distribution, not just its mean.

3. **Time-odd coordinates.** Let theta:S->S be an involution, pi(theta i)=pi(i),
and assume generalized balance pi_i P_ij=pi_(theta j) P_(theta j,theta i).
Telescoping now equates a path's mass with that of
(theta x_last,...,theta x_0). The transformed state reader is
g^theta(i)=g(theta i), and the edge reader is
e^(theta R)(i,j)=e(theta j,theta i). Therefore
Pr_g(word)=Pr_(g^theta)(reverse(word)), and likewise for edges. Ordinary output
reversal follows if the reader is theta-even on occupied states. If
g(theta i)=r(g(i)) for an output involution r, the correct symmetry is
word -> r(reverse(word)). A well-defined output r need not exist. Merely
calling a coordinate velocity does not establish generalized balance.

4. **Source.** A cipher state updated by plaintext a via F_a is Markov with
P_ij=sum_a q(a)1{F_a(i)=j} only for the stated iid, state-independent source
(or after a valid marginalization proof). Correlated source history or adaptive
choices generally require augmented hidden state; stationarity and detailed
balance must hold for that joint state. A joint source path law must transform
along with the state path; inverse actions can require a changed letter law.
Even a reversible source alone does not prove reversibility of its coupling to
the machine. No natural-language source prior or passive bridge is supplied here.

5. **Persistent keys.** Conditional on each fixed key k, the theorem applies
if its stationary joint kernel and even reader satisfy the hypotheses. Mixing
such reversible path laws with any fixed weights preserves reversal. Conversely,
averaging one-step matrices across keys drawn once per message does not replace
the mixture of complete conditional path laws: the averaged state process can
be non-Markov. Include K as a conserved hidden coordinate, with a stationary
conditional initial law, and check balance/reader there. Key/source dependence
requires their actual joint law. Averaging cannot repair an invalid contract.

## Literal counterexamples and legitimate no-change cases

The eight recipes in recipes.py are the complete boundary menu; no selected
population or inferred null power is claimed. These proofs establish their
purpose before numerical validation.

* Reset: P has both rows (1/2,1/2), rho=(1,0), g=(0,1). Prob(01)=1/2,
  Prob(10)=0. The identical reset with g=(0,0) has reversible output.
* Edge reader: reversible star 0--{1,2,3}, center chooses each leaf with 1/3,
  leaves return deterministically; pi=(1/2,1/6,1/6,1/6). Outward/inward bit
  pairs on the three spokes are 00,01,11. In stationary random phase this is
  an iid concatenation of these pairs, each with 1/3. Prob(0010)=1/27 but
  Prob(0100)=1/18. Symmetrizing the reader (outward and inward both 0,0,1)
  is a legitimate no-change companion to the reversible extension, not a null.
* Directed stationary cycle: uniform six-cycle i->i+1, g=001011. Every binary
  stationary process has symmetric pairs: equality of the two one-bit marginals
  implies Prob(01)=Prob(10). Here 0010 is one of six cyclic windows (mass1/6),
  whereas its reversal 0100 is absent. Hence pair symmetry does not imply
  full-path symmetry under relaxed hypotheses, even for deterministic state
  emission of a stationary finite Markov chain. Under the theorem such an
  example is impossible by the proof, regardless of projected Markovicity.
* The same six-cycle with theta(i)=-i mod6 is generalized reversible; g is
  not theta-even and no output involution r works (one emission fiber splits
  under theta). Its transformed reader gives the correct reversed path law.
* Correlated source: states (r,x) in Z6 x Z2 advance r by1 and flip x by
  c_(r+1) xor c_r, c=001011. Occupy only (r,c_r), uniformly, and read x.
  This is a stationary six-cycle of outputs c. The source has four flips and
  two identities per period: its iid-marginal two-state kernel is symmetric,
  but substituting that kernel for the correlated joint process is invalid.
* Persistent key: states (k,x), k in{0,1}, x in Z6. Fixed k chooses +1 or -1.
  Occupancy is uniform over all12 states; read c_x for k0 and c_(-x) for k1.
  The averaged x kernel is (+1/-1)/2, symmetric, but both conditional output
  processes have the same irreversible c orientation. The augmented kernel
  fails detailed balance; the key-dependent reader cannot be dropped.

For bijections F_a, uniform occupancy is invariant under each action and any
fixed iid mixture. Detailed balance of that mixture additionally requires
weighted reciprocal flows. Inverse-paired actions with equal weights suffice;
individual invertibility does not. At83, fair +1/+2 has166 positive directed
edges without reverse, each flow1/166; fair +1/-1 has166 reciprocal positive
edges of the same flow. The former's detailed balance fails, the latter's holds.
These are symbolic identities, not a new native cohort or an Eye test.

## What this can discriminate

This universal implication rules out only a *fully specified stationary,
detailed-balanced, even-observation path law* if an independently justified
observable law violates reversal. It does not provide that law from one finite
ciphertext. A finite corroboration cannot prove the universal theorem, and a
counterexample to a missing premise cannot refute it. There is no actual-input
arrow of time, finite-sample test, family exclusion, or likelihood movement here.

Shared-shuffle/deck, rotor/ring, near-class swap, finite-memory feedback and
first-return arithmetic families would each need independently motivated
source dynamics and key prior (including persistence), an appropriate joint
stationary initialization or reset treatment, a proved balance relation with
physical reversal, and a reversal-equivariant observable reader/framing before
this obstruction could discriminate them. Uniform letter frequencies, invertible
updates, supplied-key replay or arbitrary numeric renaming establish none of
those premises. Directed stationary families may survive; so may reversible
families with resets, odd/edge readers, or source/key augmentation. No passive
bridge is established; all Eye-family weights and recovery gates remain unchanged.
