# Saved corner and onset rates by source book — step 253

**No book-associated heterogeneity is detected at familywise alpha .01: 0/40 Holm rejections. No readable text appeared or was sought.** This is conditional saved-synthetic inference, not evidence of homogeneous books. The smallest raw p is .0045775354 for the 148 TS4 shuffled screen's onset response; its Holm40 p is **.1831014147**. Every other adjusted p is 1, including all corner tests. No bookwise winner, new mixture, family weight, Eye probability, encoder conclusion or recovery-gate claim is made.

The separate completed **234 V2 TB3** cohort has **194/256 corners and 11/256 onsets**. Corner Pearson T=8.05801, Monte Carlo p=.3323898315; onset T=4.75071, exact conditional p=.7006914838. Both adjusted p-values are 1. The minimum corner raw p across the complete menu is .04262542725 (134 m24-L2), also adjusted to 1. Sparse onset non-rejection is not homogeneity or an equivalence result.

## Authenticated rows, units and reuse

The exact closure contains **32 files / 146,788,166 bytes**, pinned in [INPUT_CLOSURE.json](../results/onset_book_heterogeneity_20261029/INPUT_CLOSURE.json). It includes the task-named 172 inventory/pins/manifest/reuse summary and its three authenticated ignored bulk files, precisely six original packet/score pairs named in 172's pins, and 234's completed V2 jobs/packets/scores with their matching closed-output and generated manifests and frozen protocol. Manifests were parsed as metadata; their other output entries were not opened. No broad results/scratch/raw/truth traversal, forbidden-task output, Eye input or private fixture was used.

There are **3,200 canonical rows: 1,600 EN/1,600 FI, in 19 cohorts**, plus **256 new 234 V2 rows: 128 EN/128 FI**, in a separate twentieth cohort. Thirteen cohorts have n=128 and seven have n=256. Every book is joined from authenticated packet metadata, cross-checked against 172's row/cohort inventories or 234's exact source/key jobs and protocol. No new modulo-based book assignment is inferred. [DESIGN_INVENTORY.json](../results/onset_book_heterogeneity_20261029/DESIGN_INVENTORY.json) gives every cohort/book/language denominator.

Units are connected components under shared semantic key, exact plaintext, baseline source, or available source/key trial identity **within cohort**. All **3,456 units are singleton**; no within-cohort duplicate source/key identity was found. Across cohorts, the preserved 1,024 reuse groups comprise **256 semantic-key groups/512 rows**, **512 exact-plaintext groups/2,176 rows**, and **256 baseline-source groups/512 rows**. All original reuse identities and memberships agree. Across the combined inputs there are 3,200 distinct semantic-key hashes and 1,792 distinct exact-plaintext hashes. 234 contributes no repeated identity under these checks. Hash uniqueness does not prove independent source windows or pseudorandom streams. [UNIT_RECEIPT.json](../results/onset_book_heterogeneity_20261029/UNIT_RECEIPT.json) and ignored identity/unit files retain the joins; cross-cohort arms are never pooled as new independent draws.

The null is **exchangeability of whole paired (corner,onset) outcome vectors across authenticated book slots within each cohort and language, conditional on book margins and event totals**. It is an assumed conditional null, not randomized book assignment. Exact source/key reuse is preserved; Holm40 accommodates cross-cohort dependence without requiring independent tests. Source book is associated with source selection and deterministic streams, so any association would not identify a causal book effect.

## Predicates, preparation and capability

Current corner is `b >= 13863/125 AND S2 <= 66`. Current onset adds `C6 >= 81272831/2500000 AND S2 > 0 AND 1000*early <= 227*S2`. For all rows, b and C6 are reconstructed from integer label histograms after the fixed opening mask, and all 64 lag counts/opportunities are independently reconstructed from ciphertext. The first EN and FI row by fixed identity in every cohort, plus every threshold tie, pass a second direct Fraction/cell/position counter: **61 rows, including all 21 S2=66 ties**; there are no other positive threshold ties. Authenticated non-target structure-hit fields are reused without rerunning the census. [PREDICATE_AUDIT.json](../results/onset_book_heterogeneity_20261029/PREDICATE_AUDIT.json) records selectors and comparisons.

[HISTORICAL_LABELLED_COUNTS.json](../results/onset_book_heterogeneity_20261029/HISTORICAL_LABELLED_COUNTS.json) preserves producer-float counts separately. In particular, 134's historical onset omits C6 and uses 15/66; the current onset uses C6 and 227/1000 throughout. Those old counts are never silently harmonized or used in the study tests.

