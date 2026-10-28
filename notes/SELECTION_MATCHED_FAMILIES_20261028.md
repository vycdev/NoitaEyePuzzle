# Selection-matched families — October 28, 2026

**No readable Eye text appeared, and no Eye key or plaintext was fitted. No law is singled out.** The independent block-null diagnostics **PASS** on 16,384 retained samples from eight dispersed chains. The extra-count raw/corrected p-values are **0.0021361 / 0.0064083**; the selection-adjusted W1→E2 four-offset cluster gives **6.10314e-05 / 0.000183094**. “Certified” here means passing the frozen empirical mixing rule, not a proof of finite-time stationarity.

The requested complete two-prior comparison cannot be supplied under disjoint excerpt draws: the unchanged natural prior P1 has an exhaustive **upper bound of 38 cases**, versus 4,096 requested. All P1 p-values and classifications remain **unavailable**. P2 completed **45,056 main plants** (11 laws × 4,096), plus **18 power / 40 control cases**, with all **46,332,078 characters** exactly decrypted under supplied keys. Available power is **13/18**; own-law raw false rejection is **4/40 (10.0%)**. Another 18 power and 40 control cases are missing because P1 is impossible. The full validation **does not pass**, so all P2 compatible/disfavored labels below are descriptive. They do not exclude any law overall while P1 is unavailable.

## Freeze, clock and source failure

Owner/orchestrator Tier 1; recorded start **2026-10-28T19:42:56Z**, cap **14,400 measured awake seconds**, including delivery. The protocol was hashed at **2026-10-28T19:46:21.175989+00:00**, about **205 seconds** after start, before new statistics. SHA-256: `b72a92b2b9bbdb100a3ff6892c7900652533a0caddb7b22807178926c8c8eb29`. [Protocol](../results/selection_matched_families_20261028/PROTOCOL.json), [freeze receipt](../results/selection_matched_families_20261028/FREEZE.json), [monotonic clock](../results/selection_matched_families_20261028/CLOCK.jsonl). Python uses a persistent monotonic baseline; Node checks charge UTC conservatively on this owner-declared never-sleeping Mac. No power/event logs or settings were inspected. This report checkpoint charges 4556.4 seconds; delivery continues under the same cap.

The owner reported a transient model/network interruption after nine laws completed. The original controller session was unavailable on resumption; its last nonabelian output contained 1,281 complete rows. Those rows and their log were preserved, and the same frozen case IDs/seeds were replayed. The entire interrupted prefix matches the completed replay byte-for-byte. The final two cohorts were launched directly and awaited; no cases were substituted or added to the distributions. All interruption time remains charged to the original four-hour cap. The worker-stop cause was not independently diagnosed. [Interruption](../results/selection_matched_families_20261028/CONTROLLER_INTERRUPTION.json), [prefix/recovery verification](../results/selection_matched_families_20261028/CONTROLLER_RECOVERY.json).

Only the nine pinned books were read. P1 uses the unchanged natural-tree construction and `R.source(c,R.cells()[25],rng)`; it does not manufacture forks. Every P1 case needs three different naturally occurring 24-character-prefix occurrences with different next characters. Disjoint source excerpts cannot reuse those occurrence starts. Summing `floor(union of eligible at24 starts / 3)` over books therefore supplies a rigorous upper bound even before considering interval overlap or the other branches:

| Book | Language | Complete natural roots | Eligible at 24 starts | Disjoint-case upper bound |
| --- | --- | ---: | ---: | ---: |
| 1400 | en | 4 | 15 | 5 |
| 1342 | en | 4 | 13 | 4 |
| 5186 | en | 17 | 22 | 7 |
| 11940 | fi | 1 | 4 | 1 |
| 13691 | fi | 0 | 0 | 0 |
| 13920 | fi | 0 | 0 | 0 |
| 36190 | fi | 0 | 0 | 0 |
| 7000 | fi | 1 | 60 | 20 |
| 45046 | fi | 3 | 3 | 1 |

