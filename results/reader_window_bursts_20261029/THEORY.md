# Reader-window bursts: exact law, step 327

Written before the pilot. Positions are one-based; a 49-tick pair has a shared
natural opening at 1–24 and mutable sites 25–49. Thus 'positions free' means a
uniform k-subset of those 25 sites, not edits to the stipulated shared opening.
Reader/action conventions follow `results/lf_family_joint_card_20261029/encoders.cjs`,
`results/marathon18_late_resync_20261029/encoders.cjs` (TC8), and
`results/marathon18_late_resync_20261029/tc109.cjs` (two-class key). The exact
binary fixture follows the explicitly separate two-change law in
`results/persistent_mask_law_independent_redteam_20261029/study.py`.
No Eye array is needed for this theory.

## Registers do not guarantee output bursts

Let A be the plaintext alphabet, R an injective read bank, e its first omitted
site, and D,E position-to-face permutations just before a tick. A persistent
update is D'=D U_a, E'=E U_b, with U_a=S T_a and T_a a product of eight
transpositions. Readers are K0: R[a]; LF3: R[(h1+h2-a) mod A]; LF4:
R[(h1+h2+h3-a) mod A]. Histories begin with zeros, slide after emission, and
the temporary no-repeat guard is undone before the persistent update.

Write d_j=b_j-a_j mod A (zero except at substitutions). LF-w's reader-index
difference at t is

    rho_t = -d_t + sum(d_(t-i), i=1..w-1) mod A.

For K0 it is d_t. An isolated nonzero substitution at j therefore changes the
raw reader at precisely w ticks j..j+w-1 (or one tick for K0), before window
censoring. The *potential* intervals of nearby substitutions overlap when
separation <w and touch when separation =w. Their actual reader differences
can cancel modulo A. This is not a theorem that ciphertext inequality bursts
have length w: unequal decks can compensate unequal reads, and equal readers
can hit a deck difference. Adjacent output bursts merge whenever no intervening
equal output survives, irrespective of the substitution spacing.

## Exact equality, including different previous outputs

Put Delta=D^-1 E, vL=D^-1(lastL), vR=D^-1(lastR), using -1 for an absent
previous face. Let qL,qR be the physical raw reader sites. Define

    l = e if qL=vL else qL
    j = Delta(e) if Delta(qR)=vR else Delta(qR).

The guarded emissions agree **iff l=j**. This is exact for any deck, readers,
histories and distinct or equal previous outputs. It gives a deterministic
per-tick prediction that can be independently checked against physical emission.
The guard can create or erase raw equalities; support avoidance alone omits it.

The update is Delta'=U_a^-1 Delta U_b. Common inputs conjugate Delta, preserving
its support size and nonidentity. The face-coordinate left difference Q=E D^-1
is constant on a common-input tick. At a substitution,

    Q' = Q D (U_b U_a^-1) D^-1.

Starting from identical decks the first Q is a conjugate of U_b U_a^-1 (or its
inverse under the opposite left/right convention). Since each T moves at most
16 sites, each substitution adds at most32 moved sites: after k substitutions
s<=min(N,32k). At two changes TC8 permits s<=64; it does not guarantee a tiny
support. Subsequent substitutions may cancel the difference or increase it.
With aligned readers and inactive guards, equality iff D(q) is outside supp(Q).

## What is, and is not, an exact probability

For an actual conditional reader distribution p(q), aligned histories and
inactive guards, P(equal | state)=sum_q p(q) 1[Delta(q)=q]. It is 1-s/N only
under a reader uniform on all N sites independent of the support. A uniform
alphabet reader instead gives 1-|supp(Delta) intersect R|/A; with a fixed LF
history the Latin map permutes R. For arbitrary guards and paired next-letter
law nu(a,b|X), replace the indicator by the exact l=j predicate and sum over
(a,b). Under the natural-window source, source state and edit plan belong in X.
A support size alone does not specify this probability.

Let T(X,a,b) be the full update (decks, histories, previous faces, source state).
For desired equality z define the finite substochastic kernel

    M_t^z[X,Y] = sum_(a,b) nu_t(a,b|X)
                1[T(X,a,b)=Y] 1[(l=j)=z].

The exact mask probability is pi M_1^= ... M_24^= M_25^!= ... M_28^!=
M_29^= ... M_32^= M_33^!= ... M_36^!= M_37^= ... M_49^= 1.
Any13 and burst-spectrum probabilities replace the mask filter by a finite
run-counter automaton. The initial distribution also averages source windows,
keys, distinct uniform substitution sites and uniformly different replacement
letters. The natural-source matrix is not evaluated by exhaustive enumeration
at N83. Monte Carlo estimates with exact binomial intervals are the planned
unconditional calculation; no invented support-only prediction is substituted.
Exact analytic checks: k=0 has mask probability0 and post-opening any13
probability1; identical-state common ticks agree; isolated raw-reader influence
has length w; the exact predicate must match every simulated output tick. The
state-conditional uniform-letter probabilities will be separately calibrated by
fresh iid probes, with exact binomial intervals. They are not natural-source
mask predictions.

The binary N6 reference uses read sites0,1; spare2; initial identity decks and
zero histories; U0=(3,4), U1=(4,5); fair common binary inputs except opposite
inputs at ticks25,33; guard active. Its denominator is 2^49. We calculate its
numerator anew in two representations. This diagnostic is not a TC8 prior.