The full production exporter/finalizer was rehearsed before inference with written PASS, absent-book, duplicate-row, missing-row, corrupt-count, corrupt-hash, injected exit-7 worker, deadline, missing-footer and missing-test fixtures. Rejections produce explicit INCOMPLETE/DISCREPANCY receipts. **79 exhaustive small labelled-row oracle cases**, zero/one/tie/one-book fixtures, language-confounding and duplicated-unit negatives pass; a 65,536-draw joint sampler check matches the enumerated tiny law. Duplicated units are rejected rather than split. [PREPARATION.json](../results/onset_book_heterogeneity_20261029/PREPARATION.json) records every route.

The pre-pilot seal fixes both designs, book selectors, all probabilities, seeds and output routes. There are **512 Bernoulli replicates per design/effect/control cell**, selecting the lowest numeric book ID per language (EN 1342; FI 7000), with .01 elsewhere. Controls are homogeneous within language at the corresponding expected language event rate. These are count-level sensitivity instruments, not physical source simulations. Cutoff is the conservative **.01/40=.00025**. Exact conditional tails are used for <=10,000 count allocations; otherwise each cached conditional table uses **16,383 permutations**, plus-one p and floor **1/16,384=.00006103515625**. Cache reuse is conditional on design and event totals, without selecting study outcomes.

| Effect book probability; other books .01 | 121 TB3: rejections/512 (power; one-sided 95% lower) | 234 V2: rejections/512 (power; one-sided 95% lower) | Matched homogeneous controls |
| --- | ---: | ---: | ---: |
| 0.1 | 43/512 (0.0840; 0.0647) | 54/512 (0.1055; 0.0839) | 0/512, 0/512 |
| 0.2 | 393/512 (0.7676; 0.7348) | 370/512 (0.7227; 0.6882) | 0/512, 0/512 |
| 0.35 | 511/512 (0.9980; 0.9908) | 510/512 (0.9961; 0.9878) | 0/512, 0/512 |
| 0.6 | 512/512 (1.0000; 0.9942) | 512/512 (1.0000; 0.9942) | 0/512, 0/512 |

Thus .35 and .60 effects pass the >=.80 lower-bound capability requirement in both designs; .10 and .20 do not. The grid locates a detectable range, not a minimal detectable effect. At .60 the lower bound is **.994166**, and matched controls give **0/4,096** rejections overall; 512 controls per cell cannot establish calibration at .00025. The pilot took **7.059s**, with 248 exact and 1,357 Monte Carlo conditional-cache calculations. The actual paired 131,071-draw engine benchmark took 0.075s; the conservative main/validation forecast was 124.5s. [PILOT.json](../results/onset_book_heterogeneity_20261029/PILOT.json), [PREPILOT_SEAL.json](../results/onset_book_heterogeneity_20261029/PREPILOT_SEAL.json) and its pin audit retain the complete range and controls.

## Frozen 40-test study

Two omnibus statistics per cohort sum language-stratified book-by-event Pearson contingency contributions. All-zero/all-one and one-book strata contribute zero. Statistic comparisons use a common rational scale and overflow-checked integer arithmetic; ties use `>=`. No bookwise tests or winner selection occur. [PROTOCOL.json](../results/onset_book_heterogeneity_20261029/PROTOCOL.json) and [FROZEN.json](../results/onset_book_heterogeneity_20261029/FROZEN.json) were sealed **before** study p-values, at 18:58:49 UTC; the namespace is 253000000.

Exact weighted allocation enumeration is used where the joint language allocation support is <=250,000 states: **26 tests / 305,174 enumerated allocation states total**, including 14 fully degenerate tests. These are exact conditional probabilities. The remaining **14 tests** use **131,071 uniformly sampled conditional permutations**, with the same whole paired-vector permutations reused for the two responses within a cohort. Twelve cohorts require simulation (1,572,852 paired draws); exact marginal tails remain exact even when their companion response needs simulation. The reported Monte Carlo probability is `(1+exceedances)/131072`, attainable floor **1/131072=.00000762939453125**. Simulated tails are explicitly labelled Monte Carlo, with exceedance counts and 95% Clopper–Pearson intervals on the exceedance probability; they are not exhaustively computed probabilities. Holm uses all 40 tests, including degeneracies, at familywise .01.

The readable **predeclared TC subset** below comes from the same complete menu; it was not chosen by this study's p-values.

