# Natural-source sensitivity of the fixed return mask — 29 October 2026

**Complete synthetic experiment. No readable Eye text was sought or recovered.** Natural-source variation strongly changes finite long-run counts, but the fixed first-mismatch mask remains unobserved in every cell and arm. Each of the 27 cell/arm endpoints is 0/32 groups; its two-sided exact 95% conditional binomial reference interval is [0, 0.108881]. This resolution does not exclude a rare physical mask rate. No Eye input, unknown-key fit, recovery-gate credit, mechanism selection, or paused source-law solver was used.

The frozen 3×3 source grid crosses 8/24/48 post-fork characters with 0/1/2 additional same-book 24-character pair/triple copy events. Thirty-two underlying book/base/key groups (16 EN, 16 FI) are reused across cells and arms. They yield 288 sources and 864 TB3/FA16/SR12 packets. All 887,328 characters independently decode and re-encrypt, both counters agree on 31,104 pairs, and a complete clean physical and table rebuild matches the closed files.

Start 2026-10-29 20:57:50 UTC; all UTC elapsed time is conservatively charged as awake against three hours. Stage clocks and checkpoints are in [CLOCK.jsonl](../results/natural_source_fixed_mask_sensitivity_20261029/CLOCK.jsonl). One serial numerical worker and pools one were used. The sandbox rejected `nice -n 10` with Operation not permitted while executing the command; the unavailable priority wrapper was removed, with no system-setting or other-process intervention.

## Frozen source law and preparation

The [source specification](../results/natural_source_fixed_mask_sensitivity_20261029/SOURCE_SPEC.md) fixes coordinates, RNG tags, substring selection, overwrite order, protection, selectors, endpoints and stopping rule. It uses the same nine pinned books and normalization, body lengths and opening tree as 271; the unedited underlying draw is its Q.source(trial, A), including inherited motif membership .6. EN book IDs are 1342/5186/1400; FI are 11940/13691/13920/36190/7000/45046. Actual book allocation is retained in [post-seal audit](../results/natural_source_fixed_mask_sensitivity_20261029/POSTSEAL_AUDIT.json). Each body protects 0..OPEN inclusive, OPEN=24/24/24/5/9/5/20/20/20.

At each tree split, one same-book substring is copied to every parent member beginning at fork+1, skipping protected sites; later splits overwrite earlier ones. The last 0/1/2 additional events are then applied in order, using a common sampled position for their pair or triple. Overlap is allowed and measured. Same RNG tags make substrings, coordinates, members and base/key draws nested across cells. This is a controlled natural-fragment splice law, not nine uninterrupted natural passages and not an inserted equality mask. The exact fork parents are [{"fork":2,"members":[0,1,2,3,4,5,6,7,8],"at":3},{"fork":5,"members":[3,4,5,6,7,8],"at":6},{"fork":9,"members":[4,6,7,8],"at":10},{"fork":20,"members":[6,7,8],"at":21},{"fork":24,"members":[0,1,2],"at":25}].

All fixture, pilot and main sources were checked before any ciphertext: legal lengths and openings, protected positions, assignment replay, intended/applied/censored/overwritten counts, final token survival and inherited-copy damage. Every nominal cell was feasible; there were zero source rejections, clipped positions or replacements. The source-only summaries and file pins are in [main feasibility](../results/natural_source_fixed_mask_sensitivity_20261029/MAIN_SOURCE_FEASIBILITY.json). No seed was searched or replaced. Main IDs were selected from 306100000 upward before outputs; pilot IDs are 306010000+, instruments 306000000+. [Selectors](../results/natural_source_fixed_mask_sensitivity_20261029/SELECTORS.json) and [main freeze](../results/natural_source_fixed_mask_sensitivity_20261029/MAIN_FREEZE.json) were sealed before main ciphertext.

The 55 original 271 closure pins match, including every observed external dependency, and were rechecked at delivery. The owned adapter calls unchanged TC109.makeKey(m=16, level=3, c=.015673386) and encoders.key/engine. History initialization, guard order, sentinel values and inherited key/chart salts remain unchanged; only source input, IDs and destination change. Every arm receives exactly the same source/base key within a cell, and complete arm keys match across all nine cells. See [pins](../results/natural_source_fixed_mask_sensitivity_20261029/PINS.json) and [adapter](../results/natural_source_fixed_mask_sensitivity_20261029/adapter.cjs).

