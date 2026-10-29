# Label-preference count shape — October 29, 2026

**STOP: binding power failed. No Eye statistic was computed and no readable text appeared.** The frozen count-shape score flags only **2/49 TC-L3 (4.08%)** and **9/107 UR (8.41%)** plants with b between 100.9 and 120.9, against a requirement of at least 60% in each. Calibration passed with **0/75** independently held-out, b-matched uniform controls. This score cannot answer whether the Eye has two label levels; it does not exclude any preference mechanism.

Step125, lane5, owner/orchestrator-authorized synthetic Tier1. Conservative UTC start **2026-10-29 14:01:00**, three-hour awake cap. On the owner-declared never-sleep Mac, charge the greater of UTC elapsed and monotonic elapsed plus setup. The [clock](../results/label_preference_shape_20261029/CLOCK.jsonl) records before/after checkpoints; the research and independent validation finished at **14:07:15 UTC**, 375.090 charged seconds, with closeout under the same cap. One sequential process at a time, numerical threads1, no subagents.

## Frozen statistic and masks

[protocol.json](../results/label_preference_shape_20261029/protocol.json) froze at **14:06:03 UTC**, before b matching or score calculation; SHA256 **`715fb70b9b3aff199ab9040d1f1e9f5be2881dabdfdf5ef674cf133322e23381`**. The primary scorer, controller and independent recount were hash-pinned. Prior information includes published all-nine b=110.9 and the TC/Hb/UR corner, plus step114's calibration failure. No new Eye count profile was inspected, and this would have been a descriptive all-nine measurement, not an independent held-out discovery.

The **b mask** excludes zero-based positions t<24,24,24,5,9,5,20,20,20 from the nine c1 bodies of lengths98,102,117,101,136,123,118,119,113. It retains876 labels, including first forks and **all repeat endpoints**. Repeat-endpoint removal belongs to bc, which is not used. The opening-only definition agrees with the card and every saved plant's stored b.

Pool all83 counts, including zeros; standardize by their population mean and standard deviation. Compare a standard Gaussian count-profile approximation with a fixed-weight mixture: high component p=41/83, low q=42/83, means −p·d and q·d, shared variance v=1−r², and d=r/√(pq). Maximize the mixture log likelihood over the frozen grid r=j/200, j=0..199. **T is twice the nonnegative log-likelihood gain.** Higher T favors two distinct count levels after mean and variance are removed. The score is invariant to label renaming and positive affine count scaling; it therefore tests shape beyond b. This is a Gaussian approximation used only as a deterministic score. Correlated, integer deck counts are calibrated empirically; no chi-square likelihood-ratio reference is assumed. The grid maximization is internal to the frozen statistic, with no fitted cipher model or settings selected on Eye data.

This differs from step114: it uses a pooled count-profile mixture, no held-out top41 score, no fold-specific selected sets and no random-subset p-value. The step114 test was neither repaired nor rerun.

## Calibration conditional on b

The fixed inclusive b window is **[100.9,120.9]**. Within each saved control cohort, even zero-based packet ordinals train the threshold and odd ordinals validate it. Paired arm-A source packets share the same split. Of896 controls, **143** match b: **68 training /75 validation**. Both exceed the required64; no fresh plants or fallback namespace draws were needed.

| No-preference cohort | All | b-matched training | b-matched validation | Validation flags |
| --- | ---: | ---: | ---: | ---: |
| Step98 armA m8 | 256 | 34 | 32 | 0 |
| Step98 armA m12 | 256 | 19 | 21 | 0 |
| Step98 armA m16 | 256 | 10 | 19 | 0 |
| Step109 uniform m16 pilot | 64 | 3 | 3 | 0 |
| Step105 BASE m20 pilot | 64 | 2 | 0 | n/a |
| Total | 896 | 68 | 75 | **0/75** |

The frozen threshold rule is the inverse-ECDF95th percentile of matched training T, with a strict greater-than flag. [THRESHOLD.json](../results/label_preference_shape_20261029/THRESHOLD.json) sealed the numeric cutoff **4.099341353548098** before validation scores were evaluated. Training has3/68 flags (4.41%); validation has0/75 (0%), exact binomial95% interval **[0,4.80%]**. Thus the empirical ≤5% criterion passes. The small per-model strata, especially BASE m20's zero validation matches, do not separately establish calibration across every model or language. Conditioning on b changes the source/key distribution; the original balanced EN/FI allocations need not remain balanced after selection.

## Binding power pilot and stop

Power packets use disjoint trial namespaces and never set the threshold. Each full reference has256 saved confirmation plants; only those in the same b window count toward the binding check. TC-L2 and Hb are descriptive references.

| Preference reference | b-matched n | Flags | Fraction | Exact95% interval | Binding result |
| --- | ---: | ---: | ---: | --- | --- |
| TC-m16-L2 | 61 | 3 | 4.92% | [1.03%,13.71%] | descriptive |
| **TC-m16-L3** | **49** | **2** | **4.08%** | [0.50%,13.98%] | **FAIL ≥60%** |
| Hb-m20-L3 | 92 | 4 | 4.35% | [1.20%,10.76%] | descriptive |
| **UR** | **107** | **9** | **8.41%** | [3.92%,15.37%] | **FAIL ≥60%** |

TC-L3 median T is0.10620, UR0.28364; their matched central95% intervals are[0.000000314,4.10873] and[0.000000419,7.23900]. The weak discrimination concerns this score and these conditioned cohorts. It is not evidence that a two-level preference is absent, nor a proof that all count-profile statistics fail. No alternative score, cutoff, mask or cohort was tried after the failure.

**Stage3 was not run.** There is no Eye value, rank, TWO-LEVEL/ONE-LEVEL/AMBIGUOUS reading, or high-label set. Publishing a data-selected set would itself require the failed authorization barrier, so the frozen top41-with-numeric-ties publication rule remains unevaluated. The task's requested independent Eye recomputation is consequently inapplicable.

## Independent audit, provenance and preservation

The [separate scalar implementation](../results/label_preference_shape_20261029/recount.py) recounted **32/32 synthetic control profiles** exactly and reproduced their T values within **7.11e-14** of the NumPy implementation. It shares no primary counter/statistic functions. This is a second implementation by the same executor, not a second-agent review. All1,920 analyzed packets reproduce saved b and have83-bin counts summing to876. Training and validation have zero source-hash overlap; control and preference trial IDs have zero overlap. Original input pins and frozen code are rechecked. Label permutation/positive affine invariance and a separated two-level toy pass. Details: [RECOUNT.json](../results/label_preference_shape_20261029/RECOUNT.json), [VALIDATION.json](../results/label_preference_shape_20261029/VALIDATION.json).

All synthetic input files are authenticated against their original manifests and read-only in lane2. The saved packets contain synthetic plaintext and keys, but the score uses only ciphertext and metadata; no blinding or unknown-key recovery credit is claimed. No Eye input was read or hashed, no private fixture/historical answer/scratch search, source download, installation, game/saves/login/contact, external research post, other-process intervention or system/power-setting change occurred. The owner's98%-plus-proven-equivalence gate is untouched and earns zero credit. No shared ledger/map or step114 file was changed. Task files are confined to the new result/report/pending paths; ignored bulk has a [size/SHA manifest](../results/label_preference_shape_20261029/GENERATED_MANIFEST.json) and [reproduction instructions](../results/label_preference_shape_20261029/REPRODUCE.md).

NEXT: Test a b-matched synthetic-only discriminator using label-count consistency across message clusters, with a fresh threshold/power split before proposing another Eye measurement.
