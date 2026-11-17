# ENGLADDER — step 1378, lane 3

**Diagnosis C: unscored priority plateau and depth tie starvation. Stage 3 decoded: en0, fi0; English en0/en1: 1/2.** Synthetic development puzzles only; no Eye fit or fresh-gate credit.

**Correctness.** The 1374 source/binary, twelve S tables, margin and 1368 inputs match committed pins. Seven-card set equals 1374's one text; true rows with original partial names certify truth; one wrong legal row is UNSAT. Four known-key controls pass 36 messages/4,108 characters. Both 60 s tracker-on/off replays stop at first exact certificate after 1,566 identical expansions; full-domain/depth SHA256 agrees. Truth affects logging only. `TOY_PLANTED_CORRECTION.json` records replacement of an equivalent toy witness by the regenerated planted key; both checks pass. A pre-run receipt timestamp error was fixed before any decode call. CAPPED denotes a time limit.

**Diagnosis (300 s each).** English: 7,208 popped states, depth 118, frontier peak 80, no pruning/certificates. All 7,207 logged branches score **zero** unknown characters; popped priorities equal −3.5. Truth waits at depth 32, ranks 2–50; mean propagated binary children 1.008. Finnish: 163,413 states, depth 205, frontier 3215, 127,375 discards; mean children 1.999. Its first scored expansion is node 243/depth 85 (511 unknowns); truth completes at depth 93/node 1566 (578 unknowns), inferred from the identical first-certificate replay and frontier logs. Two texts certify; truth returns exactly, S rank 1, gap 0.016926. The smallest observed root row set outside fixed row 0 is 310 English versus 19 Finnish. Per-letter counts/legal rows and per-depth branch/frontier/rank tables: `DIAG_*.json`/`DIAGNOSIS.json`; definitions/limits: `SCHEMA.json`. This diagnoses these plants, not English or the law generally.

**Oracle ladder (300 s caps; all outputs sealed before grading).** Names means all 29 card names; top/least rows are chosen by true unknown-letter frequency, alphabetic tie-break, including row 0. Diagnostic only; no rung earns decode credit.

|Rung|Returned correct /1,027|Certificates|First cert s|Truth S rank|1360 verdict (accepted)|
|---|---:|---:|---:|---:|---|
|en0_names|1027|17|6.357|1|abstain (17)|
|en0_top3|1027|17|4.747|1|abstain (17)|
|en0_top7|1027|19|0.815|1|abstain (19)|
|en0_top13|1027|19|0.750|1|abstain (19)|
|en0_least7|1027|1|23.041|1|accept (1)|
|en1_names|none|0|—|not seen|none (0)|
|en1_top7|abstain|10,103|2.226|3|abstain (10,103)|

en1's top-seven-row best text is 1,024/1,027; its 0.002155 gap forces abstention. The 300 s limits are caps; that rung ends with a pruned frontier exhausted at 104.832 s.

**One frozen input-only change:** Branch observed letters by descending frequency in the 449 supplied characters, with MRV within a letter; retain original name and needed-cell suffix branching after those rows are fixed. Frequent rows help both plants in the oracle ladder, but rarity is not uniquely isolated; this uses the requested fallback. The estimate uses supplied text only. S, legal rows, physical propagation, final selection and the ≤0.00533242767891994 margin stay frozen. No truth file or oracle component enters Stage 3. `STAGE3_FREEZE.json` pins source/binary/settings and the pre-run note. The observation flag changes the 256 MiB effective frontier from 3,216 to 3,215 states; neither English diagnosis nor the non-pruning replay hits it. This is not an isolated speed comparison.

|Stage 3|Returned correct /1,027|Certificates|First cert s|Truth S rank|1360 verdict (accepted)|
|---|---:|---:|---:|---:|---|
|en0|1027|42|515.766|1|abstain (42)|
|en1|none|0|—|not seen|none (0)|
|null_en0|none|0|—|not seen|none (0)|
|fi0|1027|2|59.128|1|abstain (2)|

Null: **CLEAN** under frozen A27v3 (unknown conditional four-gram mean ≥−2.46 is readable). S decoder false accepts: **0**. The 1360 rule accepts exactly one text, abstains on multiple, and returns none on zero; raw false accepts among retained Stage 3 texts: 0. Every retained key passes independent legal pull/push re-encryption, all nine messages and all known characters. For plants, both the planted and returned keys reproduce identical ciphertext, certifying every residual difference. An abstention fails recovery; pruning/time caps prevent optimum or family-exclusion claims. No fresh handoff is produced because en1 fails.

|Cards|Law|Names/readers|Known fraction|Plants decoded|Budget|
|---|---|---|---|---|---|
|29|L1249|unknown/supplied|7/16 nominal; 449/1,027 actual|2/3 Stage 3 dev|900 s/case; 6138.671 s total solver; one worker|

Start 2026-11-17T16:07:33+00:00; audit 6822.0/12,600 awake s. Minimum free disk 36.62 GiB; bulk 420,532,186 bytes (<8 GiB), with hashes/sizes and exact inputs under `generated/el1378`. All 28 managed children reaped. Historical/read-only pins preserved; no shared-ledger, protected-job, other-clone write, fresh plant or Eye access. Replay command and prerequisites: `results/engladder_1378_20261117/REPRODUCE.md`; replay writes stay isolated under `generated/el1378/replays/`.
