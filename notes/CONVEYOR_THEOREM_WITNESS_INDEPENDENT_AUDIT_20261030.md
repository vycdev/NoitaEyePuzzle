# Conveyor theorem and witness independent audit — step 543

**FAILED_CONTROL after freeze; the census must be treated as failed under the declared stop rule.** No readable text appeared or was sought. The full synthetic calculations and empty rebuild ran, but a post-seal physical-register check exposed an action-order error in the Q80 menu adapter. The frozen protocol says that any failed control after freeze stops the census as FAILED_CONTROL; it does not permit silently fixing the adapter and rerunning the census under the same freeze. The complete counts below are retained as independently checked numerical receipts, not a passed campaign. This is a rule-imposed stop, not a missing data or time-limit claim.

Started 2026-10-30 06:51:30 UTC; original pre-freeze development pilot 06:51:54; resumed development 06:54:03; freeze 06:57:21; fixed pilot checkpoint 06:57:46; full calculation and numerical seal 07:00:02; empty rebuild 07:02:39; post-seal failed register control 07:03:28. One numerical worker and one numerical thread. The earlier pilot was mistakenly run before controls and remains development only. No Eye arrays, new source draws, key fitting, physical groups, nulls, gate, or family exclusion were involved. The 504 RISING_UNREACHABLE_IN_MENU and unrun physical stages remain unchanged.

## Theorem, conventions and costs

With site-to-label decks D,E, emitted before updates D←DU_a,E←EU_b, put Δ=D⁻¹E. Equality is Δ(r_b)=r_a and Δ' = U_a⁻¹ΔU_b. Function composition acts right to left; chronological letters a₀,a₁,… yield product U_a₀U_a₁…. Time 0 is the first differing pair, K includes time 0, and lag ℓ is the emission at time ℓ; it is unequal iff ℓ<K. For common suffix v, Δ_v=P_v⁻¹Δ_KP_v, so a common reader r_c returns exactly when P_v(r_c)∈Fix(Δ_K). Its path length at lag ℓ is ℓ−K.

Split each lag into nonnegative unequal and common contributions. If the early means are bounded by e_d and e_s and the late common mean is at least L, then o_early≤e_d+e_s=e and o_late≥L. L>e proves a rise; L≥1.5e proves the requested ratio when o_early>0. If e=0 and L>0 the difference is positive, while an ordinary ratio has zero denominator; infinity requires an explicit extended convention. This is sufficient, not necessary, and a failed bound proves no impossibility. Exact phase means below use their actual values as tight bounds under the frozen order-0/K law; they are not statements about prose.

Zero common returns force the reader-image union into the moved support; injective readers already require at least A sites. If the union is all N sites, no nonempty fixed corridor remains. For one fork with U_a=ST_a and at most m transpositions per T_a, Δ₁=T_a⁻¹T_b has support within the union of the two supports and moves at most 4m sites, so m≥ceil(A/4) is necessary to cover all readers. This is neither a general key bound nor a sufficient condition.

With 36 pairs and no censoring, E[S2]=144 o_[1,4]+144 o_[5,8]+864 o_[9,32], by linearity without pair independence. The ideal 00001111 late term alone forces S2≥144 only under the hypothetical all-36-pair application. Iid common transport is doubly stochastic; convergence to |Fix(Δ_K)|/N additionally requires irreducibility and aperiodicity. Neither that limit nor its expected value provides a finite 33–64 mixing bound.

## Census and checks

The isolated fork is exactly input pair (0,1) at time 0, followed by common input 0. Normalize any ordered injective readers to (0,1); the remaining coordinate transformations are S_(N−2). Conjugation preserves legality and all occupancy bits. For each U0 orbit, enumerate every legal U1 and weight by its U0 orbit size times N(N−1). The consumer reconstructs every U0 orbit and every U1 pattern row, checks the orbit partition and weighted totals, and verifies every exported witness through a separate direct physical-deck calculation. The compiled producer also checks the deck/transport identity for every representative/U1 pair. This is not a second full labelled physical census and does not cover other forks or sources.

| N | U0 orbits | representative/U1 pairs | weighted labelled pairs | zero-early, positive-late | 00001111 | nonempty of 256 patterns |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 14 | 4,032 | 2,488,320 | 119,520 | 0 | 95 |
| 7 | 28 | 67,200 | 241,920,000 | 17,529,120 | 0 | 178 |
| 8 | 52 | 1,123,200 | 26,127,360,000 | 2,458,149,120 | 1,209,600 | 254 |

All 256 cells for each N, including empty cells and one witness per nonempty cell, are in [PATTERNS.json](../results/conveyor_theorem_witness_independent_audit_20261030/PATTERNS.json). N<8 cannot have this exact pattern: the U0 orbit of the first reader has period at most N, so one of lags 4–7 repeats one of the zero positions 0–3. The supplied N8 witness, readers (0,4), U0=(1,2,3,4,5,6,7,0), U1=(2,3,4,1,5,6,7,0), has Δ₁=(1,2,3,0,4,5,6,7), fixed set {4,5,6,7}; the reader travels through 0,…,7. It is legal and gives 00001111. Normalization and canonicalization put it in the census at U0=(2,3,4,5,6,7,1,0), U1=(4,3,6,5,1,7,2,0).

