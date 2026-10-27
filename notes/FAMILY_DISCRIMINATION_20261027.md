# Family discrimination — October 27, 2026

**Single-83-cycle sparse models form the leading compatible group; the previous generic half-active one-swap winner no longer passes the more tail-sensitive check.** The leading rank-calibrated laws are all-active one-swap (p=.385965), fixed reader-anchored one-swap (p=.346979), and half-active four-cycle (p=.321637). Nineteen of 41 sampled laws pass the declared joint, component and original-group checks. These are conditional predictive diagnostics, not posterior model probabilities or a recovered cipher.

**Recommended recovery target: the fixed reader-anchored single-83-cycle model.** It passes every specified check, belongs to the leading group, and has 136 English / 142 Finnish slot-valued key entries after gauge fixing, versus 163/172 for the leading unrestricted all-active one-swap law. Its feedback structure also supplies a different, concrete recovery constraint. No unknown Eye key was fitted, no Eye input file was read or hashed, and no recovery gate was attempted.

## Scope, source and freeze

Owner/orchestrator-directed Tier 1 side run on `side/familyfit`, dedicated `familyfit` worktree. Conservative UTC start **2026-10-27 19:28:00**, cap **12,600 measured awake elapsed seconds including closeout**. Kernel QueryUnbiasedInterruptTime records elapsed awake time, including shared-load waiting, rather than summed process CPU time. Four task workers; numerical library threads 1; secondary Node V8 worker pool 1. Own wake requests reset on exit. Checkpoints: [clock journal](../results/family_discrimination_20261027/CLOCK.jsonl).

The original declaration and source freeze precede all plants: [scope](../results/family_discrimination_20261027/SCOPE.json), [protocol](../results/family_discrimination_20261027/PROTOCOL.json), [freeze](../results/family_discrimination_20261027/FREEZE.json). All three requested reports were read. All nine messages and target features were already exposed; there is no held-out Eye message or new independent cipher SIGNAL.

The frozen source is `R.source`, cell 25: all-template character edits at nominal .12 opportunities, the same nine c1 lengths 98/102/117/101/136/123/118/119/113 and exact 36-pair opening tree. Reset the same initial deck before c1; c0 is omitted. The later cycle-view public Gutenberg 1400 English / 11940 Finnish corpus objects are read by exact path from the main checkout. These are the books used for the newest observations' plant prior; the first hybrid report used earlier books, so historical .749106 is not a paired numerical baseline here. No additional books, downloads or installation were used. The new original-distance winner is still generic one-swap half-active, at .704716; aggregate distance alone is insufficient.

Languages alternate, equally within each split. Every family gets the same source draw at a given index and an independent supplied key. Source generation never consults an Eye mask or ciphertext score. The public corpus pair provides only **four English and one Finnish complete natural opening roots**. Conclusions are about this finite key/source mixture, not all English/Finnish texts, other genealogies, or every key in a broad algebraic family.

## Family menu and two added mechanisms

Twenty-four near-class laws cross generic legal S / a uniform legal single 83-cycle with 1/2/3 disjoint swaps, oriented 3/4-cycles or cuts, each independently half-active or all-active by letter. Half-active means independent Bernoulli(.5), not an exact half-sized activity set. All perturbations are fixed per letter over all nine bodies. Preserve emit-before-update, distinct read slots, the historical legal-base prior `S(R) intersect R = empty`, and per-letter legal perturbation rejection. This is a restricted key prior, not every possible legal factorization.

The thirteen implemented baselines are pure 1/2/3/5-class shuffles, constrained full letter-specific XGAK, in-faro, cuts-and-swaps, recency broad/far/pools, finite gap/local and seeded deck. Historical exclusions are preserved; approximate comparison scores do not revive fixed-rank move-to-front.

Two new mechanisms, each with generic and single 83 bases, are:

