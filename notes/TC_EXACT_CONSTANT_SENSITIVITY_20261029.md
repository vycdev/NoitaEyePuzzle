# Step 133: saved TC exact-constant sensitivity

**Reading: CHANGED.** One distinct trial flips corner membership under the published b decimal; the 109 m16-L2 screen changes from 9 to 8 of 128. All 12 requested cohorts and 1,728 synthetic TC packets are present and authenticated. This is an arithmetic/provenance audit, not a fresh experiment or an independent cipher finding.

The rounded original rule remains primary: b≥110.904, C6≥32.5091324, S2≤66. Sensitivity changes b to the published decimal 110.9041095890411 and C6 to 32.50913242009129, separately and together. E8≤.227 versus E8≤15/66 is a separately labelled sensitivity; undefined E8 fails both. The two long decimal constants are treated as the stated decimal numbers, not asserted to be exact rational identities of an Eye statistic. No new Eye statistic or actual Eye input was used.

| Cohort | n | Corner primary→both (delta) | Triple primary→both (delta) | Low E8 primary→15/66 (delta) |
|---|---:|---:|---:|---:|
| 109 pilot TC-m12-L3 | 64 | 0→0 (+0) | 0→0 (+0) | 0→0 (+0) |
| 109 pilot TC-m16-L3 | 64 | 4→4 (+0) | 3→3 (+0) | 0→0 (+0) |
| 109 screen TC-m12-L1 | 128 | 0→0 (+0) | 0→0 (+0) | 0→0 (+0) |
| 109 screen TC-m12-L2 | 128 | 0→0 (+0) | 0→0 (+0) | 1→1 (+0) |
| 109 screen TC-m12-L3 | 128 | 1→1 (+0) | 1→1 (+0) | 0→0 (+0) |
| 109 screen TC-m16-L1 | 128 | 2→2 (+0) | 1→1 (+0) | 0→0 (+0) |
| 109 screen TC-m16-L2 | 128 | 9→8 (-1) | 7→7 (+0) | 0→0 (+0) |
| 109 screen TC-m16-L3 | 128 | 7→7 (+0) | 6→6 (+0) | 0→0 (+0) |
| 109 confirm TC-m16-L2 | 256 | 10→10 (+0) | 7→7 (+0) | 1→1 (+0) |
| 109 confirm TC-m16-L3 | 256 | 15→15 (+0) | 10→10 (+0) | 0→0 (+0) |
| 113 pilot TC-m16-L3 | 64 | 3→3 (+0) | 2→2 (+0) | 0→0 (+0) |
| 113 confirm TC-m16-L3 | 256 | 16→16 (+0) | 13→13 (+0) | 1→1 (+0) |

For b-only, the same m16-L2 screen corner is 9→8 (−1); all other corner and triple changes are zero. For C6-only, every corner and triple change is zero. For both changed, only that same corner changes; E8-only has no flips. The complete separate comparisons and exact signed deltas are in [COUNTS.json](../results/tc_exact_constant_sensitivity_20261029/COUNTS.json).

The sole distinct flipped trial is **109100020**, screen TC-m16-L2. Its exact synthetic b is 1/9125 above the rounded threshold and 3/730000000000000 below the stated published decimal. Its C6 is below the primary threshold, so triple membership does not change. The two entries in [FLIPS.json](../results/tc_exact_constant_sensitivity_20261029/FLIPS.json) are the same trial under b-only and both-changed comparisons. The comparison used direct integer/rational arithmetic for this near-boundary case; the 1e-9 score agreement tolerance did not decide membership.

Step 109's rounded screen result and primary CORNER LEAD remain as published; the sensitivity screen count changes but remains above the frozen promotion threshold and the confirmation counts remain 10/7 and 15/10. Step 113 confirmation remains 16/13, as already published, and its late prerequisite remains procedurally incomplete. No other requested historical threshold count changes in this sensitivity check. No family-weight or key-bit inference, fitted recovery, owner-gate credit, Eye application, or readable text resulted.

The frozen [protocol](../results/tc_exact_constant_sensitivity_20261029/PROTOCOL.json) and SHA specify stage-separated inventory, trial-ID joins, comparisons and stop rules. Both generated manifests matched the sizes and SHA-256 of all ten required packet/score files, and the 109 protocol matched its recorded SHA; [INPUTS.json](../results/tc_exact_constant_sensitivity_20261029/INPUTS.json) fingerprints the read-only receipts. All packet-score keys were unique and complete including paired controls. All published 109 pilot, screen and confirmation corner/triple baselines and the 113 confirmation baseline match their receipts; 113's pilot receipt did not publish those counts.

[PRECHECK.json](../results/tc_exact_constant_sensitivity_20261029/PRECHECK.json) records inclusive below/at/above rational fixtures and 16 manifest-order TC packet recounts across both runs and all five stages. The independent physical-statistics implementation agrees on six card scalars and C6/S2/E8 within 1e-9; opening and combined masks are checked, and S2 and E8 numerator/denominator are checked as integers against stored distances. All-row E8 uses saved integer distances; b and C6 use saved scores except near a threshold, where direct rational packet arithmetic resolves membership. An independent cross-multiplication implementation reproduces all memberships and counts. This boundary capability check is not a statistical power claim. [CLOCK.json](../results/tc_exact_constant_sensitivity_20261029/CLOCK.json) records stage checkpoints; measured work was well below the two-hour cap.

Reproduce from this repository with `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_exact_constant_sensitivity_20261029/step133_audit.py`; it reads the pinned lane 2 and lane 13 files and writes only this result directory. No cross-clone cache is used. If a required pin, join, or recount fails, the script stops rather than substituting rows. No new packets or source draws are generated.
