# Exact support laws and the limit of any lateness claim

All statements concern synthetic encoders. A pull permutation acts by `D'[j]=D[U[j]]`; `P` maps sites to initial face names. Initial face renaming changes neither support nor equality returns and can be quotiented exactly. Input tokens are iid uniform on the declared A-symbol alphabet in the finite experiment. Keys are quenched: selected once per stream pair, never resampled each tick.

## Occupancy is the law, including K0

For an aligned common passage of length L, distinct-label support is exactly

`D_L = |{c_0,...,c_(L-1)}| = sum_x 1{x is visited}`.

A geometric closing triangle has this same support on each of its three aligned sides. This is not the number of distinct plaintext tokens. A repeated plaintext token can read a different face after a deck action. A fork determines the starting deck/reader state and available aligned length; it does not add a second support penalty to this identity.

For fixed K0 actions U_a, `c_t=P_t(r_a)` and `P_(t+1)=P_t composed U_a`. The read-face walk generally is **not** iid occupancy and is not Markov on the current face alone. The exact finite recurrence is

`F_(t+1)(P U_a, V union {P(r_a)}) += F_t(P,V)/A`,

starting at the post-fork P with empty V. Summing F_L over states with |V|=d gives the entire support law. To average a uniform finite legal key ensemble, average these quenched-key laws with equal key weights. This keeps repeated use of the same letter action; an annealed random-permutation approximation would be a different model.

Equivalently, on the permutation-state transition matrix, delete transitions that emit x to obtain the substochastic matrix K_x. With starting distribution pi, `E D_L = sum_x [1 - pi K_x^L 1]`. For a genuinely iid uniform face walk this reduces to `N[1-(1-1/N)^L]`. For the independent uniform no-adjacent-repeat walk it is `N-(N-1)((N-2)/(N-1))^(L-1)`. Neither closed form is assumed for a fixed deck key. The latter is only a dimensionless reference normalizer in the Stage 3 candidate.

## LF4 with a k-swap core

Let `T_a^(k)` be the ordered product of the first k transpositions, and `U_a=Q T_a^(k)`. The state is `(P,h,last)` with h the previous three semantic tokens. Put `j=(sum(h)-a) mod A`, `b=P(r_j)`, and let e be the first spare site outside the read bank. Emit b unless b=last, in which case emit P(e). This is the same temporary exclusion as swapping the previous face with the spare in an emission copy of the deck. It does not persist in P. Then set `P'=P U_a`, append a to h and truncate, and set last to the emitted face. Replace the K0 emission and transition in F above by these expressions. That is an exact recurrence for every k, including repeated/overlapping swaps. Counting uniform disjoint swaps instead would change the prior.

## AS autokey at lag 2 or 3

Let h contain the previous H inputs, H in {2,3}; emit `P(r_a)`. Choose the full-core action indexed by `(a+sum(h)) mod A`, then perform the positional ejection completion of step386 for current a. Apply that completed pull action, append a, truncate to H. State `(P,h,V)` suffices for occupancy. Two streams' registers agree after H common inputs. Their decks need not agree; they are related by a fixed face permutation after that time. The remaining support is still occupancy of the continuing walk. Register alignment shortens a guaranteed common-action window; it need not lower its density.

## Pair recurrence and a properly limited toy analogy

For post-split returns, advance two such states on the same random a and augment the state by early and total equal-output counts. Start with fork tokens 0 and 1. Eight common tokens give exact `E_toy=E[# matches ticks 1..2]/E[# matches ticks 1..8]`. This is the pooled ratio analogue of E8, not the expectation of individual ratios or a proof of scale invariance. Track a visited mask on the last five common tokens, after three flush ticks. Also count which two-stream suffixes have equal equality kernels, and report support conditional on that event. Common input does not alone guarantee an LF4 isomorph: previous-face/exclusion state also matters.

