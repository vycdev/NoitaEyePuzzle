# Exact laws and kills, before the saved-packet census

The proposed universal position-parity lock is **killed**: an odd 83-cycle has no nontrivial parity homomorphism. The proposed need for an action to cross rail classes is also **killed**: identity actions already admit odd returns through the spare site. Neither a universal flat spectrum nor its impossibility follows from action strength alone. All claims here concern the literal pull-code laws below, not every Context or Letter-dependent cipher.

## Exact return criterion

Code inspected: 644 `reused611/machines599.cjs`, `constructions599.cjs`, `worker621.cjs`; 632's identical matching construction and THEORY; the pinned TC109/core/K0 factory; and 703's `keys437.cjs`, `keys450.cjs` and literal `canonical419.cjs`. A deck D is a bijection from sites to labels. Before tick t, emit D_t(r_t); then D_(t+1)=D_t composed with U_t, U_t=S composed with T_(a_(t-d)), with blank commits T=identity. Reader r_t is determined by the current letter and the FIFO. In a guarded arm use its effective reader site, which may be the spare. The guard replaces the output-bank face; it does not alter the deck.

For g>=1, equality is **equivalent** to

    U_t U_(t+1) ... U_(t+g-1) (r_(t+g)) = r_t.

Proof: substitute the deck recurrence and cancel the injective D_t. Equivalently transport the first card forward in physical time by p_0=r_t and p_(h+1)=T_(t+h)^(-1)(S^(-1)(p_h)); equality holds iff p_g=r_(t+g). At each step, if S^(-1)(p_h) is outside the action's moved support, p_(h+1)=S^(-1)(p_h); otherwise the specified inverse action determines it. This is necessary and sufficient; just belonging to the future reader *set* is necessary but not sufficient. It handles repeated actions, FIFO correlation and unequal reader probabilities without an independence assertion.

## The real nearly alternating obstruction

For every rail R_k_d, X={0,2,...,80}, Y=the other 42 sites, S(i)=i+1 mod83 and every T preserves X and Y. WF11 preserves the same sets (its two 41-site cycles additionally fix82). Define b(p)=0 on X and1 on Y. Directly, for *every* legal T,

    b(p_(h+1)) = b(p_h) XOR 1 XOR 1{p_h=82}.

Indeed X maps under S^-1 into Y; odd Y sites map into X; the sole exceptional Y site82 maps to81 in Y. Thus two reader endpoints in X can agree only if

    g = number of departures from site82 (mod2),

and the exact endpoint-site equation above must also hold. This is a one-defect alternating transport law, not a fixed parity assignment to ciphertext labels. It is plaintext-independent as a *necessary path identity*, but the frequency of using82 and the selected endpoint are source/key-dependent. At g=1 equality is impossible, because X intersect U(X) is empty. At odd g>=3 the defect is legal. Actions move the card within the rails and can change its access to82; crossing between X and Y by T is not necessary. The original orchestrator interpretation is therefore corrected.

## Expected rates and the limits of a scalar dose formula

An exact expectation under a specified law is the expectation of the indicator of the displayed product equation, over the key, FIFO state and source word. For iid letters with probabilities pi, sum over q~pi^d, a_0,...,a_g~pi and their delayed actions; the reader is `2*((a+sum(q_j+1)) mod41)`. The same finite transducer sum is exact for WF's fixed readers (d=0), and for K0 if last-output/effective guard reader is retained. For prose, use its actual joint word law instead of a product pi. Quenched repeated-letter actions do not become independent because a key was sampled randomly. Consequently **there is no exact expected-rate function of k alone**.

A useful explicitly annealed approximation redraws the matching independently at each tick and uses independent uniform endpoint readers over all41 sites X. For rail size m and j disjoint pairs, a particular site is fixed with probability1-2j/m and sent to each other site with probability2j/[m(m-1)]. With j_X=round(20k/41), j_Y=k-j_X, form B_k as these two block matrices and let P_k[p,q]=B_k[S^-1(p),q]. Then

    Pr(equal at gap g) = rho_X^T P_k^g 1_X / 41.

This is exact for that annealed/uniform-reader surrogate, not for the saved natural packets. An even simpler uniformly refreshed Y-class approximation gives

    Pr(equal) ~= 1/83 + (42/(83*41))*(-41/42)^g.

It predicts strong even/odd contrast and roughly linear small odd-gap counts. The task's numerical THEORY_PREDICTIONS.json compares the full83-site annealed formula, with actual opening-removed opportunities from730, against its committed means; every residual is retained. Uniform X is a better approximation for a rotating bank than for WF's fixed27/30 readers; no fit is performed.

K0=G8 instead uses the TC109 within-class shuffled S and a fixed reader subset inside its41-site regionF, with sparse shuffle crossings, eight sequential (not necessarily disjoint) swaps, and an effective spare guard. G16/24/32/41 extend those tapes. There is no X-to-Y alternation premise, so the one-defect law does not apply. Staying inside the preferred41-site class yields a return scale near1/41=2.44%, rather than1/83=1.20%; leakage, finite time, nonuniform readers, guard and prose alter it. The saved roughly2% counts are consistent with that mechanism, not an exact consequence of eight swaps. Covariance alone does not force flat marginal output.

## Legal removal of the obstruction

Keeping the rotating41-site union, +1 shuffle and unguarded robust bank separation forces U(X) into its42-site complement, hence the same one-defect identity. Changing only a matching dose cannot remove it. Also, at size83 every independent41-site reader set on the +1 cycle is a rotation of this nearly alternating set. Those are scoped kills, not a proof that no parity-free legal arm exists at six swaps and delay3.

One new post hoc arm is frozen: **IRREG_R6_3**. Reduce the rotating bank union from41 to alphabet size A (27 or30), sample a uniform independent A-subset B of C83, rotate letter names within that bank modulo A using the same length3 FIFO sum, retain S=+1 and six disjoint swaps (three within B, three within its complement), and use no guard. This changes the reader/key law, not the TB3/A+BE3 source. Independent sets are sampled by a uniform stars-and-bars composition of83-2A into A cyclic gaps, followed by a uniform origin; every subset has exactly A representations. Each U(B)=S(B), disjoint from B. Therefore no double is possible for any source. Distinct reader sites and a bijective deck give an exact decoder. After three common letters the FIFOs agree; arbitrary decks differ by one left label permutation, which commutes with every common right action. This proves covariance after the stated delay. A random sparse independent bank has many gaps and no required two-colour partition covering82 of83 sites. This removes the *compulsory* one-defect identity; it does not guarantee a flat finite spectrum or Eye inclusion. Small-prime and83 certificates precede source generation. This is a new law/question, not reopening680's closed repair line.
