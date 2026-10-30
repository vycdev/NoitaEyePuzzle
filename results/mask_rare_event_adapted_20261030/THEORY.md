# Step 600: pre-generation theory

Write position-to-face decks as E=D Δ and pull actions as U_a=S T_a.
Emission precedes the update. Then Δ'=U_a^-1 Δ U_b. For a common
action this is conjugation: cycle type, moved-set cardinality m, and
nonidentity persist. For a whole common word, transport the readers back
through its action product; every unguarded equality is avoidance of the
initial moved set. The probability is an expectation of a product of
indicators along the source/reader path, not generally a product of scalar
probabilities.

For any current state, let qL(a),qR(b) be the raw read sites. Define
f(D,q,last)=spare if D[q]=last, and q otherwise. The exact next-tick
probability is

  sum_(a,b) p(a,b | source contexts, edit state)
    1{D[f(D,qL(a),lastL)] = E[f(E,qR(b),lastR)]}.

On a shared tick b=a. With matched raw readers and inactive guards, this
reduces to 1 minus the source-weighted reader mass on supp(Δ). Uniform
iid readers over all N sites give P(run13 | m)=(1-m/N)^13, with
log10 P=13 log10(1-m/N). For N83, m=0 gives 0 decades; m=16,32,48,64,80
give approximately -1.21,-2.75,-4.87,-8.32,-18.74 decades. These are
reference tails, not natural-source family predictions. Even m does not
identify the mass hit by an A27/A30 read bank, and conjugated paths are
correlated. Uniform support and distinct readers instead give
C(N-13,m)/C(N,m).

K0 uses q(a)=read[a] and accepted CORE8 actions; its universal no-double
condition makes the transient guard inactive. Thus the weighted avoidance
formula is exact on every common suffix. LF4-TC6 uses
q(a)=read[(sum(previous3)-a) mod A]. Three common inputs align histories;
before that its two raw readers can differ. Its actions are the six-pair
prefix of an accepted eight-pair recipe, without additional rejection.
The no-repeat guard is retained, so the general predicate is required even
after history alignment. QT_TC6_3 uses
q(a)=read[(a+sum(queue entries+1)) mod A], excluding empty queue slots,
and commits the action of the oldest three-tick queue entry after emission.
After three common inputs the queues align; from then common committed
actions conjugate Δ. Before flushing, different queued actions can still
change m. Its transient guard is also retained.

At a differing committed-action tick, Δ'=U_a^-1 Δ U_b can expand, shrink,
or cancel to identity; there is no monotonic support law. Two CORE8 actions
have relative support at most 32; two TC6 actions at most 24. Hence each
different action can change m by at most that bound, capped at N. Four
edits can already cover all N83 sites; the second burst can expand or
cancel the existing discrepancy. QT shifts these action effects three
ticks later. Equal plaintext during S1's gap and final suffix therefore
does not enforce ciphertext equality, and an edited tick can occasionally
emit equal ciphertext after the fork.

The first edited tick after the common opening always emits different
faces in the three families: their states and history/queues still agree,
and each bank is injective. Thus the prescribed first tick is the observed
fork without conditioning or an unbounded search for a later mismatch.

For SMC, z_t is the survivor fraction after the exact finite-automaton
potential, followed by multinomial resampling. With fixed particle count,
the product of z_t is an unbiased normalizing-constant estimator for each
outer key/opening. Extinct systems have estimate zero and remain in all
averages. Averaging outer estimates targets the declared key/book/opening
mixture. Bootstrap intervals cannot discover unseen key tails and a zero
bootstrap interval is not a confidence upper bound. No positive floor or
pseudocount is substituted for zero. Ordinary binomial effective-trial
upper bounds are inapplicable to correlated resampled genealogies.

T2 is the deterministic automaton: first unequal burst length1..6,
equal gap1..8, second unequal burst1..6, then at least13 equal ticks.
It accepts by tick33 and remains accepted. T1 requires 4 unequal,4 equal,
4 unequal,13 equal from the fork. T3 counts at least18 equal among lags
1..32, excluding the fork. Dead means no accepting completion remains.
These are ciphertext events. T1 was chosen using the published mask and
earns no weight. T2 is the primary finite look-elsewhere union.
