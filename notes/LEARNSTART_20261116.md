# LEARNSTART — step 1339, lane 2

**No learned warm-start gain at 25% known: W 0/4 certified, median final lift +0 characters.** Readable synthetic text appeared only in supplied-key controls. No Eye ciphertext was read, hashed or fitted; no 83-card or owner-gate credit.

The 6,923-parameter, 16-wide one-layer attention net trained on **265,368** fresh nine-body sets. MLX 0.32.4 required an isolated CPU-only build because Metal was unavailable; the end-to-end pilot gave 43.44 sets/s. Every set uses a fresh legal L1249 key, unknown names, supplied readers, and prefixes drawn uniformly from 15–40%. Canonical first-occurrence glyphs, occurrence gaps and reset/position features give exact glyph-renaming invariance.

Two training works and one validation work per language are disjoint from 16 prior plant works plus the actual development texts; titles/provider aliases and 12-grams were checked. 12-word overlaps are zero; shared 12-character fragments are recorded. Validation is 48 fixed 25% sets/language, 37,152 unknown letters each. Percent accuracies:

|Minute|EN net|EN unrelated CT|FI net|FI unrelated CT|
|---:|---:|---:|---:|---:|
|0|4.02|4.36|4.03|4.60|
|10|30.63|14.34|35.85|12.09|
|20|30.34|13.68|36.19|11.97|
|30|30.44|14.11|36.17|11.80|
|40|30.54|14.46|36.16|12.14|
|50|30.72|14.74|36.14|12.14|
|60|30.38|14.26|36.13|12.04|
|70|30.60|14.68|36.18|12.13|
|80|30.47|14.57|36.06|12.20|
|90|30.61|14.50|36.17|12.14|
|100|30.42|14.24|36.08|12.16|
|110|30.49|14.59|36.09|12.24|
|120|30.72|14.76|36.18|12.25|

The unrelated-ciphertext control retains the original prefixes/targets and replaces ciphertext with an independent text/key. Plain greedy 1–4gram continuation from prefixes gives **EN 10.12%, FI 8.27%**. Last 30-minute gains: **EN +0.108 pp; FI +0.011 pp**; neither reaches the owner's 1 pp continuation threshold.

Each C/W call receives 1,200 s including the 333/158-sweep warm path and exact Hungarian/exhaustive legal rounding. W adds frozen network log probabilities to chronological letter scoring. All four selected prefix keys equal C exactly. The four packets are **two ciphertexts × two annealer seeds**, confirmed in both supplied folders.

|Packet|C start→final: characters (names,moves)|W start→final: characters (names,moves)|NN raw|
|---|---|---|---:|
|EN1|374 (17,2)→374 (14,2)|374 (17,2)→374 (14,2)|503|
|EN2|392 (16,2)→372 (16,2)|392 (16,2)→372 (16,2)|503|
|FI1|361 (18,5)→382 (17,5)|361 (18,5)→382 (17,5)|504|
|FI2|367 (18,5)→367 (18,5)|367 (18,5)→367 (18,5)|504|

Characters are out of 1,027 and include 253 supplied letters; names/29, move rows/27 including the fixed identity. All eight keys obey the narrow law; **0/8** re-encrypt every body or certify ≥98%. These counts are invalid projections, not recovered texts. Post-seal NN-chronological rounding gives 374/367 EN and 351/354 FI; it never reaches the 450-character starting-key bar. Wall-time caps match; proposal counts are retained.

GO **False**; no fresh cohort was generated. The development shuffled-ciphertext null preserves supplied prefixes, glyph counts and no-double adjacency: exact decode **False**, valid readable output **False**. Any legal null decode would conservatively fail this control.

Known-key EN/FI round trips, the hand-checked all-a packet (745/745 unknown letters), exact one-hot rounding (29 names, 27 moves), trained checkpoint kill/resume, frozen-net re-evaluation and 9,243 independent physical replay characters pass. Startup archive-I/O overhead 391.24 s was charged to the two-hour clock; endpoint reporting records 7201.65 s. API and seal-label fixes preserve original source/freeze/receipts and do not change weights, scores or trial selection. Completed calls were not repeated.

Long job: **not requested** (curve rule false). Close this 16-wide letter-proposal method with the 1309 key conversion: flat curve and selected starts ≤440; the puzzle family remains open. Data/weights stay ignored under generated/ls1339; all numerical children are reaped. Start 2026-11-16T20:39:52Z; four-hour hard cap; at most 2 numerical workers. Shared ledgers were not edited.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-16|1339|LEARNSTART neural proposal→1309/1283|L1249, p29, A27, names unknown, readers supplied|No new rung: 25% 253/1027 dev 0/4; fresh unrun|2 h training +1,200 s/call; 2 workers|

Receipts: [development](../results/learnstart_1339_20261116/DEVELOPMENT.json), [curve](../results/learnstart_1339_20261116/LEARNING_CURVE.json), [replay](../results/learnstart_1339_20261116/REPLAY.json), [bulk/recipes](../results/learnstart_1339_20261116/BULK_MANIFEST.json).

NEXT: Test exact move-row likelihoods from the shared message resets on fresh 29-card cases with 25% known text.