Two preparation defects were corrected before the disjoint pilot: a manually copied Python opening-tree constant omitted one entry; later, the fixture report assumed absent arms/cells existed. The first stopped at source-only validation; the second stopped during instrument preparation before any pilot or main packets. Prior seals and fixture outputs are retained with correction receipts. The report now omits unpaired instrument comparisons while scientific packet validation still requires the full selected factorial. No source law, endpoint or scientific sample changed; the whole instrument suite and disjoint pilot then passed and were sealed anew. The initial source-only seal also precedes a JSON key-normalization fix for independently reconstructed histograms.

## Instrument controls and resolution

Both separately implemented counters agree on 4,094 exhaustive short binary strings and explicit absent fork, d=0/24, exact 25-position suffix, no return, insufficient suffix, lag-64 clipping and 13/17-run cases. The actual JSONL/export/report/interval/clean-reconstruction route detects 13/17 mask plants and broken variants, retains unchanged rows, and rejects valid-hash scientific corruption. Missing, duplicate and truncated packet controls reject. Altered ciphertext plants are **instrument fixtures**, not legal family draws.

The balanced four-group-per-cell pilot roundtripped all 108 packets / 110,916 characters and 3,888 pairs, with 37,563 guards, exact packet regeneration and clean reconstruction. Its complete controls/fixture/pilot timing was 6.345 seconds. The frozen twice-pilot forecast for main, complete clean validation, seed replay and controls was 228.429 seconds, plus the 1,200-second delivery reserve. [Pilot receipt](../results/natural_source_fixed_mask_sensitivity_20261029/PILOT.json) records all checks.

A deliberately altered target-pair instrument produced 0/32 versus 32/32 mask groups through the serialized report and clean reconstruction, with reference intervals [0,.108881] and [.891119,1]. Those 32 instruments reuse a base packet and isolate one target pair; they are not independent physical samples and demonstrate count/interval/report sensitivity only. Planned count resolution is 1/32=3.125 percentage points, or 1/16=6.25 points within language. This is not a power calculation for an unknown rare physical rate. No separate scientific null ensemble was added; TB3 is a paired mechanism comparator, not proof of a null distribution.

## Fixed endpoints and results

For each pair, d is its first absolute zero-based ciphertext mismatch. A positive opening is required. The primary mask tests d..d+24 once: 4 unequal / 4 equal / 4 unequal / 13 equal; equality after that final block is allowed. There is no sliding search and no maximal-last-block requirement. Long runs are maximal only within d+1..min(d+64,last available position). N4/N8 count runs at least 4/8; RF is equalities belonging to runs at least 2 divided by all return equalities.

Every cell/arm has 32 eligible and mask-eligible groups, 1,152 eligible and mask-eligible pairs, and 96 d=24 pairs. Each EN/FI stratum has 16 groups, 576 eligible pairs and 48 d=24 pairs. General and d=24 mask hits are zero for every arm, cell and language. Every pair has all 64 return opportunities; 60 positive long runs reach the lag-64 boundary and are right-censored there, with none clipped by message length. All group counts below have denominator 32; EN/FI counts have denominator 16.