| Predeclared TC cohort | Corner / n | Corner raw p / Holm p | Onset / n | Onset raw p / Holm p |
| --- | ---: | ---: | ---: | ---: |
| 121 TB3 | 191/256 | 0.6111145 / 1 | 19/256 | 0.06136555 / 1 |
| 121 TB6 | 183/256 | 0.4568176 / 1 | 9/256 | 0.6284615 / 1 |
| 141 TB3 | 173/256 | 0.4973907 / 1 | 11/256 | 0.7166025 / 1 |
| 166 TB3 | 182/256 | 0.872963 / 1 | 10/256 | 0.9213768 / 1 |

All 20 cohorts follow. **E** means exact weighted allocation enumeration; **M** means Monte Carlo. Counts use the common current predicates.

| Cohort | n | Corner | Raw p (method) | Holm40 p | Onset | Raw p (method) | Holm40 p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 148 confirm TS4 original | 256 | 73 | 0.7891998 (M) | 1 | 30 | 0.5516281 (M) | 1 |
| 148 confirm TS4 shuffle | 256 | 68 | 0.6196289 (M) | 1 | 25 | 0.9182892 (M) | 1 |
| 148 screen Q4 original | 128 | 0 | 1 (E) | 1 | 0 | 1 (E) | 1 |
| 148 screen Q4 shuffle | 128 | 0 | 1 (E) | 1 | 0 | 1 (E) | 1 |
| 148 screen TS4 original | 128 | 30 | 0.4037018 (M) | 1 | 9 | 0.3352673 (E) | 1 |
| 148 screen TS4 shuffle | 128 | 30 | 0.5447311 (M) | 1 | 10 | 0.004577535 (E) | 0.1831014 |
| 234 TB3 V2 | 256 | 194 | 0.3323898 (M) | 1 | 11 | 0.7006915 (E) | 1 |
| 166 TB3 | 256 | 182 | 0.872963 (M) | 1 | 10 | 0.9213768 (E) | 1 |
| 141 TB3 | 256 | 173 | 0.4973907 (M) | 1 | 11 | 0.7166025 (E) | 1 |
| 121 TB3 | 256 | 191 | 0.6111145 (M) | 1 | 19 | 0.06136555 (E) | 1 |
| 121 TB6 | 256 | 183 | 0.4568176 (M) | 1 | 9 | 0.6284615 (E) | 1 |
| 134 TC-m12-L1 | 128 | 0 | 1 (E) | 1 | 0 | 1 (E) | 1 |
| 134 TC-m12-L2 | 128 | 0 | 1 (E) | 1 | 0 | 1 (E) | 1 |
| 134 TC-m12-L3 | 128 | 1 | 0.65625 (E) | 1 | 0 | 1 (E) | 1 |
| 134 TC-m20-L1 | 128 | 3 | 0.5345052 (E) | 1 | 0 | 1 (E) | 1 |
| 134 TC-m20-L2 | 128 | 19 | 0.1731191 (E) | 1 | 0 | 1 (E) | 1 |
| 134 TC-m20-L3 | 128 | 21 | 0.3721313 (M) | 1 | 1 | 1 (E) | 1 |
| 134 TC-m24-L1 | 128 | 7 | 0.5348773 (E) | 1 | 0 | 1 (E) | 1 |
| 134 TC-m24-L2 | 128 | 37 | 0.04262543 (M) | 1 | 0 | 1 (E) | 1 |
| 134 TC-m24-L3 | 128 | 55 | 0.9944305 (M) | 1 | 0 | 1 (E) | 1 |

The [complete cohort table](../results/onset_book_heterogeneity_20261029/COHORT_TABLE.json) includes every statistic, raw/adjusted p-value, degeneracy, language total, book-rate range and descriptive normalized magnitude `sqrt(T/n)`. [ALL_TESTS.json](../results/onset_book_heterogeneity_20261029/ALL_TESTS.json) also retains exact numerators/denominators and Monte Carlo counts/uncertainty. The [complete book table](../results/onset_book_heterogeneity_20261029/BOOK_TABLE.json) ([CSV](../results/onset_book_heterogeneity_20261029/BOOK_RATES.csv)) has all **360 book/language/cohort/response cells**, numerator, denominator and raw/adjusted omnibus p. [LANGUAGE_RATES.json](../results/onset_book_heterogeneity_20261029/LANGUAGE_RATES.json) has all 80 language/response totals. Book rates and within-language leave-one-book-out rates are descriptive; no book mixture is selected.

## Separate 234 V2 descriptive book table

