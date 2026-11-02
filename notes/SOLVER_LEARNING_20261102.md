# Learning short-swap solver — step880, lane1

No readable text appeared on a null. 0 all-action null cases ran; the fresh-null stage is conditional on both all-action pilots passing. No Eye input entered any stage. The first-match label is **SPEED_ONLY**; family weights stay unchanged, recovered Eye key bits stay **0**, and no recovery gate was drafted or run.

Start **2026-11-02T04:36:40Z**, four-hour deadline08:36:40Z; UTC elapsed charged as awake on this never-sleeping Mac. Serial single-thread solver children, at most two compute workers. Clock checkpoints and exact stage budgets are in the compact receipts. Labels, independent bank and origin were supplied; those components still leave 471.94 nominal bits outside this capability test. Source is the inherited 537-class order-three Gibbs construction, folded A27 Finnish, not untouched prose.

P is the unchanged step 874 solver. PI uses incremental card masks and a reversible cache trail. PIN adds hand-built action-image nogoods, unit domain deletion and non-chronological backjumps; conservative cut reasons are minimized by fresh conflict replays. PINR/restarts were not built. No primary arm used language or equalities. See [engineering log](../results/solver_learning_20261102/ENGINEERING_LOG.md).

## Anchors, finite validation and controls

P matches all eight historical k2/k4 traces. The one capped k4 row uses the historical 945-node boundary for deterministic replay; its independent 90-second run reached 1,009 nodes. PI matches P node for node, including masks/cuts, conflicts, branch counts, selected keys and plaintext on completed anchors and all five fixed-boundary censored traces. Wall-censored counts are not asserted machine-independent.

|plant|k|nodes|Pseconds|PIseconds|speed ratio|
|---|---|---|---|---|---|
|unlock0|2|7|2.829070|0.225445|12.55|
|unlock0|4|7|2.865280|0.138467|20.69|
|unlock1|2|8|1.719490|0.098710|17.42|
|unlock2|2|15|5.803100|0.463962|12.51|
|unlock2|4|34|11.654000|0.533370|21.85|
|unlock3|2|13|2.843640|0.302686|9.39|
|unlock3|4|61|14.382900|0.639262|22.50|
|unlock1|4|945|91.461300|2.483520|36.83|
|unlock0|8|545|93.180600|1.970850|47.28|
|unlock1|8|561|91.814400|2.078760|44.17|
|unlock2|8|369|91.015900|2.631450|34.59|
|unlock3|8|497|90.267000|2.123920|42.50|

Eight fresh tiny catalogues each exhaust 1,575 legal candidate images. P,PI,PIN retain exactly the independent key sets and distinct plaintexts, including SAT/UNSAT and unused-entry cases; PI also matches P nodes. Legal key counts: [1, 0, 1, 1, 144, 900, 945, 1575]. All nine runtime fault controls traverse the shared final-label function to FAILED_CONTROL. The initially inert count mutant and counter-only jump-statistics correction are logged; neither changed a scientific value.

## Pilot and fresh unlock curve

|plant|k|P nodes/s|PI nodes/s|PI/P|
|---|---|---|---|---|
|unlock0|4|3.312|46.182|13.943|
|unlock0|8|5.804|281.652|48.525|
|unlock1|4|10.165|337.618|33.214|
|unlock1|8|5.814|330.136|56.784|

|plant|arm|k|status|nodes|seconds|correct / total|matched actions|first witness|
|---|---|---|---|---|---|---|---|---|
|unlock0|P|4|SAT|7|2.1134|1027/1027|25|2.112790|
|unlock0|PI|4|SAT|7|0.151573|1027/1027|25|0.150622|
|unlock0|PIN|4|SAT|7|0.137418|1027/1027|25|0.135914|
|unlock0|P|8|UNKNOWN|529|91.1397|177/226 traced; no complete text|None|>90 (censored)|
|unlock0|PI|8|UNKNOWN|25393|90.1572|160/228 traced; no complete text|None|>90 (censored)|
|unlock0|PIN|8|UNKNOWN|192|90.0632|180/223 traced; no complete text|None|>90 (censored)|
|unlock1|P|4|UNKNOWN|929|91.3919|70/105 traced; no complete text|None|>90 (censored)|
|unlock1|PI|4|UNKNOWN|30401|90.0455|66/138 traced; no complete text|None|>90 (censored)|
|unlock1|PIN|4|UNKNOWN|495|90.0208|62/120 traced; no complete text|None|>90 (censored)|
|unlock1|P|8|UNKNOWN|529|90.9885|70/135 traced; no complete text|None|>90 (censored)|
|unlock1|PI|8|UNKNOWN|29745|90.0991|77/151 traced; no complete text|None|>90 (censored)|
|unlock1|PIN|8|UNKNOWN|237|90.0611|81/148 traced; no complete text|None|>90 (censored)|

