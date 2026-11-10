# Eye facts: constraints on letter-dependent card moves

Lane 3 cumulative notebook, begun by step 1247 on 2026-11-10. Coordinates are
zero-based in the 1,027-character, header-removed framing. A “core” certifies
an observed partial bijection under a stated extraction rule; it does **not**
certify equal hidden text. Move constraints below are conditional on the
specified core really being an equal-text passage. No key is fitted here.

## Existing record, collected before the new Eye measurements

1. **There are 83 observed glyphs in nine bodies of lengths 98, 102, 117, 101, 136, 123, 118, 119, 113.** Source: step 1071, [COPY_CORES](COPY_CORES_20261105.md); step 1058, [NONABELIAN](NONABELIAN_20261105.md). Control: missing for this inventory claim; 83 is an observed range, not a proof of the hidden deck size.
2. **There are no adjacent equal output glyphs.** Source: steps 1058/1071, the same notes. Control: their supplied-key no-double encoders enforce zero; an unrestricted random-move comparison is added in step 1247. This property alone does not identify an update rule.
3. **The output histogram is near-flat, and bodies have shared opening branches.** Source: [CLEANROOM](CLEANROOM_20261110.md), [COMMUTE](COMMUTE_20261107.md); source contract has 109 opening equalities. Control: old source-matched controls impose the opening tree; a fresh numerical histogram comparison is pending. “Near-flat” is descriptive until its statistic and control are stated.
4. **Equal source words under common right actions preserve one fixed glyph relabelling (fact 198).** Source: step 198, [ISOMORPH_PRESERVATION_THEORY](ISOMORPH_PRESERVATION_THEORY_20261029.md), restated exactly by step 1224 [RELABELJOIN](RELABELJOIN_20261109.md). Control: 9/9 mechanisms, 8,166 conditional length predictions and 295,776 physically replayed characters in the historical comparison; a new random-key algebra check follows. This is a theorem with an equal-word premise, not its converse.
5. **After unequal letters, relative site state obeys Delta' = U_a^-1 Delta U_b (fact 490); a glyph return is a reader equality, not complete state equality.** Source: steps 490/1224, [RELABELJOIN](RELABELJOIN_20261109.md), [ISOMORPH_PRESERVATION_THEORY](ISOMORPH_PRESERVATION_THEORY_20261029.md). Control: historical finite physical checks; matched random-cipher rate control missing. The equation itself is an identity.
6. **Core751's historical detector reports 18 nonliteral windows, with at least three repeated-label ties and length at least 24 under its declared filters.** Source: steps 751/1065, [REDTEAM_INVARIANT](REDTEAM_INVARIANT_20261105.md), `scripts/m61_core751.cpp`. Control: step 1065's eight histogram-matched no-copy packets yield one false window in 1/8 packets; these are a small conditional sample, not a plaintext-copy certificate.
7. **The S3 contract pins 18 windows and 378 independent equalities: 109 opening, 17 mask, 252 copy.** Source: step 1225, `results/coreskel3_1225_20261109/SKELETON1225.json` at `02816852c`; exact independent replay in step 1242 [CLEANROOM](CLEANROOM_20261110.md). Control: contract replay is exact; random-cipher comparison missing. These are proposed source equalities, not established plaintext.
8. **The independent 1242 selection is a separate 25-window, 404-tie hypothesis (109 + 32 + 263), retaining 14 S3 windows and adding eleven.** Source: [CLEANROOM](CLEANROOM_20261110.md), `SKELETON_DIFF1242.json`. Control: length/information threshold calibrated on 20 no-copy suffix shuffles, giving 20 selected null windows in total. Selection is not independent of the Eye geometry.
9. **Same-offset geometric merging reduces 18 windows to 12; coordinate closures reduce 69 to seven (four triangles, three four-cycles).** Source: steps 767–770, [FLOOR_MULTIPLICITY](FLOOR_MULTIPLICITY_20261031.md), confirmed by step 1058 [NONABELIAN](NONABELIAN_20261105.md). Control: historical K0/R_6_3 synthetic cohorts; geometry alone does not give twelve valid merged permutations.
10. **The raw closure multiplicity is 69/7 = 9.8571, so 62 counted closures arise from window multiplicity.** Source: steps 767–770, [FLOOR_MULTIPLICITY](FLOOR_MULTIPLICITY_20261031.md). Control: K0_W2 median multiplicity 3.125 and R_6_3_W2 4.2857 in that conditional source census. Its overhang discriminator failed (AUC .393/.548); no hidden edit count follows.
11. **Historical full maps contain 119/173 extras-dependent noncommuting squares, or 128/182 including all pairs.** Source: steps 751/1057/1058, [NONABELIAN](NONABELIAN_20261105.md), `scripts/tp1057_commute.py`. Control: four conjugated-translation map controls give zero failed squares, but this comparison assumes every input arrow is a genuine copy arrow.
12. **The historical triangle floor is at least 25 supported agreements with zero conflicts under its selected overlap convention.** Source: steps 751/767–770, [FLOOR_MULTIPLICITY](FLOOR_MULTIPLICITY_20261031.md), [MARATHON61](MARATHON61_20261102.md). Control: historical supplied-key synthetic families show differing floor rates; an exact-coordinate general random-move control was missing. Agreements sharing windows are not independent observations.
13. **A common additive Z/83 relabelling chart must have commuting maps; a genuine failed square forbids it under every glyph naming.** Source: 1054 successor checked in step 1057, [NONABELIAN](NONABELIAN_20261105.md). Control: conjugated translation controls give zero failures. The full-window counts do not give an unconditional additive-family refutation.
14. **Full-window noncommutation is inflated by uncertified arrows: step 1164 has only 2/2 failed trimmed-core squares.** Source: [COMMUTE](COMMUTE_20261107.md). Control: all sixteen commuting packets had false full-window noncommutation; their 288 known true copy maps had zero. Trimmed failures ranged 0–24 in commuting controls; the pilot failed and the Eye denominator was below ten. The historical broad exclusion is not retained.
15. **Each genuine repeated passage carries its own entrance scramble; sharing a body alone does not equate two scrambles.** Source: step 1222 [MARATHON109](MARATHON109_20261109.md), exact derivation in step 1224 [RELABELJOIN](RELABELJOIN_20261109.md). Control: 3,000 replay-cache plants / 54,000 paired windows passed the per-passage law; the stronger all-copy closure still rejects the Eye and all eight matched parents.
16. **All eighteen literal S3 copy assertions conflict with the right-action family: overlapping clauses 10/11 demand both 38→8 and 62→8 in the same map.** Source: step 1224 [RELABELJOIN](RELABELJOIN_20261109.md). Control: 200 fresh EN/FI plants have zero law violations across 106,600 copy-state and 10,000 segment checks; Eye and eight parents each have 133 violating closure cycles. This refutes that joint source premise, not the family generally.
17. **A weaker 16-window source proposal drops clauses 10/11 and releases incoming ties at (7,97), (8,95).** Source: step 1231 [TKNEAR2](TKNEAR2_20261109.md), step 1234 [TCKEY](TCKEY_20261109.md). Control: supplied-key physical controls pass 4,108/4,108 characters; unknown-key pilots remain unpowered. It is a satisfiable synthetic source construction, not proof that exactly two Eye letters changed or that a complete Eye key exists.
18. **The historical full arrow union has components 81+1+1 (isolated 28,35), but contains inconsistent overlapping maps.** Source: steps 1058/1065, [NONABELIAN](NONABELIAN_20261105.md), [REDTEAM_INVARIANT](REDTEAM_INVARIANT_20261105.md). Control: missing exact-coordinate random-family comparison. Orbit conclusions need genuine retained arrows and the common-reset premise.
19. **The old core certification rule is margin four, minimum remaining length 24, deterministic longest consistent overlap representative; its whole-window reliability failed.** Source: step 1071 [COPY_CORES](COPY_CORES_20261105.md), `CERTRULE1071.json`. Control: 17/6,053 false positions but only 5/12 plants free of false whole windows (required 10/12). It provides a reproducible conservative sensitivity selection, not a logical plaintext certificate.