A literal N4 enumeration agrees in all cells with the reduced 192-case enumeration. Pre-freeze controls covered legal N6–N8 examples, direct physical and inverse-location checks, transported fixed sets, nonuniform weights, rejection of repeated readers, exact source-word enumeration against phase recursion at K=1,4,8,9, positive and negative conveyors, and 24 menu legality checks. Rehashed missing-orbit, multiplicity and pattern mutations, phase/report mutations and a changed tree were rejected by the consumers. However, the pre-freeze action-order checks did not exercise the declared physical Q80 register, which is the consequential omission described below.

## Exact phase accounting

The exact first-eight curves separately integrate unequal and common returns, retaining each book's count vector and K histogram together, then equal weighting books within language and the two languages. The fractions and all book-specific curves are in the sealed ignored tree; the table rounds their balanced summaries. Here L is the exact late common contribution and e_d+e_s equals the early occupancy. The ratio sufficient test uses L≥1.5(e_d+e_s).

| Arm | e_d | e_s | L | early | late | L>early | ratio sufficient |
|---|---:|---:|---:|---:|---:|---|---|
| PN41 | 0.020877112 | 0.015627204 | 0.024565296 | 0.036504316 | 0.039200349 | no | no |
| JUG3 | 0.017633368 | 0.031903454 | 0.040204987 | 0.049536823 | 0.053330787 | no | no |
| BRAID | 0.022873312 | 0.009643300 | 0.018677522 | 0.032516612 | 0.032781387 | no | no |
| THROAT | 0.019041355 | 0.031295719 | 0.052616675 | 0.050337074 | 0.067630639 | yes | no |
| WARD40 | 0.019929903 | 0.007309955 | 0.016978696 | 0.027239858 | 0.030673926 | no | no |
| HUNT41 | 0.019420044 | 0.002929980 | 0.008403499 | 0.022350025 | 0.021349843 | no | no |
| CREASE | 0.015405665 | 0.034859240 | 0.050582336 | 0.050264905 | 0.063127033 | yes | no |
| COR30 | 0.026894929 | 0.005640961 | 0.029139725 | 0.032535890 | 0.047249863 | no | no |
| D41 | 0.020021530 | 0.002426346 | 0.007658604 | 0.022447876 | 0.021993208 | no | no |
| Q80 | 0.020338974 | 0.002448197 | 0.007799123 | 0.022787172 | 0.022492090 | no | no |
| ADD83 | 0.010711709 | 0.001370612 | 0.004022787 | 0.012082321 | 0.011104268 | no | no |
| AFF83 | 0.009705358 | 0.002289652 | 0.004973819 | 0.011995011 | 0.012054768 | no | no |

THROAT and CREASE satisfy the sufficient premise for a positive rise; no arm satisfies the 1.5 sufficient premise. Eight arms actually rise, including six for which L alone does not prove the rise; a positive rise below 1.5 is still a rise. The deterministic K=1 witness is not a prose forecast. All fractional first-eight totals for all 108 book/arm combinations, 864 values, exactly match the producer's pinned rational certificate; the maximum difference from the published floating predictions is 5.56×10⁻¹⁷. That comparison was performed after [SEAL.json](../results/conveyor_theorem_witness_independent_audit_20261030/SEAL.json), and relevant producer implementation was then inspected. The producer's physical-stage stop is unchanged.

## Failed control and diagnosis

The independent menu adapter represented D41/Q80 group updates by right multiplication on site indices, while a deck representing the declared register g→g u and emission g r requires left multiplication of sites by u. A concrete Q80 word makes the mistake observable: inputs (0,1) at time 0, (2,3) at time 1, then common reader 0 at time 2. The frozen adapter emits equal site labels (22,22), whereas the declared physical register emits (22,62). This is an error in this audit's adapter, not a demonstrated error in 504: its inspected implementation uses the required left action.

A clearly post-seal diagnostic with corrected left actions reproduced both unequal and common fractional curves exactly for every one of the 18 D41/Q80 book pairs. Thus the tabulated phase values and all 864 total-moment agreements survive this diagnostic, but aggregate equality does not excuse the individual-word failure. No frozen files were altered and no failed control was regraded. A new campaign would need an explicit physical register-word check before its freeze.

The full output trees were independently generated from empty directories and matched byte for byte, including census pattern tables and exact phase/theorem reports. Their manifests, freeze, seal, post-seal comparison, diagnostic and ignored artifacts are pinned in the task results. The proof snapshot sealed before comparison is [SEALED_PROOF.md](../results/conveyor_theorem_witness_independent_audit_20261030/SEALED_PROOF.md); the original seal names the then-current report path, whose sealed bytes are preserved in that snapshot. Reproduction and bulk hashes are in [REPRODUCE.md](../results/conveyor_theorem_witness_independent_audit_20261030/REPRODUCE.md) and [MANIFEST.json](../results/conveyor_theorem_witness_independent_audit_20261030/MANIFEST.json).
