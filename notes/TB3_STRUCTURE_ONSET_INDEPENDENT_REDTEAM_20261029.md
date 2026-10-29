# Independent TB3 structure-onset audit — step 310

The rebuild found **11 primary onsets in 256 synthetic packets** (5/128 EN, 6/128 FI), and all nine exact association tests agree with step 257; none passes Holm-9 at .01. The original independent freeze contained an E8-only sensitivity bug discovered after historical comparison, so it is invalidated and the corrected complete rerun is **informed**. Its primary onset, six floors, all nine tests and conclusions are identical to the original independent output. No readable Eye text appeared or was sought.

The six pooled contrasts below are hits/misses among 11 onset and 245 other packets. The aggregate receipt also contains EN/FI tables, rational risk differences, scalar distributions, book counts, sensitivity counts, and all nine exact tails and Holm decisions.

| Floor | Onset | Other |
| --- | ---: | ---: |
| Passages >=18 | 11/0 | 229/16 |
| Extras >=13 | 11/0 | 238/7 |
| Maximum offsets >=4 | 10/1 | 240/5 |
| Closures >=69 | 11/0 | 226/19 |
| Noncommuting >=119 | 11/0 | 232/13 |
| Triangle agreements >=25, no disagreement | 5/6 | 131/114 |

All six hit in 4/11 onset versus 122/245 other packets. There are no UNKNOWN closures and no triangle-disagreement vetoes. The E8-only sensitivity is 12/256 and the distinct historical 15/66 sensitivity is 12/256; neither replaces the primary predicate. The nine raw p-values and Holm decisions agree as exact rationals; b and C6 are selected by the onset definition and their association tests are descriptive rather than independent mechanistic evidence. The tests assume conditional exchangeability within language. Eleven onsets and nonsignificant tests do not establish equivalence or rule out modest associations, and no fresh population inference, family discrimination, Eye constraints, weight change or recovery credit follows.

## Inputs and frozen rules

The only bulk physical inputs were the two explicitly allowed lane-8 files, copied byte-for-byte before computation into this task's ignored `generated/` directory:

- `main_v2_jobs.json`: 93,443 bytes, SHA-256 `d17f6373ddfe424d814d5245422a1bdaa4275ba6f5d8cedd30cf3afebcda883e`.
- `main_v2_packets.jsonl`: 19,134,241 bytes, SHA-256 `2c1d154f1c4a9c69b5547f16e62ce9b3b977cffc3aeb6ac55b3d8a11b1a2a370`.

Both matched `FROZEN_257.json`. The selection exactly matched the 256 TB3 main V2 jobs, all job fields and full trial/source/key identities, excluding paired T0 records. The 256 trial, source-trial, key-trial, canonical synthetic ciphertext, source and key hashes were distinct. These are identity checks, not proof of independent draws. The nine book counts are descriptive. The [input and definition receipt](../results/tb3_structure_onset_independent_redteam_20261029/CHECKPOINT_310.json) identifies and hashes all seven actual scoring/detector/codec definition paths and the definition sheet. The new implementation reads no predecessor analysis, scoring, physical or validation code at runtime; it uses the shared published definitions, so the scientific definitions are not independent discoveries.

The [protocol](../results/tb3_structure_onset_independent_redteam_20261029/PROTOCOL_310.md) specifies opening masks, exact integer b/C6, lag 1–32, primary and sensitivity rules, maximal clipped equality-kernel windows, all six floors, the triangle veto and the 10-second closure cap. A closure threshold certificate is AT_LEAST, a complete count is EXACT, and a cap is UNKNOWN and a miss. The tests are language-conditioned hypergeometric or tied doubled-midrank allocations with inclusive centered tails and Holm-9. No book-conditioned test or source selection was added.

## Checks, seals and deviations

The implementation independently replayed all 256 supplied keys and all **262,912 ciphertext characters**, checked supplied permutation/action composition, and checked **9,515 passage witnesses** and **16,884 closure paths**, as well as all timed triangles. There were 237 AT_LEAST and 19 EXACT closures; zero were capped. The separate scanner and graph recount were rehearsed on the first four TB3 packets per language; a synthetic three-body triangle/closure and intentionally invalid certificates were also checked. Per-packet b/C6 were checked both by sufficient counts and direct pairwise counting; a separate post-seal route independently recounted all 256 onset classifications and every floor against the historical rows. No floor changed.