## Exact invariant and fresh measurements

Write composition as `FG = F o G`. The common reset deck `D0` maps sites to
glyphs. A letter `a` emits `D(r_a)` and updates `D <- D U_a`. If the source
prefix at cell `(i,p)` has product `P_i,p`, its entrance deck is
`D_i,p = D0 P_i,p`. Two equal words beginning at entrances `D,E` emit arrows
of the same map `M = E D^-1`, because the common right prefix `W` cancels:
`E W (D W)^-1 = E D^-1`.

For **same-body** entrances `p<q`, `M = D_p W_pq D_p^-1`, with
`W_pq = U_a[p] ... U_a[q-1]`. For **different bodies** under a common reset,
`M = D0 P_j,q P_i,p^-1 D0^-1`. Thus its cycle type is that of a prefix
product times an inverse prefix product, **not** generally the product of
`abs(q-p)` moves. With independent entrance decks even this cross-body
product statement is unavailable. For two adjacent unequal letters,
`Delta=D^-1 E` evolves as `U_a^-1 Delta U_b`. None of these equations asserts
that an observed isomorphism is a true equal-word occurrence.

Step 1247's fresh [algebra check](../results/eyefacts_1247_20261110/ALGEBRA_CHECK.json)
passes **30/30 random-key texts, 60 planted repeat windows, 1,930 extracted
arrows**, and **11,400 independent inverse-location emission checks**, with
zero arrow, conjugacy-cycle-type or unequal-letter recurrence mismatches.
The check covers both same-body and cross-body products. Historical conditional
claims above are not promoted by being collected here.