* **Fixed reader-anchored swap (`anchor_site`)**: emit card c at read r_a, apply S, then swap its new slot Q(r_a) with a fixed destination z_a outside R, excluding Q(r_a). Here Q=inverse(S). Thus every emitted card is deliberately disturbed and ends at its letter's destination. This is a constrained all-active near-class one-swap law, with `T_a = swap(Q(r_a),z_a)`. It retains fixed right actions and sparse inter-message discrepancies, while destroying the unperturbed same-reader cycle-return premise immediately after an emission.
* **Output-card-dependent destination (`anchor_card`)**: the destination z_c is indexed by the emitted ciphertext card instead; choose it outside R union Q(R). This also moves only two sites and universally prevents doubles, but makes the action depend on the current deck/output. It was expected to interrupt the clean clock while possibly retaining sparse rejoins. The actual simulations reject that expectation: its original distances7.7744/8.2967 and rank joint p=.005848/.001949 fail the full checks. Small support per update does not ensure sparse discrepancies across related messages when outputs choose different updates.

The fixed-site addition succeeds conditionally for both S priors; the output-card-dependent addition does not. Neither was selected by an Eye key fit.

## Frozen checks and the disclosed aggregation correction

Retain the unchanged original532-column, 14-group clipped-z-squared distance with fresh 128-packet training. Keep the frozen 18 isomorph-offset and 14 burst features (564 columns), all six full masks, prior HMM loss, nearest-eight training-mask distance, position-binned order-three mask loss, and the 32-column map/commutation audit. Seven old component scores feed the joint check. No feature or source definition changes.

Before plants, freeze these additional scalar checks:

1. **M, cycle maximum:** exact historical maximum studentized excess over L=2..83, each counting unordered equal-label pairs at L and2L, within and across bodies. Opening cutoffs are 24/24/24/5/9/5/20/20/20, with both endpoints included only at or beyond their cutoff. Each plant gets 255 exact-uniform Euler suffix surrogates, using the unchanged Wilson last-exit-tree sampler and symmetric observed-plus-null moments. Eye M=2.99587797559; historical corrected p=.175537109375 stays unchanged. The reported direction is P(plant M <= Eye M), and corrected-p/detection sensitivities remain in the first-cohort CSV.
2. **D, adjacent-column ratio:** cross-body coincidence rate at absolute offset1 divided by the opportunity-weighted pooled rate at offsets2..40. Eye D=.8196837160096755. Report P(plant D >= Eye D).
3. **Z83, single-lag excess:** lag83 repeat count standardized by the same exact Euler moments. Eye Z83=2.99587797559, count26; its previously exposed secondary raw p=.004150390625 and conservative 21-carrier quotient p=.0299072265625 are not new discoveries. Report P(plant Z83 >= Eye Z83). This is a raw packet statistic; the 26 pairs are not26 independent trials.

M and Z83 are dependent, and Z83<=M identically. For the eyes they are equal. Consequently the simultaneous directional box `M<=Eye M AND Z83>=Eye Z83` has essentially zero probability under continuous simulated scores: it forces exact equality at the boundary. The first CSV's `all_three_directional` field is only descriptive and is **never** treated as a joint p-value. No marginal probabilities are multiplied.

**The original aggregation is preserved, with an explicit secondary correction.** Its ten-component maximum used absolute standardized deviations for the three new scalars. After inspecting first-cohort marginal counts, before the full ranking, I identified a power problem: a weak cycle maximum can be in a very rare lower tail yet look ordinary relative to a skewed distribution's long upper tail. The original rule actually passes generic half-active one-swap at joint p=.200000 despite only 1/768 untrained plants having M as small as the eyes. This is low sensitivity of the chosen statistic, not a false claim that its calibration failed.

The [rank protocol](../results/family_discrimination_20261027/RANK_PROTOCOL.json) and [second source freeze](../results/family_discrimination_20261027/RANK_FREEZE.json) disclose that inspection and precede every second-cohort plant. They keep all 41 laws, every generator, source, feature and target value unchanged. Use 896 untrained first-cohort packets as a fixed rank reference: upper tails for the seven old scores, two-sided empirical tails for M/D/Z83. Take the maximum negative log rank, then calibrate on 512 wholly fresh packets per family and audit on another 512. Individual component and original-group diagnostics use all1,024 new packets. The maximum's calibration retains within-packet dependence. This fresh simulation validates predictive calibration, not an unseen Eye claim or an unconditional discovery.

