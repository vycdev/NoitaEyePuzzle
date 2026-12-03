# W005 — Check the monic binomial block invariant (Codex worker, GPT-6.2 Sol, 2026-12-03T08:11:41Z–2026-12-03T08:18:38Z UTC)

## Result

The census retained 1,600 genuine binomials and 20 monomials from the queue's 3,320 parameter pairs. Every retained map and all eight product plants passed the block test.

All four trimmed Eye arrows mix class-preserving and class-swapping pairs. Passage 17 also sends rank 0 to rank 62.

Each contradiction rules out that passage as a genuine transport by the proposed moves in the fixed sorted chart. The copy premise and the cipher family under other charts remain unresolved.

## Test as fixed before running

Protocol recorded at 2026-12-03T08:13:13Z, before opening the Eye input or running the census. The queue names passages 8, 10, 14 and 17 from the diagnostic survivors in [Copy cores](../COPY_CORES_20261105.md). Use canonical forward `values[1:]` from `data/derived/messages.json`, with body cell 0 at glyph 66. Rank the complete nine-body inventory by increasing canonical trigram value, giving ranks 0–82 in one shared chart. Use only these four zero-based, half-open slices and their indicated directions.

| Passage | Source | Target |
|---:|---|---|
| 8 | E4[71:97] | W4[74:100] |
| 10 | E4[60:85] | E5[61:86] |
| 14 | W4[71:96] | E5[69:94] |
| 17 | W4[37:62] | E5[36:61] |

Take the aligned pairs as a partial bijection, check that equality agrees in both directions, and count each distinct source label once. For each arrow independently, require that zero occur on both or neither side of every observed pair, and that the ratios of target to source quadratic signs on nonzero pairs be constant. A ratio of +1 preserves the classes and −1 swaps them. A zero mismatch or one pair of each sign provides a falsifying witness. Each arrow may choose its own sign. The joint result is the conjunction of all four passes.

For `x ≠ 0`, Euler's criterion gives `x^41 = χ(x)` in F83. On each quadratic class, the map `f(x)=x^n(x^41+a)` is a constant multiple of `x^n`, so its nonzero image has constant quadratic sign on that class. If `f` is a permutation, it fixes zero and the two 41-element classes go to distinct classes of the same size. This property is closed under composition and inversion, hence applies to transport words using the declared chart. This is a necessary condition on products. [F2243-4](../gather/GATHER_2243.md#information) · [Masuda and Zieve](https://arxiv.org/abs/0707.1108)

Census all 3,320 pairs `n = 1…40`, `a = 0…82` in increasing `n` then `a`, including `a=0`. Keep complete images with 83 distinct values. Require 1,600 distinct maps and 40 per exponent, and cross-check membership by the two output-class signs using Euler's criterion. Confirm the ledger's 42 fixed points for `(n,a)=(1,2)`. Check the block predicate on every retained map using the explicit set of 41 nonzero squares. Check it on eight full-field products of lengths 2, 2, 3, 3, 4, 4, 5, 5. Draw factor indices with replacement using Python's `random.Random(20261203005).randrange(1600)` in plant order and compose in draw order. Check each restriction to the four Eye supports as a positive control. Report single-move membership of complete calibration maps by exact table equality.

Pre-Eye census corrections finished at 2026-12-03T08:16:25Z. The first two runs stopped at count assertions before generating plants or opening the Eye input. The 1,600 count is for `a≠0`. The queue's range includes `a=0`, which gives the monomial `x^(n+41)` and adds one permutation for each even `n`, since `gcd(n+41,82)=1` there. An independent direct-power census confirmed 1,600 nonzero-coefficient maps and 20 zero-coefficient maps, with the latter at `n=2,4,…,40`. Apply the same retention rule to all pairs, check 41 per even exponent and 40 per odd exponent, and draw plant factors with `randrange(1620)` from the full retained menu. The Eye predicate, supports, seed and null decision rule are unchanged.

Continue the same RNG stream with 199 null replicates. In each replicate, in passage order 8, 10, 14, 17, draw a fresh uniform permutation with `rng.sample(range(83), 83)` and restrict it to that passage's observed distinct source labels. This gives 796 restricted arrows. Keep the four marginal pass counts descriptive. Compare the observed conjunction to the null conjunction with the add-one upper tail. Also compute exact marginal pass probabilities for the same fixed supports under uniform permutation by counting injective assignments into the two 41-element classes, with the forced zero assignment if present. The controls condition on source supports and preserve partial bijectivity. The independent null draws do not model cross-passage dependence or the procedure that selected the copy windows.