Small binary and tied-rank allocations, complements, degenerate and zero-onset cases, boundaries and 225 brute-force centered-tail cases passed. A real 256-row serialized score fixture was exported, reloaded, analyzed, reported, adapted to the historical schema and regenerated; it rejected omission, duplicate, truncation, wrong language/onset, changed denominator, floor/status, and resealed semantic corruption. A separate certificate check rejected deliberately invalid witnesses in memory before the first run; the full serialized 256-row invalid-certificate route was only checked later, before the final freeze. The 64-replicate score-level pilot used 5 EN/6 FI onsets, namespace 310000000, .10 versus .95 binary probabilities and a tied continuous shift under the full Holm-9 route. All nine planted tests rejected in 64/64 replicates; none of the 64 equal-law replicates had a rejection. This is instrument power for strong score-level effects, not physical-family power or power for modest effects. The predecessor's 2,048-replicate pilot was not rerun.

Start was 2026-10-29 21:03:19 UTC. The original [freeze](../results/tb3_structure_onset_independent_redteam_20261029/FREEZE_310.json) at 21:14:17 projected 939 seconds per full run plus exact tests; twice that forecast plus the 1,200-second delivery reserve fit the remaining awake cap. The original [rows, aggregate and report seal](../results/tb3_structure_onset_independent_redteam_20261029/CLOSED_310.json) was recorded at 21:21:02 before historical comparison; its clean rebuild matched all three byte-for-byte. A separate recurrence reproduced the nine exact tails. The original comparison then found that the code had incorrectly added the b/S2 corner to the E8-only sensitivity: trial 234310050 was the single differing row, producing one EN and one pooled sensitivity-count discrepancy. The primary rule and all nine tests were unchanged. Three auxiliary score fields were initially reported unmatched.

That late bug invalidates the original freeze. Original frozen code and sealed outputs are preserved in the owned generated directory. The corrected predicate and definitions for the three auxiliary fields were informed by the comparison. The [informed freeze](../results/tb3_structure_onset_independent_redteam_20261029/FREEZE_INFORMED_310.json) was recorded at 21:29:55; its [separate seal](../results/tb3_structure_onset_independent_redteam_20261029/CLOSED_INFORMED_310.json) at 21:35:22 and clean rebuild at 21:40:16 match byte-for-byte. The informed comparison has zero discrepancies and zero unmatched score fields. The invalid-certificate test was initially performed separately from the serialized 256-row route, so the first two runs did not satisfy that full preproduction gate as written. The explicit serialized certificate test subsequently passed export, reload, inference, report and historical-adapter checks and rejected a resealed invalid closure path. A [final informed freeze](../results/tb3_structure_onset_independent_redteam_20261029/FREEZE_FINAL_310.json) was recorded at 21:42:45 after that check; its [separate seal](../results/tb3_structure_onset_independent_redteam_20261029/CLOSED_FINAL_310.json) at 21:47:24 matches the preceding informed output. The final clean regeneration at 21:52:33 again matches all three files byte-for-byte, and its comparison has zero discrepancies and unmatched fields. A new preservation deviation occurred during corrected preflight: the original serialized-fixture receipt was overwritten before it was copied. Its original hash remains in the original freeze, but its bytes are unavailable; the original code, full-route pilot, closed rows, aggregate and report are preserved. This does not erase the bug or the deviation.

[Comparison](../results/tb3_structure_onset_independent_redteam_20261029/COMPARISON_310.json) and [independent audit](../results/tb3_structure_onset_independent_redteam_20261029/VALIDATION_310.json) record all exact p numerators/denominators, expectations and Holm decisions, source file hashes, physical and witness totals, and the one changed sensitivity. Historical aggregate and RESULT bytes match each other. The original study's late aggregate seal and access deviations remain as documented in its [sealing](../results/tb3_structure_onset_association_20261029/SEALING_DEVIATION_257.json) and [access](../results/tb3_structure_onset_association_20261029/ACCESS_DEVIATION_257.json) receipts; this audit cannot repair that chronology.

## Reproduction

Use one worker and numerical pools of one. The generated input and output sizes and hashes, including preserved frozen-code snapshots, appear in [GENERATED_MANIFEST_310.json](../results/tb3_structure_onset_independent_redteam_20261029/GENERATED_MANIFEST_310.json). The production command requires a new, nonexistent destination directory; its output is an informed reproduction because the historical comparison has already been seen. Pilot scripts overwrite their named generated receipts, so use an isolated copy if preserving the recorded bytes.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/tb3_structure_onset_independent_redteam_20261029/tail_oracle_310.py
/Users/vycdev/eyeloop/venv/bin/python results/tb3_structure_onset_independent_redteam_20261029/route_fixture_310.py
/Users/vycdev/eyeloop/venv/bin/python results/tb3_structure_onset_independent_redteam_20261029/controls_310.py
/Users/vycdev/eyeloop/venv/bin/python results/tb3_structure_onset_independent_redteam_20261029/production_310.py results/tb3_structure_onset_independent_redteam_20261029/generated/new_reproduction
/Users/vycdev/eyeloop/venv/bin/python results/tb3_structure_onset_independent_redteam_20261029/compare_310.py results/tb3_structure_onset_independent_redteam_20261029/generated/new_reproduction
```