The implementation exhausts every A^8 common word for every uniform named key tuple in TOY_FREEZE. The key family is deliberately finite: q is uniform among N rotations, each letter has one independent bit selecting its deterministic eight-swap tape. It covers **every key of that stated toy family**, including named-key duplicates, not every possible permutation bank on N cards. The formulas above extend to arbitrary banks, but the numerical toy conclusions do not. N=6..9 and A=2..4 are fully crossed. Support/rho/return means are checked against 100,000 independent inverse-site simulations in each cell, without reseeding after inspection.

## There cannot be a universal positive price for lateness

Here is an explicit fixed-action counterexample, requiring no fitted parameters or unknown input. Use a cyclic Q(i)=i+1 mod N, readers r_a=2a, N>=2A+1, and even m>=6. Let T_0 be identity, T_1 rotate origins 0..m-1 by two, and T_2 rotate them by four. Set U_a=Q composed T_a; the other T_a can be identity. Read-site origins remain even under T_a, so U_a(R) is odd and excludes every emitted read site. Thus no-double legality holds universally, not just on the witness text. Take m=10: both nonidentity T's have 10-gcd(10,2)=8 transpositions. Identity tapes can be padded by four cancelling pairs, making every per-letter action exactly eight swaps after the same Q.

Fork three streams by tokens 0,1,2 and follow by repeated token 0. Their t-th subsequent faces are respectively `t+1`, `((t+2) mod m)+1`, `((t+4) mod m)+1` for 0<=t<m, and all are `t+1` for m<=t<N-1. Each whole common passage visits a new face on every tick, so support=L and rho_k=0 for L<N; every pair of whole passages is an exact isomorph with a composing triangle. Yet there are no equal-face returns during the first m common ticks, followed by immediate returns after m. Every pair has early fraction zero whenever the early window is at most m and the total window exceeds m. All statements follow from explicit permutations; code checks them separately.

This supplies a region with late equality returns and maximal support even for fixed action length and a plain fixed reader. It is not a nine-body source model and makes no claim about all six structure floors. It prevents interpreting any successful eight-arm empirical frontier as a universal family exclusion. Heavy repetition with plain K0 can escape a proposed mandatory trade-off: repeated input drives a long read orbit instead of a repeated output face. Uniform key/source priors may make that region rare; rarity is not impossibility.

## Exact raw-eight-swap legal-key companion

Review identified a scope distinction: the primary toy bank's deterministic positional completion can add a transposition beyond its eight core swaps. It is a legal encoder, but that completion should not be silently identified with the historical rejection-sampled raw-eight-swap bank. LEGAL_TOY_FREEZE and its separate source/seal therefore define a companion with no such completion in K0 or LF4. Enumerate q and four tape selectors per letter, retain exactly every tuple satisfying `U_a(R)` excludes `r_a` for its raw full eight-swap action, and average uniformly over those retained named keys. There are 17–170 legal keys per size cell, including nonempty ensembles for every N6–9/A2–4 cell. LF4's first-one/first-two truncations use their raw prefixes and the usual temporary exclusion. Only AS retains its explicitly defined context ejection.

Every word and every legal key is exhausted, and the same independent simulation controls pass. The companion was added after the primary transfer grade to address this mechanism-scope concern; it changes no frozen frontier coefficient or result and earns no fresh frontier-validation claim. Both ensembles are still finite toy priors, not the uniform distribution on all legal permutation banks.

## Exact design condition from the entire repeat history

Within an overlap of length L, define rho_(L-1) as the fraction of its L-1 noninitial positions whose face occurred earlier anywhere in that overlap. There is one nonrepeat for each distinct face after the first, hence the identity `D_L = L - (L-1) rho_(L-1)`. Support at least 25 is exactly `rho_(L-1) <= (L-25)/(L-1)`. The analogous bound on rho_8 is only necessary when L>9. A period-nine stream has rho_8=0 and just nine distinct faces even across 32 ticks. Thus long-lag novelty, not merely eight-tick avoidance, is the concrete single-stream requirement. Equality-return lateness concerns a different object: fixed faces of the relative deck permutation along that walk.