| Cell | Arm | Any ≥13 /32 (95% reference CI) | EN / FI | Mask /32 | Max | N4 / N8 | RF |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L8Q0 | TB3 | 0 [0.0000, 0.1089] | 0 / 0 | 0 | 8 | 51 / 3 | 0.3578 |
| L8Q0 | FA16 | 4 [0.0351, 0.2899] | 0 / 4 | 0 | 27 | 21 / 7 | 0.2094 |
| L8Q0 | SR12 | 5 [0.0528, 0.3279] | 1 / 4 | 0 | 31 | 82 / 30 | 0.3379 |
| L8Q1 | TB3 | 0 [0.0000, 0.1089] | 0 / 0 | 0 | 8 | 49 / 3 | 0.3579 |
| L8Q1 | FA16 | 6 [0.0721, 0.3644] | 1 / 5 | 0 | 27 | 44 / 31 | 0.3633 |
| L8Q1 | SR12 | 15 [0.2909, 0.6526] | 6 / 9 | 0 | 31 | 99 / 53 | 0.4087 |
| L8Q2 | TB3 | 0 [0.0000, 0.1089] | 0 / 0 | 0 | 8 | 50 / 3 | 0.3563 |
| L8Q2 | FA16 | 12 [0.2110, 0.5631] | 4 / 8 | 0 | 27 | 60 / 45 | 0.4336 |
| L8Q2 | SR12 | 19 [0.4064, 0.7630] | 9 / 10 | 0 | 31 | 110 / 69 | 0.4483 |
| L24Q0 | TB3 | 0 [0.0000, 0.1089] | 0 / 0 | 0 | 10 | 135 / 4 | 0.4705 |
| L24Q0 | FA16 | 15 [0.2909, 0.6526] | 5 / 10 | 0 | 27 | 228 / 222 | 0.7090 |
| L24Q0 | SR12 | 32 [0.8911, 1.0000] | 16 / 16 | 0 | 30 | 265 / 237 | 0.6774 |
| L24Q1 | TB3 | 0 [0.0000, 0.1089] | 0 / 0 | 0 | 10 | 123 / 4 | 0.4631 |
| L24Q1 | FA16 | 16 [0.3189, 0.6811] | 5 / 11 | 0 | 27 | 220 / 203 | 0.7124 |
| L24Q1 | SR12 | 32 [0.8911, 1.0000] | 16 / 16 | 0 | 30 | 259 / 229 | 0.6754 |
| L24Q2 | TB3 | 0 [0.0000, 0.1089] | 0 / 0 | 0 | 10 | 117 / 4 | 0.4604 |
| L24Q2 | FA16 | 16 [0.3189, 0.6811] | 4 / 12 | 0 | 29 | 210 / 191 | 0.7092 |
| L24Q2 | SR12 | 31 [0.8378, 0.9992] | 16 / 15 | 0 | 33 | 258 / 219 | 0.6737 |
| L48Q0 | TB3 | 1 [0.0008, 0.1622] | 1 / 0 | 0 | 13 | 271 / 18 | 0.5654 |
| L48Q0 | FA16 | 32 [0.8911, 1.0000] | 16 / 16 | 0 | 48 | 224 / 224 | 0.9087 |
| L48Q0 | SR12 | 32 [0.8911, 1.0000] | 16 / 16 | 0 | 53 | 242 / 233 | 0.8510 |
| L48Q1 | TB3 | 1 [0.0008, 0.1622] | 1 / 0 | 0 | 13 | 229 / 17 | 0.5486 |
| L48Q1 | FA16 | 32 [0.8911, 1.0000] | 16 / 16 | 0 | 48 | 221 / 202 | 0.8879 |
| L48Q1 | SR12 | 32 [0.8911, 1.0000] | 16 / 16 | 0 | 52 | 250 / 229 | 0.8281 |
| L48Q2 | TB3 | 1 [0.0008, 0.1622] | 1 / 0 | 0 | 13 | 199 / 14 | 0.5329 |
| L48Q2 | FA16 | 32 [0.8911, 1.0000] | 16 / 16 | 0 | 48 | 215 / 189 | 0.8668 |
| L48Q2 | SR12 | 32 [0.8911, 1.0000] | 16 / 16 | 0 | 52 | 255 / 223 | 0.8059 |

All language-specific intervals, eligibility denominators, per-pair hits and maximal-run histograms are in [aggregate](../results/natural_source_fixed_mask_sensitivity_20261029/AGGREGATE.json) and [CSV](../results/natural_source_fixed_mask_sensitivity_20261029/TABLE.csv). The primary and d=24 group-event interval for 0/16 within either language is [0,.205907]. The balanced 0/32 interval is a conditional common-binomial reference, not proof that EN and FI share a success probability. Fixed books/strata, pairs within a group, arms, and reused source/key groups across cells are dependent. Do not combine the nine zero cells into 288 independent observations or count the 864 packets or 31,104 pairs as independent trials. No Eye probability, exclusion or p-value is inferred.

At quota zero, increasing nominal sharing from 8 to 48 changes FA16 from 4/32 to 32/32: 28 new-only, 0 old-only, 4 both, 0 neither. SR12 changes 5/32 to 32/32: 27 new-only, 0 old-only, 5 both, 0 neither. At L=8, increasing quota 0→2 gives FA16 8 new-only/0 old-only/4 both/20 neither; SR12 14/0/5/13. At L=24,Q=0, SR12 versus TB3 is 32 candidate-only/0 control-only/0 both/0 neither. These are descriptive extrema among all frozen contrasts, not selected inferential tests. Every arm pair and every cell pair, including EN/FI and all-zero masks, is retained in [discordance](../results/natural_source_fixed_mask_sensitivity_20261029/DISCORDANCE.json).

## Realized sharing and damage