| Language | Book | n | Corner | Onset | Onset rate after leaving this book out, within language |
| --- | ---: | ---: | ---: | ---: | ---: |
| en | 1342 | 43 | 36 | 2 | 3/85 = 3.5294% |
| en | 1400 | 43 | 31 | 2 | 3/85 = 3.5294% |
| en | 5186 | 42 | 28 | 1 | 4/86 = 4.6512% |
| fi | 7000 | 21 | 14 | 2 | 4/107 = 3.7383% |
| fi | 11940 | 21 | 17 | 2 | 4/107 = 3.7383% |
| fi | 13691 | 22 | 16 | 0 | 6/106 = 5.6604% |
| fi | 13920 | 22 | 20 | 0 | 6/106 = 5.6604% |
| fi | 36190 | 21 | 17 | 1 | 5/107 = 4.6729% |
| fi | 45046 | 21 | 15 | 1 | 5/107 = 4.6729% |

Leaving out one book changes the denominator and source mixture, so these rates are descriptions of saved rows, not proposed replacements. The full table supplies the same calculation for every other cohort and for corners.

## Validation, exposure qualifications and delivery

The independent implementation recounts **360 contingency margins**, all 40 exact Fraction Pearson statistics and all Holm decisions (maximum statistic error **0**). It independently enumerates all **26 production exact tails**, audits **72 fixed production permutation allocations** and their rational tail decisions with a separately implemented replay sampler, and repeats small labelled-subset tail oracles. Every frozen input/code pin, identity and footer passes; the inference and validator processes exit zero. No post-freeze discrepancy occurred and no scientific code/procedure changed after seeing tests.

All writers were closed before [OUTPUT_SEAL.json](../results/onset_book_heterogeneity_20261029/OUTPUT_SEAL.json). A fresh task-local directory regenerated both final tables from sealed rows and tests, byte-identically: [CLEAN_REGENERATION.json](../results/onset_book_heterogeneity_20261029/CLEAN_REGENERATION.json). The dedicated full numerical-replay command was also exercised after sealing: it independently rebuilt the same saved rows, pilot, 40 tests and validation in 17.47s, and original row/test/table hashes match exactly; [FULL_NUMERICAL_REPLAY.json](../results/onset_book_heterogeneity_20261029/FULL_NUMERICAL_REPLAY.json) retains the receipt. This is deterministic replay of the same study, with no new cases or additional study credit. [VALIDATION.json](../results/onset_book_heterogeneity_20261029/VALIDATION.json) retains the independent checks. No inferential stage is incomplete. Scientific rejected attempts are deliberately injected rehearsal routes; an initial shell inspection found no `python` alias and was rerun via the explicit venv interpreter.

This is informed saved-data work. The previous aggregate outcomes and 172/234 notes were known before the freeze. Upstream 172's documented wrong-note access deviation remains part of its history; this run uses no 173 output. Upstream 234's quarantined interrupted original attempt, pilot, clean duplicates and T0 scientific comparisons are excluded. The shared completed V2 containers necessarily include T0; an initial schema probe displayed the first T0 packet metadata and score fields, but **no T0 row enters the identity inventory, reconstruction, design, pilot or study**. 234's post-run seed-allowlist qualification and T0-only exact-rank qualification are preserved, not retroactively repaired. No blinding or fresh population replication is claimed.

Start **2026-10-29 18:50:24 UTC**; hard awake cap **22:20:24 UTC**. Authentication/unit inventory finished 18:54:07; predicate reconstruction 18:58:00; pilot 18:58:12; study 18:58:51; validation 18:58:59; clean summary regeneration 18:59:07. Scientific work therefore finished after **523.16 charged awake seconds**, well inside the cap; publication continues under the same clock. The owner-described non-sleeping Mac is charged conservatively by UTC elapsed. One foreground worker at a time and numerical pools one were used; scientific computation inherited scheduling priority. A publication-only `nice -n 10` request was denied by the sandbox, so inherited priority continued. There was no install, network research, new physical cohort, source draw, Eye fit, game/save/login/contact, external research post, process intervention or system/power change. The 98% plus proven-equivalence recovery gate is unchanged and unattempted.

[REPRODUCE.md](../results/onset_book_heterogeneity_20261029/REPRODUCE.md) gives exact regeneration commands and dependencies. Ignored bulk stays task-local with sizes and SHA-256 in [GENERATED_MANIFEST.json](../results/onset_book_heterogeneity_20261029/GENERATED_MANIFEST.json); compact scripts/receipts and this report are the only additions. Shared ledgers/map and other pending files are untouched; the task handoff is [step253_IDEAS_ROWS.md](pending/step253_IDEAS_ROWS.md).

NEXT: Develop a conditional sparse-onset power design for moderate book differences using the frozen book margins and count-level instruments only, without new physical cohorts or Eye access.
