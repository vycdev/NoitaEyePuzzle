# Step 2236 — rows for the ledger (lane 3, gathering only)

Two-sentence summary for `notes/IDEAS.md`: I read the published mixing-time results for card shuffles at
83 cards — Diaconis–Shahshahani 1981, Levin–Peres–Wilmer, Saloff-Coste's survey, Bayer–Diaconis 1992, the
random-to-random papers, and the 2019–2026 profile results of Teyssier, White, Jain–Sawhney,
Francis–Nestoridi, Shen and Berestycki–Şengül — and they put the cutoff at about 183 random transpositions,
367 top-to-random moves, 244 random-to-random moves or 9–10 riffle shuffles, with the exact total-variation
limit profile still at 0.33 at the 183rd swap and only 0.01 near the 333rd, while 3-cycle or k-cycle steps
move it to 122 or n log n/k. Nothing was decrypted, simulated or tested; the reading says the community's
"within about 5 swaps" prior describes a near-class deck (about 74 of 83 cards still fixed, parity bias
0.44), that the final report's "strongly mixing base" is a hundreds-of-moves claim, and that no published
reader model — not even identifying 27 letter types over 83 sites — brings the threshold near five moves. A later sitting added the shape behind that number: the total-variation limit profile is a Poisson distance
that stands at 0.33 at the cutoff, separation sits at 0.63 there, sharpness is a theorem with a necessary
condition and a published counterexample, and the published reader models either leave the threshold at 183
(fixed-multiplicity repeated types) or lower it to half of 83 times the log of the number of followed cards
(136.8 at 27 cards) but never below about 137. That sitting also corrected the fixed-point null for a
repeated-letter reader (the fully mixed count is centred near 3 of 81 sites, not 1) and replaced the
adjacent-transposition bracket by the sharp 1,542 steps at 83 cards.

## Tier 1 rows

| idea | one-line hypothesis | expected observation | test | result | one numerical line |
| --- | --- | --- | --- | --- | --- |
| 2236-1 | The 5-swap prior forces a support bound on every pair of letters' relative action | If all per-letter actions are within 5 transpositions of a common base, π_a π_b^{−1} moves at most 20 cards, so ≥63 of 83 labels must agree wherever the two bodies' decks coincide | Read-only screen on the 246 published aligned pairs, maximizing agreeing labels per letter pair | UNTESTED | radius-5 ball 2.303×10¹⁵ = 10^−109.2 of S₈₃; 20 moved cards ⇒ 63 agreeing |
| 2236-2 | A letter with k swaps has at least 83 − 2k fixed cards, so the alphabet moves at most 270 label-site incidences | Any candidate key shows ≤10 changed labels per letter and ≤270 changed incidences across 27 letters relative to the base | Pure combinatorics on any saved candidate key | UNTESTED | 27 letters × 10 = 270 incidences; 73 fixed cards per letter at k = 5 |
| 2236-3 | A 45-swap random base leaves a large fixed-point excess | With a fixed reader set, the ciphertext labels show an excess of "label = own index" of order 28/83 over uniform 1/83, strongest in the first block | One Eye statistic (fixed-point excess at the read sites) under a stated reader; not run here | UNTESTED | E[fixed] = 28.361 at k = 45, 73.585 at k = 5, 1.945 at k = 183; uniform 1 |
| 2236-4 | The parity ledger must contain both letter parities | Under one base and swap counts k_a, the relative sign of a, b is (−1)^{k_a+k_b}; the E1/W1 fork at positions 24/32 should split odd/even, and the journal's 12-even/7-odd partial perms must be reconciled | Reconcile the journal's parity count with a complete near-class key | UNTESTED; overlaps the journal's own parity entry (F2233-33) — only the reconciliation is new | half-bias 0.4426 at k = 5, 0.1668 at k = 45, 0.0058 at k = 183 |
| 2236-5 | "Strongly mixing" is only meaningful relative to the reader | Coarse features mix at log₂ n + c instead of 3/2 log₂ n + c, and a single card at ½ log₂ n, so a 27-site reader can look uniform while the deck is far from uniform | Analytic: state which reader set makes any mixing claim falsifiable | UNTESTED | riffle 9.56 vs single-card 6.36 vs coarse-feature 6.36 vs ½ log₂ n = 3.18 at n = 83 |
| 2236-6 | The near-class family is not excluded by an information count | The radius-5 ball is ~51 bits per letter, so 27 letters give ≤ ~1,380 bits, enough to contain keys consistent with the record's ~767 effective bits | Compare the near-class parameter count with the ciphertext-only budget | UNTESTED | log₂ 2.303×10¹⁵ = 51.03; 27 × 51.03 = 1,377.8 bits |
| 2236-7 | TV-to-uniform cannot rank a 5-swap base above a 45-swap base | Both are at TV 0.9999 from uniform and about 1 from each other, so a rank claim by TV alone over-claims; if 45 is a step count, the aligned pairs should show about 28/83 fixed-card excess | Read-only arithmetic on Bell's marginal against the 246 published alignments; no Eye statistic beyond the claimed fixed-point excess | UNTESTED | TV(5) = 1.0000, TV(45) = 0.9999, TV(183) = 0.3298; E[fixed] = 28.4 at k = 45 |
| 2236-8 | A near-class deck at the cutoff still has a worst-case outlier | At TV 0.33 the separation is 0.63, so one specific deck is ~1.6× more likely than uniform; the most disagreeing aligned pair should sit in the far tail of the 246-pair disagreement distribution | Read-only: count disagreeing labels per aligned pair and compare to the profile's separation at the stated k | UNTESTED | separation 0.632 at k = 183.4, 0.1 at k ≈ 370, 0.01 at ≈ 565 |
| 2236-9 | A repeated-letter reader's fully-mixed fixed-point count is Poisson(Σa²/n) ≥ Poisson(1), not Poisson(1) | A candidate key's fixed-site excess must exceed about Σa²/n (order 3 at 27 types × 3 copies over 81 sites) to be distinguishable from a mixed repeated-letter deck; an excess of 1–3 is the null | Arithmetic on Stark's Lemma 1 mean, then re-read the existing bank | UNTESTED | λ = 27·9/81 = 3.0; distinct-card case λ = 1 |
| 2236-10 | A "strongly mixing base" claim is unfalsifiable unless the reader is named | The same deck can be called mixed or not by three published readers: full deck 183.4, 27 followed cards 136.8, 27 repeated types 183.4 | Analytic: write the reader into the claim before any test | UNTESTED | ½·83·log 27 = 136.8 versus ½·83·log 83 = 183.4 |
| 2236-11 | A per-letter step that touches few cards must pay between ½ and 1 times n log n | A "swap-to-top plus a few hidden swaps" letter step sits near 300–367 mixing steps at 83 cards, not near 183 | Analytic, from the k-star interpolation [(2n−(k+1))/(2(n−1))]·n log n | UNTESTED | 366.8 (k=1), 357.8 (k=5), 308.6 (k=27) at n = 83 |
