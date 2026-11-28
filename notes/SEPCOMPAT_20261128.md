# Shared Separator16 and Eye return gaps

**UNDERPOWERED.** The frozen test could not determine whether the Eye score of **0.028373** is compatible with one shared Separator16 key. Only **86/200 independent-key sheets (43%)** fell strictly below the pooled Separator16 first percentile of **−0.007562**, short of the **50%** requirement. The held-out check passed with **2/100 (2%)** below the S-A first percentile of **0.006294**, within the **3%** limit. The rule stopped Eye percentile calculations for all arms. No readable text appeared. [Freeze](../results/sepcompat_1973_20261128/RULE.json) · [Power](../results/sepcompat_1973_20261128/POWER.json) · [Decision](../results/sepcompat_1973_20261128/STAGE2.json)

Step 1970's exposure-weighted mean of 36 body-pair correlations at gaps 2–24 was used without changes. Intake exactly reproduced the published Eye score and masked counts, and reproduced the first archived Separator16 sheet at **0.20514841018460298**. The Eye score was already public. The freeze reached origin main at `e1f978046` before any fresh sheet was generated. [Intake](../results/sepcompat_1973_20261128/STAGE0.json)

| Arm | Frozen draw |
| --- | --- |
| S-A | Step 1970's random non-adjacent readers and space move conditioned on no adjacent repeats |
| S-B | Lanes 1–2's practice law from `ra1941_model.key`, SHA-256 `62a0c26fc4d28e3aa6c726c72d5ec63a13b62932d73adb10e2530396c06df0f7`. Its bank distribution matches S-A, and its unconditioned moves yielded adjacent repeats in 7/200 sheets. Step 1942's Python generator produced identical keys at the checked seeds. |
| S-C | S-A with the 16 moved sites drawn only from the 27 reader sites |
| S-D | S-A on Helen Rose Hull's *His Sacred Family* (PG79786) and Fredrik Dentz's *Kuolemaan tuomittu* (PG75321), from the existing lane 1 copies |

Each arm used 200 sheets, as did W4, L1249 and pooled N1. The additional S-A holdout used 100 sheets. All eight groups were balanced by language. The first three sheets in each group passed known-key decryption, exact re-encryption and independent counting. [Score and replay receipts](../results/sepcompat_1973_20261128/POWER.json)

## Practice decks

The S-A 5th–95th percentile envelope was **0.026617–0.275423**. Parentheses show each practice deck's own percentile in S-A.

| Practice set | EN1 | EN2 | FI1 | FI2 |
| --- | ---: | ---: | ---: | ---: |
| Original 1950/1956 practice | 0.017719 (1.5%) | — | 0.162985 (70%) | — |
| 1969 copied pilots | 0.028802 (5%) | — | 0.241319 (90.5%) | — |
| 1965 fresh plants | 0.127253 (48.5%) | 0.044306 (9%) | 0.259164 (93%) | 0.086239 (28.5%) |
| 1966 fresh plants | 0.136270 (51%) | 0.040430 (7.5%) | 0.122493 (45%) | 0.078741 (26.5%) |

Original EN1 was below the Eye and below the envelope. Copied EN1 was just **0.000429** above the Eye. The other ten decks were above the Eye and inside the envelope. The eight fresh plants reproduced from committed seeds and matched their archived glyphs, and both counters agreed on all twelve decks. [Practice receipts](../results/sepcompat_1973_20261128/STAGE3.json)

Lanes 1–2 can use the copied EN1 pilot as a practice example with Eye-like return-gap agreement. The study supplies neither a layout prior for the guessed-opening attempt nor evidence for excluding it. The recovery gate received no credit.

Research started November 28 at **00:13:42 UTC**. Practice scoring finished after **280 awake seconds**. One worker ran the comparisons. The retained material is the rule, seeds, scores, hashes, summaries and reproduction scripts. No bulk sheets or plaintext dumps were written.

For replay, use Python 3.12 and NumPy with BLAS limited to one thread. In a disposable clone with the same sibling input paths, preserve the committed rule and intake receipts, reset the copy of `START.json` to the current Mac uptime and UTC, create the task's ignored `generated/` directory, and move the copied Stage 2 and 3 receipts aside. Run `python -B scripts/sc1973_run.py simulate` followed by `python -B scripts/sc1973_practice.py`. The rule identifies the editions, input hashes and deterministic seed derivation.