Total upper bound **38**, not an estimated acceptance rate. Three Finnish books have no complete natural tree at all. No larger corpus, reused P1 excerpt, manufactured P1 fork, altered source law or substitute P1 benchmark was introduced. [Source-capacity receipt](../results/selection_matched_families_20261028/SOURCE_CAPACITY.json).

The initial protocol also reserved **every hypothetical P1 support interval**, including its 700-character read horizon, before allocating P2. That executor-added restriction blocked P2 in three English books, although no P1 draw could be made. A dated, hashed [allocation clarification](../results/selection_matched_families_20261028/P2_ALLOCATION_CLARIFICATION.json) removed that unnecessary reservation **before any plant generation**. The original protocol and failing inventory are preserved unchanged. All actual P2 draws occupy distinct 200-character slots, shuffled without replacement within each of the same nine books; source cases are paired across laws and disjoint across main/power/control splits. This sampling-frame correction is disclosed, not described as an untouched full-campaign freeze. It changes neither P2's edited-source mechanism nor its books, tree, 12% substitutions, counts, endpoints, key laws or thresholds. The impossible P1 arm and incomplete validation already limit the entire family result to descriptive evidence.

P2 follows iteration 59: a 200-character natural window copied into nine variants, exact opening tree constructed before independent 12% substitutions beyond each opening and fork. This is a deliberately repetitive edited-source prior, not P1's naturally occurring opening-tree prior. Natural plaintext shown in supplied-key controls is known planted public text, never an Eye decryption candidate.

## Stage 1: independent block-preserving null

The new sampler does not import the iteration 59 sampler. It independently constructs an allowed bipartite graph: source-label → output-label edges must satisfy all nine per-message protected-count demands and opening/block boundary inequalities. There are 2,587 allowed edges. Identity and seven seeded maximum-weight legal matchings differ in at least 67/83 assignments. Each chain burns **65,536 proposals**, then retains **2,048 samples every 256 proposals**. Proposals are 15/16 output transpositions and 1/16 arbitrary-length source cycles. Every move is symmetric; alternating cycles connect all feasible perfect matchings, and self-loops make the chain aperiodic. Thus the ideal proposal kernel has uniform feasible-bijection stationary law. This is a stationary-target argument, not a mixing-time bound.

Conditional on each retained common block relabeling P, the sampler uniformly shuffles exact residual per-message multisets and rejects adjacent doubles. It verifies exact counts, all 36 opening relationships, no doubles and common-P consistency on every A–E position. The target first selects uniform legal P and then a uniform allowed residual **conditional on P**; it is not uniform over all final packets. No failed draw was replaced. [Design proof and starts](../results/selection_matched_families_20261028/NULL_DESIGN_AUDIT.json), [completion](../results/selection_matched_families_20261028/NULL_COMPLETION.json).

| Diagnostic | Rank split R-hat | Folded split R-hat | Bulk ESS | Tail ESS |
| --- | ---: | ---: | ---: | ---: |
| changed | 1.01086 | 1.00217 | 716.698 | 2153.31 |
| extra | 1.00036 | 1.00033 | 14351.1 | 15260.9 |

Pass requires maximum R-hat <1.05 and both ESS values ≥400 for **both** changed-position and extra counts, plus all samples within 75 minutes. Result: **PASS**. Sampling took 1114.406 seconds. These diagnostics cannot exclude every undetected slow mode. [Full diagnostics](../results/selection_matched_families_20261028/STAGE1_DIAGNOSTICS.json).

| Endpoint | Eye value | Null exceedances | Raw p | Bonferroni 3 p |
| --- | ---: | ---: | ---: | ---: |
| extra | 13 | 34 / 16,384 | 0.0021361 | 0.0064083 |
| extra5 | 3 | 15307 / 16,384 | 0.934269 | 1 |
| max_offsets | 4 | 0 / 16,384 | 6.10314e-05 | 0.000183094 |

