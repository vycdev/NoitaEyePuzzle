# Eye facts: constraints on letter-dependent card moves

Lane 3 cumulative notebook, begun by step 1247 on 2026-11-10. Coordinates are
zero-based in the 1,027-character, header-removed framing. A “core” certifies
an observed partial bijection under a stated extraction rule; it does **not**
certify equal hidden text. Move constraints below are conditional on the
specified core really being an equal-text passage. No key is fitted here.

**Current answer:** in the common-reset A27 model, the 83 observed glyphs
require total generator rank at least 56 and at least one full letter move
touching four cards. This conclusion does not assume any plaintext copies.
The repeats presently give conditional constraints, not a recovered simple rule.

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

The final prose controls start with openly reused public English *Great
Expectations* (PG1400), projected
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
Secondary and unadjusted outliers are labelled descriptive. The final controls
are under `results/eyefacts_1247_20261110/prose/`. The earlier root receipts use
Kalevala verse and are retained only as a source-mismatch diagnostic. An early
discovery adapter used 419 ties; its receipts/rows are preserved under ignored
`generated/ef1247/prose/legacy419/`, with hashes in `DISCOVERY_MASK_REPAIR.json`.
Final regenerated sources assert exactly 378 S3 or 404 discovery equalities.
The first `release1231` sensitivity removes point observations only;
`RELEASED_RUNS.json` separately splits maximal runs and gives each a fresh map.

## Fresh admitted facts — step 1247

20. **A27 common-reset right actions need total generator rank at least 56; some full move must touch at least four cards.** Let `ind(U)=83−number_of_cycles(U)`, including fixed points. The generator cycles have a spanning forest with at most `sum ind(U_a)` edges. Every emitted card lies in an orbit meeting one of the 27 fixed readers, so `83 ≤ 27 + sum ind(U_a)`. Support at most three gives rank at most two per move, hence at most 81 reachable cards, a contradiction. This is source-free within the stated family, with no copy premise. Control: 3,678 exhaustive tiny reader/move configurations, 270 native random keys; C0 reaches 83/83 cards in 30/30 keys, support-two keys reach 37–48 and support-three keys 53–68. The matched prose emission ranges are recorded separately. [Rank proof and controls](../results/eyefacts_1247_20261110/prose/REACHABLE_CARD_RANK.json).
21. **Strict cores 8, 10 and 14 cannot all be literal hidden-text copies.** At the shared aligned states, map10 gives `26→54`, map8 gives `26→21`, and map14 gives `21→73`; therefore two paths force glyphs 54 and 73 to occupy one site in body 8/state72. This three-edge certificate holds under every legal move table and glyph naming. Both selections have 30 lifted row collisions. Control: exact-copy C0 has colliding charts in 0/50 packets per selection; with two random hidden-letter edits, 11/50 per selection collide. This excludes the conjunction of copy assertions, not the cipher family. [Certificate and controls](../results/eyefacts_1247_20261110/prose/COPY_CHART_CLOSURE.json).
22. **The old two-cell release does not repair the expanded discovery source.** Dropping clauses 10/11, releasing incoming ties at (7,97)/(8,95), splitting into fresh maximal runs, then trimming leaves S3 with 11 maps/184 arrows and zero necessary chart collisions, but discovery with 15 maps/256 arrows and 73 collisions. S3 survival is only a necessary check, not a complete legal key. Control: 50 exact-copy C0 packets per selection all survive; two-edit collision central95 is [0,0] for S3 and [0,42] for discovery. [Fresh-run sensitivity](../results/eyefacts_1247_20261110/prose/RELEASED_RUNS.json).
23. **If the coherent S3 fresh-run copy hypothesis is true, one invariant card orbit has at least 78 glyphs, total generator rank is at least 77, and its maps cannot all be powers of one permutation.** Its arrow union has a 78-card component and 8/11 failed supported commuting squares. Consequently a fixed 41+42 split and powers of one common 83-cycle are conditionally impossible. Control: matched C0 component central95 is [74,81] without edits and [71,82] with two edits; noiseless cyclic/split pilot maps obey their exact group constraints. The condition remains unproved; the sampled affine/involution families are not excluded. [Run evidence](../results/eyefacts_1247_20261110/prose/RELEASED_RUNS.json), [synthetic map audit](../results/eyefacts_1247_20261110/prose/CORE_VALIDITY_AUDIT.json).
24. **A genuine primary map must complete its observed open paths, including a six-arrow chain, so that named prefix-difference product has a cycle of length at least seven and order at least seven.** Neither primary selection requires any nontrivial closed cycle; the closed-cycle order divisor is only one. Thus these data provide no affine cycle-type refutation. Control: full per-map C0 chain/cycle ranges are in the main comparison; the exact independent-uniform-map benchmark has only 3.36% S3 / 2.59% discovery power to see an affine-forbidden cycle. About 176–204 independent 23–24-arrow maps, or four 65-arrow maps (81.8% benchmark power), are needed. These are planning domains, not a claim of independent Eye windows. [Shapes](../results/eyefacts_1247_20261110/prose/EYE_MAPS.json), [exact power benchmark](../results/eyefacts_1247_20261110/prose/CYCLE_POWER_PLAN.json).