Pilot passed=True; maximum k = 8 PI/P nodes-per-second ratio=56.784. Fresh UNLOCK: {'P': 4, 'PI': 4, 'PIN': 4}. Zero means below the first measured k = 4 rung, not a proved zero-information boundary. Censored times remain censored; no growth law is fit.

|plant|arm|k|status|nodes|seconds|correct / total|actions / unknown matched|first witness|pass|
|---|---|---|---|---|---|---|---|---|---|
|curve0|P|4|SAT|26|5.63073|1027/1027|27 / 4|5.630230|True|
|curve1|P|4|SAT|7|4.3038|1027/1027|26 / 3|4.303000|True|
|curve2|P|4|SAT|36|9.16376|1027/1027|27 / 4|9.162900|True|
|curve3|P|4|SAT|27|7.92275|1027/1027|25 / 2|7.922160|True|
|curve0|P|8|UNKNOWN|369|92.8967|80/106 traced; no complete text|None / None|>90 (censored)|False|
|curve1|P|8|UNKNOWN|385|92.5299|103/185 traced; no complete text|None / None|>90 (censored)|False|
|curve2|P|8|UNKNOWN|641|90.1635|138/191 traced; no complete text|None / None|>90 (censored)|False|
|curve3|P|8|UNKNOWN|769|91.6451|351/401 traced; no complete text|None / None|>90 (censored)|False|
|curve0|PI|4|SAT|26|0.390508|1027/1027|27 / 4|0.389651|True|
|curve1|PI|4|SAT|7|0.152987|1027/1027|26 / 3|0.152543|True|
|curve2|PI|4|SAT|36|0.518007|1027/1027|27 / 4|0.517598|True|
|curve3|PI|4|SAT|27|0.285826|1027/1027|25 / 2|0.285326|True|
|curve0|PI|8|UNKNOWN|24961|90.2279|88/183 traced; no complete text|None / None|>90 (censored)|False|
|curve1|PI|8|UNKNOWN|12577|90.1337|104/193 traced; no complete text|None / None|>90 (censored)|False|
|curve2|PI|8|UNKNOWN|24929|90.1|141/217 traced; no complete text|None / None|>90 (censored)|False|
|curve3|PI|8|UNKNOWN|15185|90.1651|349/413 traced; no complete text|None / None|>90 (censored)|False|
|curve0|PIN|4|SAT|26|6.01455|1027/1027|27 / 4|6.013700|True|
|curve1|PIN|4|SAT|7|0.223896|1027/1027|26 / 3|0.222893|True|
|curve2|PIN|4|SAT|36|5.21365|1027/1027|27 / 4|5.212470|True|
|curve3|PIN|4|SAT|27|2.05298|1027/1027|25 / 2|2.051940|True|
|curve0|PIN|8|UNKNOWN|491|90.0182|76/133 traced; no complete text|None / None|>90 (censored)|False|
|curve1|PIN|8|UNKNOWN|176|90.0935|102/160 traced; no complete text|None / None|>90 (censored)|False|
|curve2|PIN|8|UNKNOWN|267|90.0545|141/201 traced; no complete text|None / None|>90 (censored)|False|
|curve3|PIN|8|UNKNOWN|125|90.1|364/380 traced; no complete text|None / None|>90 (censored)|False|

Drops: []. Companion language/equality runs: 0.

## Learning and all-action rung

