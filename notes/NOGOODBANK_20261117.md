# NOGOODBANK — step 1381, lane 2

**Readable synthetic Finnish text appeared: FI0 and the repaired FI_a control both return 1,027/1,027 correct. EN_a returns nothing. Root probing plus learned nogoods therefore fails the required combined recovery result; no fresh handoff was written.** Q25_EN_a remains unmeasured: its frozen bank and original row-seed packet are outside the read allowlist. An allowed compiled builder exactly round-trips the known EN_a bank, but cannot recreate Q25 without those seeds. No replacement bank or fresh plant was used.

Stage 0 PASS: both flags off reproduce the 1370/1380 hashes **5873614511006402548** at 29,313 oracle expansions and **14788374932173552129** at 1,345 EN_a expansions; the 60-second oracle best also matches. All four toy modes equal brute force over 102,966 keys: 15 texts/15 keys. Four known-key controls pass 36 messages/4,108 characters across all nine lengths. Oracle probing preserves every true row and checked cell; both flags return 1,027 correct in 60 seconds. The deleted-row bank abstains in 60 seconds. The corrected changed-emission control is UNSAT at the ordinary root; a separate legal-row control removes 83/83 analytically impossible toy rows by probing while preserving the true row.

|Probing bank|Input → root → final rows|Extra removed|Key/name values before → after|Rounds / worker s / end|Fixed plaintext chars|
|---|---:|---:|---:|---|---:|
|MAIN_EN_a|16025 → 12417 → 12090|327|18972 → 18467|5 / 904.2 / FIXPOINT|385 → 385|
|MAIN_FI0|16372 → 13510 → 5117|8393|18524 → 6449|2 / 190.9 / FIXPOINT|385 → 866|
|MAIN_NULL|16025 → 12417 → 12090|327|18972 → 18467|5 / 795.5 / FIXPOINT|385 → 385|
|FI_a38_REPAIRED|82118 → 47658 → 4994|42664|14582 → 6231|2 / 113.3 / FIXPOINT|385 → 980|

Value counts start after ordinary propagation and cover forward action rows plus Q; fixed plaintext includes the 385 supplied characters. All banks reached fixpoints. Every true row and all 8,555 checked key/trajectory values survive in each plant. Stage-wide outputs were sealed before grading.

|Decode, 1,200 s each|Failures / NG prunes|Nodes / nodes/s (1376)|Frontier / depth|Texts / best,worst correct|Return / S gap /1360 score,pass|
|---|---:|---:|---:|---:|---|
|MAIN_EN_a (CAPPED)|266 / 301|639 / 0.53 (29.61)|75 / 108|0 / —|abstain / — / —|
|MAIN_FI0 (CAPPED)|0 / 0|744806 / 620.67 (14.57)|3912 / 184|2 / 1027/1026|1027 / 0.015238798 / -2.3464/True|
|MAIN_NULL (CAPPED)|250 / 265|589 / 0.49 (30.17)|75 / 108|0 / —|abstain / — / —|
|FI_a38_REPAIRED (CAPPED)|0 / 0|724774 / 603.97 (795.44)|3912 / 195|5 / 1027/1025|1027 / 0.014106607 / -2.0380/True|

All seven certified texts independently pass legal-key, bank/prefix, S recount and exact physical all-nine replay: 63 messages/7,189 characters. Both returned texts are exact. The null is clean by abstention. Rule1360 is unknown-mean order-4 score ≥−2.46; the frozen S gap is **0.00533242767891994**. These are open synthetic development results, with no fresh-gate, Eye or exclusion credit. Rates include expansion hashing and NG bookkeeping; 1376 rates are historical point comparisons.

Nogoods retain exact equality/exclusion restrictions on action-row cells and Q cells because 1370 branches cells. Each failure gets at most 64 deletion replays from the exact root. Global indexed subset checks cut nodes before push/expand; the 200,000-core/512-MiB store caps were not reached. The branch formula, S, priority, frontier-cap formula and accept rule are unchanged; adaptive activity still counts executed propagation failures.

There are **514 cores/566 prunes**, taking **2,375.4 worker seconds** to minimise. EN_a alone spends **1,187.7/1,200 seconds** on minimisation. EN_a's 265 literal-core sizes: **2–4: 21; 5–8: 64; 9–49: 180**, mean **15.53**. Null: **21/64/164** in the same bins, mean **14.50**; FI0/control learn none. Exact distributions and letter-group counts are in the compact receipts. Size-two cell restrictions may be separately feasible but jointly contradictory; large capped cores are not proved irreducible. Every stored core replays to contradiction. None can prune a true EN_a partial state. Its best expanded state under frozen frontier ordering is depth 108, first rejects truth at **depth 14**, and decodes **zero unknown characters**.

Start **2026-11-17T17:47:14+00:00**; closeout checkpoint **4949.4/12,600** measured awake seconds. Tracked children **96/96** reaped, peak **2 workers**, RSS **0.44 GiB**, minimum free **36.32 GiB**. Bulk stays ignored with hashes and regeneration commands. Receipts preserve the corrected negative-control graph, late builder adapter and removed task-owned Python-cache writes. Historical/main pins and shared ledgers are unchanged; no fresh/Eye/private input, other clone, other process or system setting was touched.

NEXT: Test domain-entailment matching and sound unit propagation of the sealed EN_a nogoods, with the same FI0/control/null checks.
