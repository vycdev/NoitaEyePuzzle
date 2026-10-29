# Finite-memory merging theorem and quantifiers

Let s_t=(a_(t-k+1),...,a_t), with the appropriate common prehistory when
indices are nonpositive. Physical append/drop implements this identity by
induction. For two inputs, injective fixed labels give UPDATED equality at t
iff s^L_t=s^R_t iff every x_i in [t-k+1,t] is zero. OLD equality at t reads
s_(t-1), hence the window [t-k,t-1]. Clipping at index1 is valid exactly
because the two prehistories agree. Conversely, choose any fixed left string
and any differing right value at each x_i=1; these windows prove the desired
output mask for every such choice. Thus binary relations fully parameterize
feasibility, independently of A>=2 and of the common initial tuple.

After k agreeing input ticks the two full registers are equal, irrespective
of prior registers. This is merger with forgotten information, unlike a
persistent permutation action. In the injective register, equality actually
certifies the last k aligned inputs agree; in an arbitrary merging machine,
outputs need not determine state or suffix. A noninjective map of these same
registers can equate unequal windows. There is no universal converse of
"k common inputs cause merger" for arbitrary deterministic merging machines.
Equal starts and identical full input do force identical output in every
deterministic machine, but later equal outputs alone say much less.

All positions here are one-based. An edit at j affects UPDATED emitted
positions [j,j+k-1] intersect [1,N]; OLD emitted positions [j+1,j+k]
intersect [1,N]. The union of these intervals must be exactly the desired
unequal-output set. Equality windows force every variable within them to0;
each unequal window is a positive OR clause. An empty remaining clause is a
complete contradiction certificate. Otherwise assigning every allowed
variable1 satisfies all clauses, so emptiness is fully decidable without a
heuristic or cap. The accepting-DAG retains all edit masks, including edits
whose influence is clipped off the end for OLD timing. Min/max witnesses do
not replace that DAG or its exact recursive count.

Decodability of these transducers does not imply reversibility of a state
transition. Each UPDATED label carries the new input explicitly; OLD decoding
is delayed one tick and requires a final tuple or flush. Neither needs the
forgotten input in a later state. The input sequence is recoverable from the
whole emitted sequence under the declared boundary information.

For a fixed left input and edit mask with e edits, there are exactly (A-1)^e
legal right strings; the choices at different positions are independent
combinatorially, without assuming any probability law. This bijection proves
the weighted count P(A-1) on either timing, including the final unobserved
OLD edit. Dividing by A^(N-prefix) is justified only for the named conditionally
iid uniform-right source. Uniform binary masks instead divide P(1) by2^(N-prefix).
For independent Bernoulli(q) edits, source mass is sum c_e q^e(1-q)^(N-prefix-e),
with uniform alternative right values if a distribution over strings is needed.
None of these laws is a fitted or inferred natural source.

Step213: for persistent decks with U_a=S T_a and relative Delta=D_L^-1 D_R,
common right action gives Delta_next=U_a^-1 Delta U_a. Conjugation cannot turn
a nonidentity discrepancy into identity. Nonetheless equal outputs along a
finite transported reader path (R3) can return without full merger. Q4's
specific FIFO stores the last four emitted faces, so four differing outputs
exclude equal full Q4 states at the following re-entry boundaries (R2).
The FIFO stores outputs, whereas this toy register stores inputs; the two
claims are compatible. The Q4 argument is not a universal persistent-deck
output-mask impossibility. We construct no83-card encoder and infer no Eye
plaintext relations, likelihood, key bits, family weights or gate credit.
