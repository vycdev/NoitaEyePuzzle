# BLANKBEST — step 1374, lane 3

**Decoded: fi0, fi1, both exactly. English: no returned text. Null: CLEAN.** These are synthetic development puzzles only. The required stage gate stopped this task; no fresh handoff or fresh run. No Eye input or fresh-gate credit.

|Plant|Returned correct /1,027|Certified texts|First certificate|Frontier pruned|Truth S rank|1360 verdict (accepted)|1368 language-order comparison|
|---|---:|---:|---:|---|---:|---|---|
|en0|none|0|—|no|not seen|none (0)|0 texts; no return|
|en1|none|0|—|no|not seen|none (0)|0 texts; no return|
|fi0 (60s replay)|1027|1|55.983s|no|1|accept (1)|24,496 texts; exact return; first 39.22 s|
|fi1|1027|10,889|1.452s|yes; depth70|1|abstain (10,889)|87,411 texts; best 944; no return|
|null_en0|none|0|—|no|not seen|none (0)|0 texts; no return|

Both English plants had zero certificates in both 900 s arms. The table selects the larger-frontier retries; the budget-dropped fi0 main call uses its marked 60 s replay. The null was retained. `GRADE_*.json` retains every arm, top-S accuracy and pruning details. S ranks cover certified texts only. CAPPED means time-limited; pruning prevents optimum claims.

**Method.** The 1370 source/binary, twelve S files and margin match committed pins. Its existing `-` bank token supplies every legal L1249 row, with row 0 identity. Priority is unchanged. The copy adds top 1,000 retention, per-certificate SHA256/scalar metadata and pruning instrumentation. Default 20,000 states/256 MiB gives an effective 3,216-state cap including trajectory domains; the larger arm uses 100,000/1 GiB. Selection remains top-S certified text, abstaining at gap ≤0.00533242767891994. Recording cost counts against the cap. `RUNNER_CORRECTION.json` documents budget reservation and null grading only; solver pins stay frozen.

**Correctness.** Uncapped seven-card 1370/original, adapted 1374, 1367 and 1368 sets equal one physical text. Four known-key controls pass 36 messages/4,108 characters. Blank fi0 certifies exactly at 55.983 s, S rank 1, without pruning, versus 1368's 39.22 s. Every retained witness passes independent legality, pull/push physical replay and crib checks. Planted and returned legal keys re-encrypt the same full ciphertext, certifying residual equivalence. Recording and budgets differ, so no isolated speed claim is made.

**Verdict.** `{'STAGE0': 'PASS', 'STAGE1': 'GO', 'STAGE2': 'DEV_FAIL', 'STAGE3': 'NOT_TRIGGERED'}`. S-decoder false accepts: **0**. Frozen 1360/A27v3 uses unknown-character conditional 4-gram mean ≥−2.46: one accepted text selects; multiple abstain; zero gives none. Its raw cutoff accepts all 10,889 fi1 texts, including at least 26 below 98% among the retained 1,000; its decoder abstains. Counts cover all certificate hashes; accuracy summaries cover retained texts. Capped failure does not exclude the family.

|Cards|Law|Names / readers|Known fraction|Plants decoded|Budget|
|---|---|---|---|---|---|
|29|L1249|unknown / supplied|7/16 nominal; 449/1,027 actual|2/4 dev; includes fi0 replay|5464.668 s native total; 900 s per arm; 60 s replay|

Start 2026-11-17T14:20:06Z; closeout 6005.4/10,800 awake seconds. One numerical worker; all 31 managed children reaped. Bulk 7,551,278 bytes; manifest includes sizes/SHA256. Minimum free disk 65.99 GiB. Historical pins preserved; no shared-ledger edits, other-clone writes, forbidden/fresh/Eye/job access or external/system actions. Regenerate with `python -B scripts/bfb1374_run.py init`, `stage0`, then gated `stage1`/`stage2`; close with `python -B scripts/bfb1374_finish.py`. Bulk: `generated/bfb1374`; receipts: `results/blankbest_1374_20261117`.
