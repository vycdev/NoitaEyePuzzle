# Burst reader-score calibration, step 338

**TOO_WEAK.** The 32-group pilot gave **S1 AUC 0.728515625** and **S2 AUC 0.664062500**, both below the frozen 0.75 threshold. The required stop was obeyed: no main cohort was generated. Step 327's LF4/LF3 ratio of approximately 2.3e7 remains an uncalibrated descriptive score. No readable Eye text appeared or was sought.

This does not establish that the score contains no information. It says that the requested power prerequisite for reader identification and tail calibration failed under the declared full-length synthetic prior. There was no Eye key fit, plaintext inference, cipher-family exclusion, new cipher SIGNAL, Tier 2 promotion or recovery-gate credit. Only committed step 327 summaries were used; no raw Eye file was opened or hashed.

## Frozen experiment

The nine lengths are 98/102/117/101/136/123/118/119/113. The generator enforces all 36 exact opening relationships: all messages share 2 characters; W2/E3/W3/E4/W4/E5 share 5; E3/E4/W4/E5 share 9; E4/W4/E5 share 20; E1/W1/E2 share 24.

Each hierarchical fork child independently draws a continuation type: **50% independent same-book continuation, 25% near-duplicate with 0–4 additional substitutions, 25% near-duplicate with 1–2 indels**. Distinct sibling fork letters enforce the exact opening tree. These mandatory changes are separate from additional edits strictly after the fork. Later descendant branches replace their suffix, and cropping can hide edits. This is a declared conditional source law, rather than an estimate of the Eye's edit process. Scores receive only ciphertext bursts, without branch types, edit counts or mixture weights.

English pg1400 and Finnish pg11940 are balanced. All four arms share each group's source and base key. LF4, LF3 and K0 use the published TC8 actions; historical TB3 uses its TC16 base actions. Histories reset to zeros per message, and the temporary previous-output guard is unchanged. The requested 4×3 matrices have four truth arms and three candidate scores, LF4/LF3/K0; TB3 is a challenger truth.

S1 copies step 327's scoring and counting functions without changes and uses its frozen probabilities: bins 1–24 and ≥25, Jeffreys 0.5 smoothing, pooled k1–k4 spectra from the 25-tick window. S2 uses bins 1–120 with Jeffreys 0.5 smoothing and eight held-out matched-replicate folds. Each fold excludes the entire replicate across all readers and nulls; candidate spectra train only on their own reader's originals. Each pilot fold trains on 28 groups per candidate. No group scores itself; TB3 and nulls never train candidate spectra.

The predeclared main Eye S2 score would average its log scores over eight fold models, using only published burst lists. Synthetic comparisons use their own held-out fold model; finite training-fit differences remain a limitation. The two-group throwaway uses two folds solely to exercise this machinery, and its Eye S2 values are not calibration evidence.

All 18 selected pairs follow the exact step 327 truncation rule: the opening supplies the left equality anchor; counting stops after the last aligned equality; terminal unequal runs are excluded. Bursts and overlapping pairs are dependent, and their counts vary. Whole groups, rather than bursts, are the calibration units. The complete settings, input allowlist, seeds and scientific code were sealed before the first draw in [PROTOCOL.json](../results/burst_reader_calibration_20261029/PROTOCOL.json) and [FREEZE.json](../results/burst_reader_calibration_20261029/FREEZE.json).

## Rehearsal and power

Namespace **338000000** supplied two throwaway groups per reader and matched nulls. The full serialized production finalizer ran twice with identical summaries, score streams and S2 spectra. It reproduced step 327's entire published Eye aggregate object exactly, including all floating-point scores and ratios, from the 50 published bursts. Boundary and mutation controls exercised the actual finalizer. See [REHEARSAL_CHECKS.json](../results/burst_reader_calibration_20261029/REHEARSAL_CHECKS.json).

Namespace **338100000** supplied **32 groups per reader: 128 originals and 128 matched nulls**. Every output stream and worker receipt was closed and hashed before finalization.

| Score | LF4-versus-LF3 AUC | Independent rank calculation | Required |
|---|---:|---:|---:|
| S1, unchanged step 327 | 0.728515625 | 746 / 1024 | ≥0.75 |
| S2, full-window held-out spectra | 0.664062500 | 680 / 1024 | ≥0.75 |

AUC uses each group's log(LF4/LF3), treating true LF4 as positive and true LF3 as negative, with half credit for ties. The pilot supplied 1,966 complete LF4 bursts, 2,066 LF3 bursts, 2,132 K0 bursts and 1,806 TB3 bursts; these are not independent sample sizes. Results are in [PILOT.json](../results/burst_reader_calibration_20261029/PILOT.json).

Neither score reached 0.75, so the frozen instruction required stopping as **TOO_WEAK**. Namespace **338200000 was not drawn: 0/256 main groups per reader**. Main confusion matrices, Eye percentiles, full-window Eye S2 calibration and the chance rate of reaching 2.3e7 are **not estimated**. This is a completed mandatory-stop result, not an externally blocked or incomplete main run.

## Verification and limits

Every original body passed published-engine encode/decode and independent inverse-location forward/inverse replay. Originals and nulls have exact lengths, all 36 opening relationships and zero adjacent repeats. Nulls preserve exact body histograms, opening/fork sites and every original detected block under one common feasible label permutation. They follow step 304's 2,048 feasible transposition proposals and histogram-conditioned residual shuffle, with only the seed namespace changed. This is not a uniform or mixing-certified null.

An independent audit checked all **272 rehearsal/pilot packets**, rebuilt every held-out spectrum, recounted bursts using a regex implementation and reproduced both AUCs using Mann–Whitney ranks. It checked 544 protected block spans and 139,672 original message characters against null histogram/opening invariants. A fresh eight-replicate replay matched the first 64 pilot records byte-for-byte. Eight full-versus-fast key-factory comparisons passed in each worker call. See [AUDIT.json](../results/burst_reader_calibration_20261029/AUDIT.json), [REPLAY.json](../results/burst_reader_calibration_20261029/REPLAY.json) and [REPRODUCE.md](../results/burst_reader_calibration_20261029/REPRODUCE.md).

Start: **2026-10-29 22:09:46 UTC**. The scientific run and replay finished at 22:16:59 UTC, after about 433 charged seconds; closeout stayed under the same 12,600-second cap. Checkpoints use the maximum of anchored monotonic and UTC elapsed time. One serial Node worker and numerical pools of one were used. The sandbox denied the own-process nice +10 request; inherited priority was retained. No helper remains running, and no package installation or download was needed.

All task, cache and bulk writes stayed in task-owned repository storage. Ignored bulk has committed size/hash manifests and regeneration instructions. No forbidden running-step path, scratch/private fixture, historical answer, raw Eye input, game/save/login, contact/external post, other-process intervention, global software, system/power setting or power/event log was accessed. Shared ledgers/maps and AGENTS.md were not edited; the lane 1 handoff is the task-owned pending file.

NEXT: Design a whole-group reader statistic using burst locations and censoring, then test its LF4-versus-LF3 power on a separately frozen source prior before any Eye use.