Operational survival requires rank joint p>.05, ten-component Bonferroni p>.05 and the unchanged14-group Bonferroni p>.05. Some survivors have weak individual tails; survival means absence of a declared joint/veto rejection, not high probability of intention. Borderline p-values are not hard family boundaries. The original and secondary results are both retained in the table.

## Full ranking and fractions

All fractions below use the **1,024 second-cohort plants**,512 per language, without selecting a source/key by output. Higher joint p means more compatible under this diagnostic, not a likelihood or posterior ordering. Original distance and original joint p come from the first declaration. Source/seed details and every component are in [original results](../results/family_discrimination_20261027/FAMILY_RANKING.csv), [rank results](../results/family_discrimination_20261027/RANK_FAMILY_RANKING.csv), [components](../results/family_discrimination_20261027/RANK_COMPONENTS.json), and [language-specific fractions with Wilson95 intervals](../results/family_discrimination_20261027/RANK_DIRECTIONAL_INTERVALS.csv).

| Family | Old distance | Original joint p | Rank joint p | Weak cycle maximum | High adjacency D | Lag83 excess | Pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| cycle83_swap1_100 | 1.1217 | 0.5117 | 0.3860 | 143/1024 (13.96%) | 613/1024 (59.86%) | 86/1024 (8.40%) | yes |
| cycle83_anchor_site | 1.0814 | 0.3662 | 0.3470 | 138/1024 (13.48%) | 539/1024 (52.64%) | 74/1024 (7.23%) | yes |
| cycle83_cycle4_50 | 1.0324 | 0.7221 | 0.3216 | 166/1024 (16.21%) | 577/1024 (56.35%) | 167/1024 (16.31%) | yes |
| cycle83_swap3_50 | 1.2786 | 0.3403 | 0.3138 | 364/1024 (35.55%) | 756/1024 (73.83%) | 42/1024 (4.10%) | yes |
| cycle83_swap2_50 | 1.0276 | 0.5766 | 0.3099 | 164/1024 (16.02%) | 586/1024 (57.23%) | 172/1024 (16.80%) | yes |
| cycle83_cycle3_50 | 0.9748 | 0.5662 | 0.3080 | 81/1024 (7.91%) | 452/1024 (44.14%) | 341/1024 (33.30%) | yes |
| generic_cycle3_50 | 0.7246 | 0.0987 | 0.1910 | 21/1024 (2.05%) | 285/1024 (27.83%) | 19/1024 (1.86%) | yes |
| generic_swap2_50 | 0.8008 | 0.0987 | 0.1871 | 69/1024 (6.74%) | 421/1024 (41.11%) | 16/1024 (1.56%) | yes |
| generic_cycle4_50 | 0.7579 | 0.1325 | 0.1696 | 87/1024 (8.50%) | 465/1024 (45.41%) | 11/1024 (1.07%) | yes |
| generic_anchor_site | 0.8625 | 0.0909 | 0.1637 | 123/1024 (12.01%) | 514/1024 (50.20%) | 10/1024 (0.98%) | yes |
| cycle83_swap1_50 | 0.8770 | 0.2831 | 0.1520 | 7/1024 (0.68%) | 194/1024 (18.95%) | 707/1024 (69.04%) | yes |
| generic_swap1_100 | 0.8142 | 0.1299 | 0.1481 | 65/1024 (6.35%) | 448/1024 (43.75%) | 18/1024 (1.76%) | yes |
| cycle83_cycle3_100 | 1.3663 | 0.1377 | 0.1209 | 369/1024 (36.04%) | 800/1024 (78.12%) | 16/1024 (1.56%) | yes |
| generic_swap3_50 | 0.9534 | 0.1117 | 0.1170 | 208/1024 (20.31%) | 669/1024 (65.33%) | 1/1024 (0.10%) | yes |
| cycle83_cycle4_100 | 1.7161 | 0.1195 | 0.1150 | 495/1024 (48.34%) | 893/1024 (87.21%) | 6/1024 (0.59%) | yes |
| cycle83_swap2_100 | 1.6353 | 0.1169 | 0.1053 | 484/1024 (47.27%) | 861/1024 (84.08%) | 14/1024 (1.37%) | yes |
| generic_cycle3_100 | 1.0616 | 0.1403 | 0.0760 | 236/1024 (23.05%) | 695/1024 (67.87%) | 5/1024 (0.49%) | yes |
| generic_swap2_100 | 1.3897 | 0.0987 | 0.0604 | 371/1024 (36.23%) | 835/1024 (81.54%) | 4/1024 (0.39%) | yes |
| generic_cycle4_100 | 1.2539 | 0.0779 | 0.0526 | 400/1024 (39.06%) | 810/1024 (79.10%) | 5/1024 (0.49%) | yes |
| generic_swap3_100 | 2.1075 | 0.0597 | 0.0448 | 570/1024 (55.66%) | 902/1024 (88.09%) | 3/1024 (0.29%) | no |
| recency_broad | 3.4878 | 0.0312 | 0.0429 | 48/1024 (4.69%) | 1019/1024 (99.51%) | 6/1024 (0.59%) | no |
| generic_swap1_50 | 0.7047 | 0.2000 | 0.0273 | 2/1024 (0.20%) | 123/1024 (12.01%) | 36/1024 (3.52%) | no |
| cycle83_swap3_100 | 2.2653 | 0.0779 | 0.0273 | 637/1024 (62.21%) | 905/1024 (88.38%) | 7/1024 (0.68%) | no |
| shared_1 | 1.5742 | 0.0026 | 0.0156 | 0/1024 (0.00%) | 0/1024 (0.00%) | 80/1024 (7.81%) | no |
| generic_cut_100 | 7.5304 | 0.0026 | 0.0117 | 867/1024 (84.67%) | 963/1024 (94.04%) | 1/1024 (0.10%) | no |
| shared_3 | 5.4762 | 0.0026 | 0.0097 | 850/1024 (83.01%) | 956/1024 (93.36%) | 0/1024 (0.00%) | no |
| seeded_deck | 7.1608 | 0.0026 | 0.0097 | 834/1024 (81.45%) | 957/1024 (93.46%) | 2/1024 (0.20%) | no |
| cuts_swaps | 7.3008 | 0.0026 | 0.0097 | 845/1024 (82.52%) | 973/1024 (95.02%) | 2/1024 (0.20%) | no |
| recency_far | 22.3826 | 0.0026 | 0.0097 | 6/1024 (0.59%) | 1024/1024 (100.00%) | 41/1024 (4.00%) | no |
| full_xgak | 7.3078 | 0.0026 | 0.0078 | 855/1024 (83.50%) | 966/1024 (94.34%) | 2/1024 (0.20%) | no |
| finite_gap | 7.4752 | 0.0026 | 0.0078 | 823/1024 (80.37%) | 941/1024 (91.89%) | 6/1024 (0.59%) | no |
| finite_local | 9.1135 | 0.0026 | 0.0078 | 3/1024 (0.29%) | 948/1024 (92.58%) | 0/1024 (0.00%) | no |
| generic_cut_50 | 6.3323 | 0.0026 | 0.0058 | 839/1024 (81.93%) | 977/1024 (95.41%) | 8/1024 (0.78%) | no |
| shared_5 | 7.1201 | 0.0026 | 0.0058 | 856/1024 (83.59%) | 960/1024 (93.75%) | 5/1024 (0.49%) | no |
| in_faro | 7.3907 | 0.0026 | 0.0058 | 849/1024 (82.91%) | 954/1024 (93.16%) | 5/1024 (0.49%) | no |
| generic_anchor_card | 7.7744 | 0.0026 | 0.0058 | 438/1024 (42.77%) | 583/1024 (56.93%) | 5/1024 (0.49%) | no |
| recency_pools | 9.4977 | 0.0026 | 0.0058 | 0/1024 (0.00%) | 1011/1024 (98.73%) | 2/1024 (0.20%) | no |
| cycle83_cut_50 | 6.5710 | 0.0026 | 0.0039 | 857/1024 (83.69%) | 971/1024 (94.82%) | 6/1024 (0.59%) | no |
| shared_2 | 4.2058 | 0.0052 | 0.0019 | 816/1024 (79.69%) | 964/1024 (94.14%) | 4/1024 (0.39%) | no |
| cycle83_cut_100 | 7.6226 | 0.0026 | 0.0019 | 835/1024 (81.54%) | 968/1024 (94.53%) | 2/1024 (0.20%) | no |
| cycle83_anchor_card | 8.2967 | 0.0026 | 0.0019 | 529/1024 (51.66%) | 582/1024 (56.84%) | 34/1024 (3.32%) | no |