Any arrow failing the necessary condition gives NOTHING for the four-arrow interpretation, and refutes the declared-chart reading of that specific passage conditional on its being genuine transport. Four passes give SIGNAL only if the joint add-one tail is at most .05, otherwise UNCLEAR. A survivor retains the block condition. Failed calibration or replay gives UNCLEAR. The finite menu is one chart, four fixed arrows, two permitted signs per arrow, and one primary conjunction. No chart fitting, Eye single-move search, plaintext scoring or recovery run.

The targeted checks in `notes/IDEAS.md` and `data/research-map.json` found the I2247-6 count and an unrun move-menu proposal, with no completed test of this invariant against these arrows. Marathon 98 tested different affine and projective phase encoders. Step 1071's missed whole-window validation makes these passages diagnostic candidates and kept its own downstream refutations conditional. W005 uses that limitation directly and tests only the consequence of a genuine arrow. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [Marathon 98](../MARATHON98_20261107.md) · [Copy cores](../COPY_CORES_20261105.md)

## What was run

Run `python3 -B scripts/work/W005/monic_blocks.py` from the repository root. The completed run started at 2026-12-03T08:16:41Z and took 3.027 seconds on one process using Python 3.9.6 and its standard library. The script replayed all nine panels' trigrams from the physical JSON rows with `scripts/corpus.py` and then used the numeric `values` in the same file. The frame contained 1,027 body cells. The resulting sorted chart assigned every value 0–82 to the identical rank. The input SHA-256, eight factor sequences, all Eye pairs and the null pass vectors are recorded in the 47,278-byte receipt. [Script](../../scripts/work/W005/monic_blocks.py) · [Receipt](../../results/work/W005/monic_blocks.json)

A separate direct-power replay reproduced the count of 1,620 admitted functions and verified all eight product images and their single-move membership, the quadratic signs of the 94 recorded Eye pairs, and the 796 support-matched controls. The replay took 1.420 seconds and used the saved pairs for the Eye check.

## Results

The census found 820 preserving maps and 800 swapping maps, each fixing zero. The known map `x^42+2x` fixed 42 points. All eight product maps passed, four preserving and four swapping, and all 32 product restrictions passed. Full single-move membership was 1,620/1,620 for the admitted primitive maps, 0/8 for the products, and 0/796 for the uniform permutations. Membership played no role in the Eye arrow decisions.

| Passage | Aligned cells | Distinct pairs | Preserve | Swap | Zero mismatch | Eye pass | Null passes | Exact null pass chance |
|---:|---:|---:|---:|---:|---:|:---:|---:|---:|
| 8 | 26 | 23 | 15 | 8 | 0 | No | 0/199 | 1.65 × 10⁻⁷ |
| 10 | 25 | 24 | 15 | 9 | 0 | No | 0/199 | 9.73 × 10⁻⁸ |
| 14 | 25 | 24 | 12 | 12 | 0 | No | 0/199 | 8.79 × 10⁻⁸ |
| 17 | 25 | 23 | 11 | 11 | 1 | No | 0/199 | 6.71 × 10⁻⁹ |

No passage contained a `0 → 0` pair. The four-way conjunction failed for the Eyes and passed in 0/199 null replicates. The observed binary score was 0, so its add-one upper tail is 1. The exact pass probabilities refer to the fixed-support uniform-permutation controls.

| Passage | First preserving pair | First swapping pair |
|---:|---|---|
| 8 | E4[71] → W4[74], ranks 22 → 43 | E4[74] → W4[77], ranks 75 → 53 |
| 10 | E4[61] → E5[62], ranks 68 → 30 | E4[60] → E5[61], ranks 47 → 7 |
| 14 | W4[71] → E5[69], ranks 5 → 6 | W4[72] → E5[70], ranks 37 → 60 |
| 17 | W4[38] → E5[37], ranks 81 → 48 | W4[37] → E5[36], ranks 74 → 49 |

Passage 17 also has W4[42] → E5[41], ranks 0 → 62. The saved witness pairs were checked by both square-set lookup and Euler's criterion. The screen produced no plaintext.

## Limits

The contradiction in each passage requires that its aligned glyphs represent a single transport map given by a product of the proposed moves and their inverses under the sorted chart. In the earlier trim validation, only 5/12 plants avoided every false whole window against the required 10/12. Whether these specific passages are actual plaintext copies with the requisite entering context is UNKNOWN. Other charts and encoders whose transport depends on position or context remain open. No fitted recovery or plaintext trial was run, so there is no recovery-gate credit.

## Next

- On fresh synthetic repeats, vary entering state and check when true copied text yields one fixed transport across a trimmed window under this monic move family. Estimated cost 30–45 minutes.

WORK_SUMMARY id=W005 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