| Cell | Mean realized fork prefix | Plaintext return equalities / opportunities | Fork assignments: intended / applied / overwritten | Damaged inherited copies /270 | Extra events / overwritten assignments |
| --- | --- | --- | --- | --- | --- |
| L8Q0 | 3.62 | 29218/73728 (39.63%) | 6400 / 2784 / 480 | 27/270 | 0 / 0 |
| L8Q1 | 3.51 | 27173/73728 (36.86%) | 6400 / 2784 / 514 | 64/270 | 32 / 0 |
| L8Q2 | 3.42 | 25716/73728 (34.88%) | 6400 / 2784 / 529 | 84/270 | 64 / 182 |
| L24Q0 | 10.02 | 23037/73728 (31.25%) | 19200 / 12320 / 5408 | 103/270 | 0 / 0 |
| L24Q1 | 8.97 | 21904/73728 (29.71%) | 19200 / 12320 / 5773 | 128/270 | 32 / 0 |
| L24Q2 | 8.13 | 20805/73728 (28.22%) | 19200 / 12320 / 5967 | 140/270 | 64 / 182 |
| L48Q0 | 19.62 | 21519/73728 (29.19%) | 38400 / 31520 / 17696 | 206/270 | 0 / 0 |
| L48Q1 | 15.43 | 20809/73728 (28.22%) | 38400 / 31520 / 18684 | 216/270 | 32 / 0 |
| L48Q2 | 12.26 | 20045/73728 (27.19%) | 38400 / 31520 / 19481 | 219/270 | 64 / 182 |

Realized prefixes average across all scheduled fork events, including protected and later-overwritten spans. At Q=0 they grow 3.62→10.02→19.62 characters, but overall plaintext return equality falls 39.63%→31.25%→29.19%. Additional events can share text within their selected members while destroying other inherited alignments; longer fork copies also displace the baseline motifs. Thus this grid changes the placement and geometry of sharing, not a single monotone global sharing dose. Protected assignments number 3,616 at L=8 and 6,880 at L=24/48 per cell; no length clipping occurs. [Source sharing](../results/natural_source_fixed_mask_sensitivity_20261029/SOURCE_SHARING.json) contains language splits, token survival and extra-event survival; closed source-damage records retain every group and fork. Intended copy quota must not be substituted for these realized measurements.

## Physical audit, clean replay and historical scope

Before aggregation, original packet, pair, source-damage, physical and witness files were closed and hashed in [closed seal](../results/natural_source_fixed_mask_sensitivity_20261029/CLOSED_SEAL.json). The independent inverse-location/scatter machine checks supplied-plaintext emission and ciphertext decoding, previous-output exclusion and every guard count, without importing the JS engine. This is an informed implementation of disclosed 299 definitions, copied into owned code, not a blinded conceptual rediscovery. Direct/stream counter implementations are separate algorithms. All 864 keys have noncommuting actions. Every original packet passes, then a clean owned directory repeats the entire physical replay and streaming pair construction with identical hashes. A separately written group/table reducer reconstructs the complete aggregate from closed records, matching all fields and intervals. First EN and FI source/key draws per cell regenerate exactly: 18 sources and 54 arm packets.

Every one of the 1,547 positive long runs (TB3/FA16/SR12 = 3/667/877), and every positive mask (none), was audited through plaintext, FIFO, previous output, guard operations and deck/chart traces. All 1,547 spans have identical paired plaintext throughout. FIFO/provisional charts agree at onset in FA16 667/667 and SR12 846/877; previous output and complete retained state agree at onset in 0/1,547. TB3 provisional decks agree in 0/3. The fixed (0,1) pair in the first EN and FI replicate of each cell/arm yields 54 preselected audits, of which 39 are negative for both endpoints; the others remain honestly classified positive. Finite agreement or equal FIFO does not establish permanent complete-state merger. [Validation](../results/natural_source_fixed_mask_sensitivity_20261029/VALIDATION.json) and ignored per-position traces retain scope.

The completed 285 baseline had TB3/FA16/SR12 any-13 counts 0/14/21 of 64, all masks zero, and 192 d=24 eligible pairs per arm. The new 32-group cells use a different controlled source law and fresh draws. Comparison is descriptive only; no old/new pooling occurs. The 299 corrected recount is informed historical confirmation, not fresh source variation. No RP16 or excluded concurrent/pending experiment was consumed here.

Bulk sources, keys, packets, pair/damage records and state traces are ignored under generated/. [Manifest](../results/natural_source_fixed_mask_sensitivity_20261029/GENERATED_MANIFEST.json) records SHA256/size and exact commands; [reproduction notes](../results/natural_source_fixed_mask_sensitivity_20261029/REPRODUCE.md) explain dependencies and clean reconstruction. No private fixture, historical Eye answer, Eye read/hash/fit, game data, login, download/install, outside contact/post, system/power settings or unrelated-process intervention occurred. Shared ledger/map/README/AGENTS/status files were not edited.

NEXT: On fresh synthetic groups, cross explicit sharing offsets and fork-relative start times while preserving inherited motif copies, to separate sharing geometry from overwritten-copy damage under the same frozen three mechanisms.
