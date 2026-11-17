# BANKREPAIR — step 1376, lane 2

**Readable certified synthetic plant text appeared.** Complete-bank plants pass 0/3; repaired FI_a 3/8 passes; both nulls clean. No fresh handoff; nothing fresh run.

|Run|Returned correct /1,027|Search|Certified texts|First cert s|Frontier peak|Truth S rank seen|Wrong ≥98%|
|---|---:|---|---:|---:|---:|---:|---:|
|MAIN_EN_a|abstain|CAPPED|0|—|98|unseen|0|
|MAIN_FI0|abstain|CAPPED|0|—|54|unseen|0|
|Q25_EN_a|abstain|CAPPED|0|—|178|unseen|0|
|MAIN_NULL|abstain|CAPPED|0|—|98|unseen|—|
|FI_a38_REPAIRED|1027|CAPPED|382|3.552|3912|1|15|
|FI_a38_NULL_REPAIRED|abstain|UNSAT|0|—|0|unseen|—|
|FI_a25_REPAIRED|abstain|CAPPED|0|—|96|unseen|0|
|EN138_REPAIRED|abstain|CAPPED|0|—|112|unseen|0|

All four Stage 1 calls used 1,200 s: 0 certified texts, 0 frontier states pruned. The repaired FI_a 3/8 return has S gap 0.014106607; all 382 retained certificates independently replay.

Stage 0 PASS: four known-key round trips check 36 messages/4,108 characters; EN1 oracle truth is certificate 1 at 0.613 s. The toy deletes EN1 letter23's true row, then relaxes only23: removed-bank truth unseen; repaired return 1027/1,027; toy PASS. Stage1 runs regardless of diagnostics.

L1249 enumeration has **78,562** rows before the no-repeat reader restriction: identity + 2×C(29,3) + 3×C(29,4). Legal per-letter sets contain row0=1, row14=68,356 and each other nonfixed row=756. Every dev witness row lies in its legal set; this is a code check only. Frozen1370 binary SHA256 `7f0565105007edd5cca9065d039035c61aba3acb4c29142e94544ac5c52b38aa`, S, priority, 20,000-state/256-MiB limits and gap **0.0053324276789199401** remain unchanged.

|Repair bank|Root|Sweep UNSAT / certificate / capped|Selected letters|True missing|Contains missing|
|---|---|---|---|---|---|
|FI_a38|UNSAT|26 / 1 / 0|[14]|[14]|True|
|FI_a38_NULL|UNSAT|27 / 0 / 0|[]|null|None|
|FI_a25|CAPPED|0 / 0 / 27|[0, 10, 20]|[14]|False|
|EN138|CAPPED|0 / 0 / 27|[11, 15, 17]|[23]|False|

Each sweep uses only ciphertext, supplied prefixes/readers and row banks. All 27 single-letter relaxations receive 60 s each, including fixed identity letter0 (a no-op). Non-UNSAT letters are retained; when there are more than three, certificate time takes priority, then smallest frontier peak, then letter index. Non-UNSAT roots offer certificate probes rather than an UNSAT discriminator. Each selected-set decode receives 1,200 s. Selection and all outputs in that repair are sealed before grading; the complete Stage1 is also sealed before grading.

Every returned plant witness independently passes legality, bank membership, supplied-prefix checks, S recount and physical all-nine re-encryption, certifying every residual as ciphertext-equivalent. All native certificates physically replay; independent batch checks cover retained witnesses (at most 1,000/call). S ranks and wrong-text counts cover only enumerated texts; a cap remains CAPPED/UNKNOWN, with no family rejection. Neither null produced certified text, so the frozen A27v3 readability check had no text to assess. These are open synthetic dev cases, with no fresh-gate or Eye credit.

|Cards|Law|Names / readers|Known fraction|Plants decoded|Budget|
|---|---|---|---|---|---|
|29|L1249|unknown / supplied|385/1,027 (3/8);253/1,027 (25%)|complete-bank 0/3; repair3/8 1/1|12078.728 native worker-s;≤15,000;≤2 workers|

Start 2026-11-17T14:34:39+00:00; close 8450.8/12,600 measured awake seconds. 127/127 children reaped; minimum free 65.23 GiB; bulk 166.56 MiB (<10GiB). Historical pins preserved; only task-owned paths written. No shared-ledger edits, fresh/Eye input, other-clone/job writes, install, external post, game, process intervention or system change.

NEXT: Trace the frozen best-first decoder’s true path on the complete EN_a3/8 bank to locate the first search bottleneck, using open dev data only.