Inclusive upper add-one tails use denominator 16,385. Zero exceedances give a Monte Carlo resolution floor, not a zero tail probability. The cluster test uses the **maximum over all message pairs**, not a retrospectively fixed W1/E2 pair. Its named observed offsets are −25,+5,+10,+40. The 13 extras and those offsets were historically known; these are retrospective conditional screens, not fresh independent cipher evidence. The earlier final 28-way extra-count value .0598108 remains a valid historical receipt under its old sampler/menu and is not regraded. This new three-endpoint test has its own predeclared multiplicity. [Summary and distribution hash](../results/selection_matched_families_20261028/NULL_SUMMARY.json).

Only **after independent production completed**, a separate audit loaded the historical sampler: 16 paired 4,096-proposal traces agree exactly on P, residual packet and endpoint counts; 1,024 mutated permutations agree between the allowed graph and direct protected-demand/boundary checks. The production chain includes the newly frozen cycle proposals; historical code supplied zero production draws. [Independent comparison](../results/selection_matched_families_20261028/INDEPENDENT_NULL_AUDIT.json).

## Stages 2–4: plants, validation and the single saved-value scoring

The unchanged iteration 58 detector and iteration 59 groupoid enumerator run on **every P2 plant**. Empty-passage packets remain zeros. All nine message lengths, exact opening tree, no doubles and supplied-key decryption pass in every main and validation packet. The pure-rotation control uses one common independent-bank 83-cycle with no letter-dependent perturbation; the nonabelian control is the unchanged `full_xgak` law. [Sealed distributions](../results/selection_matched_families_20261028/STAGE2_SEAL.json).

There are **eight endpoint families**, with the F3 vector counted as one. The primary statistic uses only passage and timed zero-offset closure counts: reference draws 0–511 provide inclusive two-sided marginal tails; the maximum negative-log tail is calibrated on independent draws 512–4095. Its raw p-value has denominator 3,585; correction remains **22** for 11 laws × 2 priors even though P1 is missing. Compatible means corrected primary p≥.05 under the named prior. The other endpoints are descriptive, without secondary rejection claims or feature deletion. All-nine Eye data and prior windows were already exposed historically; this is not a holdout experiment.

The full validation requires ≥24/36 own-law ranks strictly above the median of ten competing laws and ≤8/80 own-law raw p<.05 control rejections. Only the P2 halves are available: **13/18 power**, **4/40 raw false rejections**, **0/40 corrected rejections**. Missing cases are not counted as measured successes, failures or zero false positives. **Incomplete validation does not pass.** [Every power/control rank](../results/selection_matched_families_20261028/VALIDATION.json).

Stage 4 scores the saved Eye values once, after sealing and validation. **No raw Eye file is read, hashed or redetected.** The saved packet supports the block null; saved passages/statistics support scoring. The only new selected F3 computation uses the saved 18 maps, with one shift variable per detected map, and compares identically selected synthetic maps. Its observed vector is (1, 1, 0, 0.7032967032967034). It does not substitute the old fixed-A–E F3 values or fit a key. [Single-score receipt](../results/selection_matched_families_20261028/EYE_SCORES.json).

| Law | P1 | P2 descriptive label | Raw primary p | Corrected primary p | Eye / median passages | Eye / median closures |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| cycle83_swap1_100 | unavailable | compatible | 0.00529986 | 0.116597 | 18 / 1 | 69 / 0 |
| cycle83_anchor_site | unavailable | compatible | 0.00334728 | 0.0736402 | 18 / 1 | 69 / 0 |
| cycle83_cycle4_50 | unavailable | compatible | 0.00585774 | 0.12887 | 18 / 1 | 69 / 0 |
| cycle83_swap3_50 | unavailable | compatible | 0.0549512 | 1 | 18 / 5 | 69 / 1 |
| cycle83_swap2_50 | unavailable | compatible | 0.0128312 | 0.282287 | 18 / 1 | 69 / 0 |
| cycle83_cycle3_50 | unavailable | compatible | 0.00251046 | 0.0552301 | 18 / 0 | 69 / 0 |
| generic_anchor_site | unavailable | disfavored | 0.00195258 | 0.0429568 | 18 / 1 | 69 / 0 |
| generic_swap2_50 | unavailable | compatible | 0.0055788 | 0.122734 | 18 / 1 | 69 / 0 |
| generic_swap1_50 | unavailable | compatible | 0.0027894 | 0.0613668 | 18 / 0 | 69 / 0 |
| nonabelian_letter_permutations | unavailable | compatible | 0.0125523 | 0.276151 | 18 / 2 | 69 / 0 |
| pure_rotation | unavailable | disfavored | 0.00195258 | 0.0429568 | 18 / 0 | 69 / 0 |

