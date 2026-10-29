# Prospective AC3/DC3 atlas replication — step 258

**The fresh synthetic census is complete.** In 32 paired groups, AC3 and DC3 had lower E8 than TB3 on average, while their median b, C6 and S2 were substantially lower. The census contains 16 English and 16 Finnish groups, all nine pinned books, and 192 packets including naming controls. No Eye input, fitting or readable Eye plaintext was involved; the public-language texts are known synthetic inputs. The owner recovery gate receives no credit.

This is a prospective descriptive replication of unchanged arms, not a promotion test, a claim of equivalence, a universal tradeoff, a family weight or key bits. The results and historical implementations were exposed before this work; this is informed reuse, not blinding. Step 225's incomplete pre-census injection gate remains a historical defect and its post-census audit cannot repair that chronology.

## Design and chronological gates

The independently written [model](../results/context_atlas_prospective_replication_20261029/MODEL.md) specifies 83 sites, reset deck and readers, three-letter context, keyed affine/dihedral charts, whole-action ejection rejection, a 100,000-proposal failure cap and no online guard. Each group shares the realized 121 arm-A+BE(3) source, body lengths/openings and 109 base deck/readers. Naming controls jointly permute reader, action and context names without erasing language. Original 121 SHA-256 source salt 121000000, 109 key salt 109000000 and underlying source/base-key seeds remain in force; the 258000000 chart/action/control namespace alone does not prove statistical independence. The base key factory also retains `202610290543+400000000+trial*109`; the arm-A source uses historical `202610290103+500000000+trial*137` and `202610290201+700000000+trial*151` streams. Nine book digests and normalization were authenticated before factory import: Gutenberg start/end markers are stripped when present, text is uppercased, runs outside the language alphabet become spaces, and the result is trimmed. The complete actual lazy-loaded closure and read-only main-checkout data root are in [authentication](../results/context_atlas_prospective_replication_20261029/AUTH_FINAL.json) and [delivery checks](../results/context_atlas_prospective_replication_20261029/DELIVERY_CHECKS.json).

Before fresh draws, the hand-state replay passed 48 ticks for each atlas arm; 512 five-site round trips, 240 entering-deck covariance cases after three letters and 60 tested reader-ejecting actions passed. Two original 121 packets replayed exactly. Thirty-two distinct perturbations of eight pinned saved packets, four per packet, independently predicted and detected S2, early-hit and opportunity-count changes, including positive, negative, boundary and no-effect examples. These are measurement fixtures, not physical plants. Eight legal-key output relabellings preserved the measured scalars; eight legal joint naming changes altered the ciphertext and decoded correctly. Corrupt keys/actions were rejected.

All eight saved groups went through the actual six-packet writer and comparator. Independent passage and six-field structure checks covered all 48 packets, 1,321 witnesses and 59,388 copied-passage characters; no closure comparison was UNKNOWN. The complete exporter and finalizer rejected missing, duplicate, wrong-arm, corrupt scalar, corrupt structure, unfinished-stream, witness discrepancy, corrupt-action and corrupt-key routes. Full report-table and clean-regeneration rehearsal passed. Corrected development failures and the original partial-stop history are retained in [failure history](../results/context_atlas_prospective_replication_20261029/FAILURE_HISTORY.md); the earlier 225 verifier's documented post-seal syntax correction is authenticated as an amendment rather than as an original-seal match.

The [freeze](../results/context_atlas_prospective_replication_20261029/FREEZE.json) and [selector](../results/context_atlas_prospective_replication_20261029/SELECTOR.json) preceded the eight disjoint pilot draws and the 32 main draws. Pilot IDs scan from 258700000; main IDs scan from 258100000 in ascending order, accepting trial modulo 9 language until each quota is full. This is balanced, not alternating. The pilot's 48 packets passed physical, source, opening, no-double, recount and structure checks, with 1,302 witnesses and no UNKNOWN closure comparisons. Its conservative main-plus-validation forecast was 2,513 seconds, with 10,022 seconds remaining and a 1,200-second delivery reserve. Pilot scientific effects did not select, veto or retune the descriptive main.

The 192-packet writer completed, and the source, packet, score and plan streams were [sealed](../results/context_atlas_prospective_replication_20261029/OUTPUT_SEAL.json) before aggregation. Main writer time was 458.1 seconds. The empirical interval uses the one-based ceil(.025n) and ceil(.975n) observations; medians average the two middle observations. All scalar distributions, missing counts, English/Finnish strata, control strata and floor counts are published in [SUMMARY.json](../results/context_atlas_prospective_replication_20261029/SUMMARY.json); raw packets and scores are ignored bulk with hashes and sizes in [GENERATED_MANIFEST.json](../results/context_atlas_prospective_replication_20261029/GENERATED_MANIFEST.json).