The leading six are all single 83-cycle sparse laws; exact perturbation type is not securely identified. Their order changes with the disclosed aggregation method: the original score led with half-active four-cycles, whereas rank calibration leads with all-active one-swap. The new top three p-values .386/.347/.322 are close; none is a model probability.

The original generic half-active one-swap law has only **2/1,024=.1953%** second-cohort cycle maxima as weak as the eyes, joint p=.027290 and component-corrected p=.039024, so it fails the secondary diagnostic rule. This challenges that exact law, not every generic-S near-class model. Several stronger/all-active generic variants survive. Generic all-active four-cycle (p=.052632) and two-swap (.060429) are borderline. Generic half-active three-swap survives the joint check despite only 1/1,024 Z83 exceedances; its component-corrected p=.068293 is also borderline, illustrating why unadjusted marginal tails and combined checks must both remain visible.

Nine of the ten ordinary single 83-cycle sparse variants survive; all-active three-swap fails. The fixed reader-anchored subclass also survives. For generic S, surviving ordinary sparse variants are all-active one-swap; half/all-active two-swap; half-active three-swap; half/all-active three- and four-cycles, plus fixed reader-anchored one-swap. Cuts, pure class shuffles, XGAK, in-faro, recency, finite-memory, seeded-deck and both output-card-dependent destination laws fail at least one declared check. Pure legal one-class has the stronger exact adjacent-column contradiction D=0 under this framing; the target has 64 adjacent cross-body coincidences.

