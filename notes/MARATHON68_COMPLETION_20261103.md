# Marathon 68 completion, step 982 — 2026-11-03

No readable Eye text appeared. All nine authorized Eye menu runs were EYE_EMPTY, with zero real-entry, decoy or null keys and zero Eye caps. The puzzle remains unsolved.

Started 2026-11-03T18:30:21Z; final report checkpoint 2026-11-03T20:26:30.424416+00:00. One numerical worker throughout. Measured awake time 116.157 minutes; conservative summed machine time 104.444 minutes, including controllers, audits and closeout metadata. Limits were 240 awake minutes and 200 machine minutes. The latest cell start was before the 185-minute cutoff.

Original freeze was pushed as 3a3db17b11a410926c3a06a464d3bf16237167d2. The grader correction and sealed checkpoint were pushed as 6dc31ba93096620e957a8f80d5e54bccb337da04 before the three deferred Eye runs.

Source freshness: PASS. Four English books (4298, 4303, 4310, 4308) and four Finnish books (71435, 49834, 33100, 52035) were frozen before plants. The exclusion inventory covers the committed 958–978 and 980 source/book/model/pilot lists, the 972/976/977 freezes and H-book metadata. Both normalized and whitespace-collapsed hashes were checked. Closeout fetched again: the published 981 SOURCES and SOURCE_FREEZE lists had no ID/hash collision; no 979 source-list file was published by that fetch. No 979 notes, code or other result content was opened. Exact metadata and credit decisions are in FRESHNESS982.json, FRESHNESS_CLOSE982.json and CREDIT982.json.

Eleven cells completed gates: 9 passes and 2 failures. There were 37/44 exact plaintext outputs and 35/44 exhaustive plant successes. Two additional exact outputs came from capped true-entry searches and were conservatively not counted as exhaustive plant successes. All 42 legal key witnesses re-encrypted every message through both verifiers. Every residual difference was zero.

| Cell | Gate | Exact outputs / exhaustive successes | Truth caps | Wrong/null keys | Eye |
|---|---|---:|---:|---|---|
| B3/A27 | GATE_PASSES | 4/4 / 4/4 | 0 | 0/0 | EYE_EMPTY |
| H2/A27 | GATE_PASSES | 4/4 / 4/4 | 0 | 0/0 | EYE_EMPTY |
| T1/A30 | GATE_FAILS | 1/4 / 0/4 | 4 | 0/0 | NOT_RUN |
| B3/A30 | GATE_PASSES | 3/4 / 3/4 | 1 | 0/0 | EYE_EMPTY |
| B2/A27 | GATE_PASSES | 4/4 / 4/4 | 0 | 0/0 | EYE_EMPTY |
| L1/A27 | GATE_FAILS | 2/4 / 2/4 | 2 | 0/0 | NOT_RUN |
| H2/A30 | GATE_PASSES | 4/4 / 4/4 | 0 | 0/0 | EYE_EMPTY |
| H3/A30 | GATE_PASSES | 3/4 / 3/4 | 1 | 0/0 | EYE_EMPTY |
| H3/A27 | GATE_PASSES | 4/4 / 4/4 | 0 | 0/0 | EYE_EMPTY |
| L1/A30 | GATE_PASSES | 4/4 / 3/4 | 1 | 0/0 | EYE_EMPTY |
| T1/A27 | GATE_PASSES | 4/4 / 4/4 | 0 | 0/0 | EYE_EMPTY |

T1/A30 failed with only one exact output and no exhaustive truth recovery: all four true-entry calls capped. L1/A27 failed with two exhaustive exact recoveries and two true-entry caps. Every wrong-entry and gate-null search was exhaustive empty. B2/A30 was not started because the frozen forecast could not meet the remaining-budget requirement of 1.5 times its forecast; REQUEST_DRAFT_982.json is unsubmitted and includes measured call costs.

The initial runner incorrectly rejected any true-entry cap, including a fourth failed plant in an otherwise successful three-of-four cohort. The owner task and FREEZE982.json gate.success already specified the three-of-four rule. A separate evaluator applied that original rule, retained the raw grader receipts and verified all output seals before authorization. No solver, menu, S*, seed, plant, null, cap or search output changed. B3/A30, H3/A30 and L1/A30 therefore received their single Eye runs after the first serial controller finished. This delayed those runs beyond the requested immediate per-cell order; GRADER_CORRECTION982.md and both raw/owner gate receipts preserve that deviation explicitly.

Each gate searched all 2,000 real entries on each of four plants and two 500-entry null samples per plant, with each null sample including the hidden entry. All 12,000 outputs per gate were sealed before grading. Each passing cell then searched 2,000 real and 200 decoy entries plus four Eye-parent nulls on seeded 1,000-entry samples: 6,200 calls per cell, exactly once. The cap was 60 seconds per entry. The nine caps were all true-entry calls; wrong-entry, decoy and null caps were zero.

The 980 menu prefixes were fixed, and the remaining components of the 969 six-history, 18-copy construction came from literal book characters. Copied fields, menu/book boundaries and fork adjustments create disclosed artificial seams. These plants are conditioned forms, rather than continuous 1,027-character book passages. The independent source audit replayed every menu seed, book offset, full legal key, 18 ciphertext isomorphs and 36 opening forks on all 44 plants. Its final fault control first verifies a valid key under the captured model, then checks that both verifiers reject an altered naming. A post-loop model-binding error in the earlier fault control was fixed and this audit was rerun; the 44 positive provenance checks were unaffected.

The independent final recount imported no production search implementation. It checked all 187,800 input/output hashes, every frozen menu projection, all 186 complete or seeded entry populations, all 42 emitted key witnesses, all 124 null certificates, every output seal and every Eye label. Supplied keys replay through the unchanged 972 backward paths and a separate 949-spec card-position re-encrypter. RECOUNT982.json and SOURCE_RECOUNT982.json are PASS.

The results close only these finite menus under the declared six short rules and free 83-label naming. Capped recovery is unresolved for family exclusion. No new cipher SIGNAL or Tier2 claim is made.

All task changes are in scripts/m68c982_*, results/marathon68c_982_20261103/, this report and notes/pending/step982_IDEAS_ROWS.md. This task did not edit the shared ledger, README, AGENTS or research map. The long job was checked read-only and was left running. No private fixture, historical Eye answer, game, login, global install, social post, other-clone write, other-process intervention or settings change occurred. The first 978 source-file display included extra protocol fields before filtering; subsequent source processing returned metadata only, and no 978 solver or fitted-result file was opened.

Bulk sources, inputs, answers, outputs, seals and full ledgers remain ignored. GENERATED_MANIFEST982.json commits the SHA and size of the per-file manifest covering 376,018 generated files and 1,033,297,008 bytes. No executables or bulk plaintext dumps were committed.

Execution commands used /Users/vycdev/eyeloop/venv/bin/python with PYTHONDONTWRITEBYTECODE=1. Setup/freshness/freeze were followed by a pushed freeze, m68c982_run.py, m68c982_sourceaudit.py, m68c982_adjudicate.py, m68c982_adjudicate.py eyes, m68c982_recount_final.py, m68c982_close.py and m68c982_finalize.py. The original frozen source IDs/hashes and seeds define archive replay; a new freshness selection is a new experiment. RESOURCES982.json pins runtime versions; PINS982.json and FREEZE982.json pin historical sources and binaries.

NEXT: Price the unrun B2/A30 menu cell with a fresh synthetic-only pilot using the unchanged 980 menu and S*.