## Controlled measurements and limits

The final prose pilot has 360 packets (10 per kind/selection/edit-rate), and
the main comparison has 800 C0 packets (200 per selection/edit-rate).
There are **5 nominal central95 outliers among 70 powered primary comparisons;
none survives Holm correction** (smallest adjusted p=1). For example, the S3
largest component is 69 versus two-edit C0 [22,66] (two-sided empirical p=.01990),
and triangle support is49 versus exact-copy C0 [36,48] (p=.01990). The histogram
chi-square is155.4469 versus [85.2970,152.2142] (p=.05970). These are descriptive
contrasts with one manufactured English source prior, not universal cipher laws
or new cipher SIGNAL. See [every comparison](../results/eyefacts_1247_20261110/prose/EYE_COMPARISON.json).

Exact deletion of zero/one/two observed repeat-evidence cells can reduce the
largest strict S3 component 69→63→39, and discovery 35→18→15. The conflict-drop
shorter-core sensitivity is less fragile: S3 78→76→74, discovery75→74→72.
These are evidence deletions, not a model of changed hidden letters; hidden
changes can affect many later arrows. [Exhaustive sensitivity](../results/eyefacts_1247_20261110/CELL_DELETION_SENSITIVITY.json).

Unequal closed-cycle lengths and affine-forbidden cycles are unpowered throughout
the primary pilot; nontrivial-cycle/order evidence is sparse and edit-sensitive.
The per-metric planning estimates, undefined denominators and zero-effect cases
are retained in the power receipts. No robust involution-generator separator is
established: their products need not be involutions. Fixed points versus a true
intervening word gap cannot be tested from these cross-body clock offsets;
that requires genuine same-body repeats or independent relative-prefix evidence.

## Constraints for the solver lanes

- For A27, impose `sum ind(U_a) >= 56`; forbid all full moves having support<=3. With A30 the corresponding rank bound is53 and this argument excludes only support<=2. If all full moves are even, support<=4 also gives rank<=2, so some full move must touch at least5 cards. This does not constrain small perturbations `T_a` after a common rotation to have the same support as `U_a`.
- Introduce copy-premise flags and impose `not(copy8 and copy10 and copy14)` for the strict cores. Do not impose all original18 copies. Store S3 and discovery flags separately.
- A literal copy's map is a partial permutation extending the exact observed arrows. Its closed cycles must appear in the relevant word product; its open paths must embed in completed cycles. Use `D_p W_pq D_p^-1` only within one body; across bodies use `D0 P_j P_i^-1 D0^-1`.
- If choosing the coherent S3 fresh-run hypothesis, require an orbit containing its78 connected glyphs and rank>=77; forbid a 41+42 invariant split and common cyclic-power moves for that hypothesis. Do not apply those exclusions after silently changing the copy premise.
- Reject the expanded discovery hypothesis even after the old two releases unless additional copy assertions/letters are relaxed; its73 row collisions are an explicit obstruction. Zero closure collisions alone never certify a complete model key.
- Impose no blanket affine or involution exclusion. Carry the full per-map shapes and the conditional product order>=7; the present closed-cycle information does not identify a simple rule.