## Recommended solver target and unknown parameters

**Target `cycle83_anchor_site`: a single 83-cycle with an all-active fixed reader-anchored swap.** It is second in the rank ordering, has old distance 1.081394, joint p=.346979, component-corrected p=.946341 and original-group-corrected p=.860488. The fresh three directional fractions are **138/1024=13.48%, 539/1024=52.64%, 74/1024=7.23%**. Their Wilson95 intervals are 11.52–15.71%, 49.57–55.68%, 5.80–8.98%. English/Finnish fractions respectively are 8.40/18.55% for M, 48.83/56.45% for D, 9.38/5.08% for Z83. These remain conditional on the limited book/root pool.

Absorb the initial deck by slot conjugation and fix the cycle coordinate of label 0 to 0. With alphabet size A=27 EN or 30 FI, the unknown key consists of:

* 82 remaining cycle-coordinate entries forming a bijection;
* A distinct read coordinates;
* A destination coordinates z_a, outside the read bank and unequal to Q(r_a).

There is no activity mask and no free second endpoint: it is Q(r_a). This is **82+2A=136/142 constrained slot-valued entries**. Destination sites need not be distinct. The legal named tuple space has log2 size **710.039007 EN / 736.040800 FI**. The leading unrestricted all-active one-swap model needs 163/172 coordinate entries and 870.411973/916.622107 named-tuple bits. These are parameter counts after the 83! slot gauge, not identifiable original keys, plaintext alternatives, or measured search complexity; further equivalent factorizations/text-specific ambiguities may remain. [Counts](../results/family_discrimination_20261027/PARAMETER_COUNTS.json), [general sparse counts](../results/family_discrimination_20261027/NEAR_CLASS_PARAMETER_COUNTS.json), [finite exhaustive audit](../results/family_discrimination_20261027/PARAMETER_COUNT_AUDIT.json).