## Results

TB3 minus atlas E8 differences are paired within source/key group. Positive means TB3 had higher E8. All pairs were defined; ties use tolerance 1e-12.

| Stratum | AC3 mean / median; positive / negative / tie | DC3 mean / median; positive / negative / tie |
|---|---|---|
| Original, all 32 | .25685 / .33333; 24 / 8 / 0 | .29141 / .30909; 26 / 6 / 0 |
| Control, all 32 | .27031 / .32929; 27 / 5 / 0 | .25094 / .27628; 26 / 6 / 0 |
| Original EN, 16 | .20076 / .22852; 11 / 5 / 0 | .21810 / .20675; 11 / 5 / 0 |
| Original FI, 16 | .31294 / .38156; 13 / 3 / 0 | .36471 / .32042; 15 / 1 / 0 |
| Control EN, 16 | .34821 / .38478; 14 / 2 / 0 | .29644 / .30076; 14 / 2 / 0 |
| Control FI, 16 | .19241 / .22891; 13 / 3 / 0 | .20543 / .23712; 12 / 4 / 0 |

| Arm | b median | C6 median | S2 median | early median | E8 median |
|---|---:|---:|---:|---:|---:|
| TB3 | 217.781 | 91.159 | 34.5 | 14 | .4717 |
| AC3 | 82.101 | .295 | 11 | 1 | .1214 |
| DC3 | 81.816 | 2.284 | 11 | 1 | .0917 |
| TB3 control | 243.174 | 120.531 | 32.5 | 14 | .4264 |
| AC3 control | 74.994 | -5.675 | 11 | 1 | .0885 |
| DC3 control | 82.574 | 2.284 | 11.5 | 1.5 | .1339 |

All listed scalars have zero missing observations in every all-language cell. The six hit frequencies below are out of 32, ordered passages≥18, extras≥13, offsets≥4, closures≥69, noncommuting≥119, and triangle agreements≥25 with zero-disagreement veto. There were no UNKNOWN closures or triangle vetoes in this cohort; the implementation retains UNKNOWN as missing, never as a hit or verified failure.

| Arm | Six hit counts |
|---|---|
| TB3 | 29 / 30 / 31 / 29 / 30 / 14 |
| AC3 | 21 / 22 / 20 / 21 / 21 / 18 |
| DC3 | 22 / 24 / 24 / 22 / 23 / 21 |
| TB3 control | 28 / 29 / 30 / 28 / 29 / 18 |
| AC3 control | 19 / 20 / 18 / 18 / 18 / 19 |
| DC3 control | 21 / 22 / 21 / 21 / 21 / 20 |

After sealing, step 225's original AC3/DC3 paired E8 means .1744/.2424 and step 214's 128-group means .2291/.2290 were compared descriptively with this cohort's .25685/.29141. Their observed direction is the same, with finite-cohort amplitudes differing. Step 225's TB3/AC3/DC3 b medians were 207.927/76.795/82.953, C6 87.274/-3.211/2.284 and S2 33/14/13, also showing lower atlas concentrations and returns. These comparisons do not establish equality or noninferiority, and the cohorts share historical source/key factories and priors.

## Independent validation and boundaries

The independent location-scatter decoder re-encrypted and decoded all 192 packets; independent integer sufficient counts and direct pairwise S2/early/opportunity recounts agreed. All 6,260 emitted map witnesses were checked, along with 272,838 copied-passage characters after the appropriate synchronization burn-in. The first four groups in each language were preselected: an independent detector and historical pure functions recomputed all six structure fields for their 48 packets, checked 1,613 witnesses and found zero UNKNOWN closure comparisons under the frozen 10-second per-packet cap. All eight selected source, base-key and atlas streams replayed exactly. The independent aggregation reader checked 246 table components; clean summary regeneration agreed byte for byte. The source closure had 39 authenticated reads and 28 loaded modules. The independent scatter shares the authenticated atlas transition-table primitive, while its location-state update and recount are separate; these checks do not establish recovery of an unknown key.

Start 2026-10-29 19:02:45 UTC, freeze before pilot 19:13 UTC, main seal 19:23:41 UTC, validation 19:25:35 UTC. UTC elapsed is conservatively charged as awake on the owner-described never-sleep Mac; all stages remained inside the three-hour cap with one worker. [Reproduction commands](../results/context_atlas_prospective_replication_20261029/REPRODUCE.md), pinned inputs, trial IDs, all receipts, and bulk hashes are retained. No Eye data, private fixture, historical answers, shared ledger/map, game, login, system settings or other process was touched.

NEXT: Independently replicate these unchanged atlas contrasts on another pre-frozen public-corpus cohort with a separately implemented transition-table generator and the same full validation barrier.