The prospective experiment uses the fixed 18 S3 and 25 discovery coordinates;
it does not rerun either finder. Primary cores use the unchanged 1071 margin
four/minimum 24/longest-overlap rule. Secondary sensitivities use minimum 16,
margin six, dropping all conflicting overlap representatives, the 1231 releases,
and raw windows for comparison. Within-window ambiguous arrows are all dropped,
never overwritten. Algorithmic cores remain conditional source hypotheses.

Each control starts with openly reused public English Kalevala text, projected
to its selection's copy/opening/mask equality classes. A paired sensitivity
adds either zero or two independently located different-letter target edits
per 1,027 cells. Two is a nominal anchor from 1231, **not an estimated Eye
edit rate**. C0 uses 27 independent uniform permutations of all 83 sites,
a common random deck, and fixed injective readers `3a`. C1 uses support
2/3/5/10, powers of an 83-cycle, affine maps, a 41+42 split, or uniform
involutions. These controls are not conditioned on no doubles or flatness.
Small support here refers to the **entire** `U_a`; sparse perturbations after
a global rotation, such as TCKEY's TC2 actions, are a different hypothesis.

The ten-packet-per-kind power pilot retains a measurement with at least eight
defined values per arm, orientation-free AUC at least .8 and two-sided
Mann–Whitney p at most .05 against some C1 kind. It is an instrument pilot,
not a confirmatory discovery. Main controls use 200 new C0 keys per selection
and edit rate. Empirical central 95% intervals use inverse-CDF order statistics;
ties count conservatively in two-sided empirical p values. Holm correction
covers all powered primary metrics across both selections and both edit rates.
Secondary and unadjusted outliers are labelled descriptive.

## Constraints for the solver lanes

Use the copy hypothesis as an explicit optional premise. Never impose all eighteen
literal S3 windows together under the letter-only right-action law. Keep S3 and
the independent 1242 selection separate; neither observed glyph isomorphism nor
an algorithmically consistent core proves a plaintext equality.