**First recovery idea:** use two banks, the read sites r_a and post-emission destinations z_a. If the same card is emitted for known letters a then b at gap g, and no intervening auxiliary swap touches it, then `Q^(g-1)(z_a)=r_b`, or `x(r_b)-x(z_a)=g-1 mod83`. This replaces the old same-read cycle-multiple premise. First test robust bipartite modular constraints on fresh synthetic plants with plaintext and read sites supplied, then enforce globally fixed per-letter destinations and exact physical replay to explain disturbed paths. Do not assign independent repairs to repeated occurrences. If that prerequisite works, add letter naming and unknown-text recovery. No projected text or coverage-only fit counts as exact recovery.

## Validation, limits and closeout

The two cohorts total **83,968 supplied-key nine-message plants /86,235,136 encoded characters**, plus 82 separate preflight packets. There are **21,411,840 conditional Euler surrogate packets**; these are not independent source texts or additional recovery cases. Full-size controls and sampled main/fresh oracles independently use card-to-slot updates versus slot-to-card production. Across the preflight and both cohorts, **246 packets / 146,616 feature cells** replay within 7.372e-14; each family also checks all generated no-doubles and exact opening geometry. Two later 82-packet count replays independently match native lag83 counts and D within 5.0e-14. Three sets of 58,020 key-shape/legality checks pass. Original native max/p/Z83 outputs match the untouched historical executable on the same synthetic input and Euler stream. [Controls](../results/family_discrimination_20261027/CONTROLS.json), [first audit](../results/family_discrimination_20261027/AUDIT_main.json), [second audit](../results/family_discrimination_20261027/AUDIT_rank.json).

The fresh joint self-audit rejects 934/20,992=4.45% at nominal .05 across the 41 models. Rates range 10/512–44/512; the rejected output-card-dependent 83 model has the 8.59% high end. For the leading one-swap and recommended reader-anchored models, the rates are 19/512=3.71% and 20/512=3.91%. This is finite Monte Carlo validation with rank ties and limited reference size, not a guarantee of exact nominal coverage for every family. Family estimates are coupled by shared source draws. Additional priors, untested source laws and unrelated families remain open.

No actual Eye plaintext/key fit, readable Eye output, recovery credit or Tier 2 promotion occurred. The owner exact-plaintext gate is unchanged: at least 3/4 exact fresh planted plaintexts under frozen settings, with matched nulls lacking readable outputs, before an actual Eye run. This study supplies zero gate credit. All historical inputs/receipts and shared AGENTS/README/IDEAS/research-map files are preserved. All writes, binaries, temp/cache and bulk outputs stay inside this worktree; no private fixture, historical answers, game/saves/login/download/install/contact/external research post, unrelated-process intervention, settings or power/event-log access occurred.

The owner assigned ledger/map integration to the orchestrator, so the 41 Tier 1 rows and two-sentence summary are in [pending rows](pending/familyfit_IDEAS_ROWS.md); no shared map builder is run. The existing read-only research-map suite passes 11 tests. Exact commands, software, environment and byte manifests are in [reproduction](../results/family_discrimination_20261027/REPRODUCE.md), [generated manifest](../results/family_discrimination_20261027/GENERATED_MANIFEST.json), [preservation](../results/family_discrimination_20261027/PRESERVATION.json), and the final closeout receipt. Commit/push is confined to side/familyfit.

**NEXT:** Test two-bank repeat-gap recovery for fresh reader-anchored 83-cycle plants with plaintext and read sites supplied; require exact physical replay. This is a recommendation requiring new owner/orchestrator direction, not work started here. The suppression counter remains retired.