P2 descriptive compatible: **cycle83_swap1_100, cycle83_anchor_site, cycle83_cycle4_50, cycle83_swap3_50, cycle83_swap2_50, cycle83_cycle3_50, generic_swap2_50, generic_swap1_50, nonabelian_letter_permutations**. P2 descriptive disfavored: **generic_anchor_site, pure_rotation**. An unavailable P1 prevents overall disfavor for every law; incomplete validation and the disclosed allocation correction prevent family-selection claims. **No law is singled out.** Timed closure is a positional identity; its abundance can be compared but each closure is not independent evidence.

The frozen reference statistic has finite resolution: observations beyond the 512 reference values can share the same marginal tail floor and tie in nonconformity. The large median gaps therefore matter descriptively even when the corrected test does not reject. No tail extrapolation, threshold change or secondary-endpoint reranking was introduced after observation.

Secondary table gives **plant medians**; full means, 2.5%/97.5% quantiles and inclusive ranks are in the single-score receipt. Observed values are extras 13, strength 5 extras 3, max offsets 4, off-overlap agreements 17, R4 count 119, and the selected F3 vector above. Map validity is forced by detector selection, so the F3 conflict coordinate is zero by construction.

| Law (P2) | Extras | Strength 5 extras | Max offsets | Off-overlap agreements | R4 | Selected F3 vector |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| cycle83_swap1_100 | 1 | 0 | 1 | 0 | 0 | [1.0, 1.0, 0.0, 0.0] |
| cycle83_anchor_site | 1 | 0 | 1 | 0 | 0 | [1.0, 1.0, 0.0, 0.0] |
| cycle83_cycle4_50 | 1 | 0 | 1 | 0 | 0 | [1.0, 1.0, 0.0, 0.0] |
| cycle83_swap3_50 | 5 | 1 | 1 | 0 | 12 | [1.0, 1.0, 0.0, 0.428571] |
| cycle83_swap2_50 | 1 | 0 | 1 | 0 | 0 | [1.0, 1.0, 0.0, 0.0] |
| cycle83_cycle3_50 | 0 | 0 | 0 | 0 | 0 | [0.0, 0.0, 0.0, 0.0] |
| generic_anchor_site | 1 | 0 | 1 | 0 | 0 | [1.0, 1.0, 0.0, 0.0] |
| generic_swap2_50 | 1 | 0 | 1 | 0 | 0 | [1.0, 1.0, 0.0, 0.0] |
| generic_swap1_50 | 0 | 0 | 0 | 0 | 0 | [0.0, 0.0, 0.0, 0.0] |
| nonabelian_letter_permutations | 2 | 0 | 1 | 0 | 0 | [0.326923, 0.75, 0.0, 0.0] |
| pure_rotation | 0 | 0 | 0 | 0 | 0 | [0.0, 0.0, 0.0, 0.0] |

## Stage 5: repetition and richest offset sets