Nogood length histogram: `{1: 24, 2: 48, 3: 98, 4: 147, 5: 104, 6: 107, 7: 129, 8: 130, 9: 99, 10: 53, 11: 39, 12: 34, 13: 40, 14: 28, 15: 19, 16: 19, 17: 12, 18: 6, 19: 5, 20: 8, 21: 1, 23: 1, 24: 15, 25: 3, 26: 1, 27: 7, 28: 10, 29: 9, 30: 4, 31: 1, 32: 2, 33: 2}`. Backjump length histogram: `{1: 297, 2: 94, 3: 23, 4: 14, 5: 5, 6: 2, 10: 1}`. Length is number of decision levels skipped, counting each initiating jump once. Conflict minimization replays=19452; database hits=8; unit image cuts=1986. Replays consume the same wall budget and can dominate PIN cost.

Best-arm frozen k = 27 pilots: PI, 0/2 pass. Fresh rung successes=0; fresh stage started=False. Failed pilots are diagnostics. No full-key or k = 2 null-survival tautologies were repeated.

|plant|arm|status|nodes|seconds|correct / total|matched actions|first / second witness|
|---|---|---|---|---|---|---|---|
|rungpilot0|PI|UNKNOWN|174561|600.375|64/242 traced; no complete text|None|>600 (censored) / >600 (censored)|
|rungpilot1|PI|UNKNOWN|140961|600.473|78/239 traced; no complete text|None|>600 (censored) / >600 (censored)|

## Effective action bits

All 108 one-letter counts finished; each supplies the other 26 actions. Unused legal matching entries are counted combinatorially, never enumerated as expanded keys. Complete tiny catalogue counts and distinct-plaintext counts agree exactly. Each reported class consists of legal action images admitting a complete exact ciphertext decode; alternative plaintexts can differ. Coverage is under the true key between consecutive reads of each observed card, excluding its pre-first/post-last segments.

|plant|language|all-site coverage|mutable-site coverage|Ebits|censored|
|---|---|---|---|---|---|
|effective0|en|80.0982%|80.3841%|745.725701|0|
|effective1|fi|64.5694%|64.1975%|551.321759|0|
|effective2|en|78.7595%|78.3265%|717.266973|0|
|effective3|fi|69.3887%|68.7243%|640.957323|0|

E starts from 812.99 nominal action bits and subtracts the sum of one-letter log2 class sizes. **E is coordinate-wise descriptive, not the proved size of the joint class and not bits recovered.** Per-letter occurrence/commit counts, coverage, class size, distinct plaintexts and E are in [E_PER_LETTER.csv](../results/solver_learning_20261102/E_PER_LETTER.csv); the full compact 108-row receipt is [EFFECTIVE.json](../results/solver_learning_20261102/EFFECTIVE.json).

## Scope, validation and unbuilt follow-ups

All 29 selected completed outputs passed unchanged physical867.py re-encryption, separate full-deck decode and a second character recount. Fresh UNLOCK and final label were rebuilt once from sealed rows. Seals precede grading; this is procedural answer separation, not OS-enforced agent blinding. No raw Eye read/hash/fit, private fixture, historical Eye answer, game, login, contact, external research post, global install, unrelated process intervention or settings change occurred. Public K0 synthetic control data were read only from the exact allowlisted bridge packet. All writes/temp/cache stay in this clone.

Post hoc: the k ladder,98% threshold, 3/4 rule, 10× speed test and E measure were written after step 874; incremental cache representation, replay-minimized explanations, deterministic capped-node replay and engineering counter repairs were current implementation choices. Pilot/main settings and seeds were fixed before the fresh main plants existed. No capability label supplies Eye evidence.

Unbuilt follow-ups (none started): (1) dependency-local explanations that avoid fresh replay minimization; (2) finite joint action-class counting across two or more rare letters; (3) restart/activity ordering PINR with the same exact catalogue controls; (4) sparse matching-edge propagation with independent complete retention audit.

NEXT: Replace full conflict replay minimization with dependency-local reasons, then repeat the same synthetic pilot before any larger campaign.

Full fixed-point audit: paired fingerprints of every action assignment, domain, decoded prefix and branch query agree after every propagation call on eight complete tiny catalogues and all four full-size k = 4 anchors, including the 945-node capped replay. Production sources are unchanged by the tracing adapter.

No arm reached the predeclared companion trigger of UNLOCK 12, so language/equality search starvation is not resolved by this step.