| Compatible P2 law | Typical plants | Median aligned source agreement | Median longest exact source repeat | Richest pair has ≥4 offsets | Exact [-25,5,10,40] set | Most common richest sets (counts) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| cycle83_swap1_100 | 4096 | 0.774606 | 24 | 0 | 0 | [0] (2556); [] (1491); [24] (3) |
| cycle83_anchor_site | 4096 | 0.774606 | 24 | 0 | 0 | [0] (2572); [] (1471); [-10] (3) |
| cycle83_cycle4_50 | 4092 | 0.774606 | 24 | 0 | 0 | [0] (2514); [] (1552); [-36] (2) |
| cycle83_swap3_50 | 4096 | 0.774606 | 24 | 0 | 0 | [0] (3642); [] (420); [14] (2) |
| cycle83_swap2_50 | 4096 | 0.774606 | 24 | 0 | 0 | [0] (2546); [] (1508); [24] (2) |
| cycle83_cycle3_50 | 4096 | 0.774606 | 24 | 0 | 0 | [] (2743); [0] (1311); [-25] (3) |
| generic_swap2_50 | 4096 | 0.774606 | 24 | 0 | 0 | [0] (2528); [] (1529); [-12] (2) |
| generic_swap1_50 | 4096 | 0.774606 | 24 | 0 | 0 | [] (3759); [0] (275); [-37] (2) |
| nonabelian_letter_permutations | 4096 | 0.774606 | 24 | 0 | 0 | [0] (3225); [] (849); [-10] (2) |

No compatible P2 law contains a plant matching both primary counts exactly (18 passages and 69 closures); the typical-plant summaries above are not exact Eye-count matches.

A separate descriptive check of the frozen max-offset endpoint finds **1/45,056 main packets** with at least four distinct offsets. It is cycle4 trial 1063, Gutenberg 1342: richest pair (1,4), offsets [0,22,24,46], **40 passages /2,190 closures**, versus Eye 18/69. Its source agreement is82.185% and  longest exact cross-message repeat 28 characters. It is outside the frozen typical subset and does not reproduce the Eye offset set. This is a secondary diagnostic, without a new p-value, source choice or model ranking. [Outlier receipt](../results/selection_matched_families_20261028/SECONDARY_OFFSET_OUTLIER.json).

The Stage 5 “typical” subset is the frozen own-law corrected-primary-p≥.05 subset, not a recovered source or a claim of matching every Eye endpoint. The receipt separately records exact passage/closure matches and all richest-pair offset-set frequencies. P1 versus P2 repetition cannot be compared because P1 supplies no legal cohort. The aligned source equality and repeated-substring lengths describe the deliberately copied P2 source; they do not show such repetition is necessary for the Eyes. [Source/offset receipt](../results/selection_matched_families_20261028/STAGE5.json).

## Independent checks and delivery

An independent card-to-slot implementation replays **198 packets / 203,346 characters** against the production slot-to-card encoder. A separate full `83 + number_of_maps` modular linear system verifies **92 F3 cells**, maximum error 0.0; the positive common-rotation control has zero forced collisions and commuting maps. All **4,154 source cases** have disjoint 200-character excerpts and identical source draws across laws. [Audit](../results/selection_matched_families_20261028/INDEPENDENT_PLANT_AUDIT.json), [historical preservation](../results/selection_matched_families_20261028/PRESERVATION.json).

No recovery gate run/credit/change, Eye key/plaintext fit, language scoring, readable Eye candidate or Tier 2 promotion occurred. No private fixture/historical answer, scratch search, game/saves/login, download/install, contact/external research post, unrelated-process action, power/event log or persistent setting change occurred. No subagents. At most two single-worker Node computations ran concurrently, each V8 pool 1, with numerical-library threads 1 in Python; the controller waits for its own child and every helper is awaited on completion. All new temporary/cache/bulk storage stays under this task's ignored generated directory.

The ledger receives Tier 1 rows and a five-sentence non-specialist daily summary. The existing selection-matched research-map node is updated, preserving historical report links; AGENTS.md receives no Completed section. [Reproduction](../results/selection_matched_families_20261028/REPRODUCE.md), [generated manifests](../results/selection_matched_families_20261028/GENERATED_MANIFEST.json), [checks](../results/selection_matched_families_20261028/CHECKS.json). Publication and artifact checks are charged to the same cap.

NEXT: Test a synthetic repeated-phrase source prior that can produce four distinct offsets in one message pair, using the unchanged detector and fresh supplied-key laws.
