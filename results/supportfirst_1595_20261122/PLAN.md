# SUPPORTFIRST29 frozen plan

This whole-text synthetic practice search receives the nine texts, ciphertexts, deck size and floor readers. The solver receives empty reset-name and move clues. Stage 0 replays the published 1577 W4 certificate and the 1592 K1 certificate separately. K1 supplies a historical ceiling. Neither certificate enters a search process. The file guard allows the worker to read only its puzzle packet and its own snapshots in the research data directories of both clones.

## Exact support-first search

A support bit for a letter and post-advance position is true exactly when the letter moves that position. The proposal solver uses dense permutation rows and the W4 or W8 cardinality cap. It initially keeps one read from each message and every adjacent-read arc consequence from the entire packet. Those consequences follow from a deck containing every card exactly once. A proposed vector gives all support bits for every letter. Only that vector passes to the exact checker.

The checker loads a full prefix trie of bit decks. Each move advances one position and applies its known letter's row. W4 uses the 1588 route with four sorted endpoints and exact derangement choices. W8 uses up to eight sorted endpoints with a matched row and column for every active endpoint, an empty route for inactive endpoints and false diagonal entries. The exact transport copies untouched positions and gathers, routes and places every active endpoint. A reset permutation and all known emissions complete the checker. Adjacent, short-return and straight-path clauses follow from the same dynamics.

If the checker rejects a vector, negate its failed assumptions to obtain a clause over support bits. Both encodings refer to the same post-advance positions. An unanswered check adds no clause. After 20 refutations or 30 awake seconds of initial solving, whichever comes first, rebuild the proposal solver with the first min(135, length − 1) reads of each nonempty body and the same full adjacent consequences. Translate every learned clause to the new support variables. Both proposal formulas are relaxations, since every exact key supplies their reset, row and deck assignments. Both preserve all exact supports. The exact checker, replay and exclusion of only refuted supports give sound acceptance and exhaustive rejection when either solver finishes. The strengthened proposal keeps 1,018 of 1,027 reads on these packets and can itself dominate the runtime.

Use CaDiCaL through the pinned Python-SAT environment, proposal seed 1409, checker seed 1595 and toy seed 1595007. Use 4,096 conflicts per proposal slice and 240 per checker slice, with the recorded decision budget. All runs get one one-thread solver child at a time. Use the 1591 allocator environment, minimum 7 GiB free plus inactive memory and 6 GiB disk at launch, and the 6 GiB RSS watchdog. The cap measures CLOCK_UPTIME_RAW including construction, with 300 seconds reserved for closeout. The parent reaps only its child.

## Stages and verdicts

| Stage | Packet and condition | Awake cap |
| --- | --- | ---: |
| 2 | 1577 W4 29 English full plant | 600 s |
| 2 | Its pinned suffix shuffle | 300 s |
| 2 | When needed, initial-projection diagnostic on that plant, ending after 20 proved wrong supports | 600 s |
| 3a | 1577 W8 29 English full plant | 1,800 s |
| 3b | 1592 W4 33 English full plant | 1,200 s |
| 3c | 1577 W8 29 Finnish full plant if time allows | 1,800 s |
| 3 | Its own pinned suffix shuffle for each certified plant | 600 s each |

Use the exact packets and shuffle pins in STAGE0.json. The 1577 plant seeds are W4 English 1577401 and W8 English and Finnish 1577801 and 1577802. Their shuffle seeds are 1577411, 1577811 and 1577812. The 1592 plant and shuffle come from the pinned 1584 open English 33-card generator. No new plant generation or answer read is needed.

Stage 1 checks both proposal versions against the full brute-force key sets at 5, 6 and 7 cards under each width, including impossible cases. The new search must also certify the full Stage 2 plant in development. Stage 2 repeats at its fixed cap. A certificate must replay all 1,027 characters by encryption, ciphertext-driven decryption and backward transport. The Stage 2 plant and silent shuffle gate Stage 3. Measure at least 20 proved wrong supports in the pilot or the diagnostic. Count one checker call per proposed vector and one blocker for each failed-assumption clause. Report median awake and CPU refutation time and clauses per minute. A diagnostic may exclude a found certificate's support to keep measuring. It has no role in Stage 3.

Stop after a failed pilot with SUPPORT-PILOT-FAIL or failed pins with STAGE0-FAIL. A shuffled certificate or failed physical replay triggers a soundness alarm and stops the sequence. Give SUPPORT-READS-W8 for certification of Stage 3a and SUPPORT-READS-33 for Stage 3b. Both labels can apply. Use SUPPORT-CAPS when neither certifies and give the individual run statuses. Budget drops in order are 3c, the 3b shuffle, then the 3a shuffle. The 3c reservation includes its possible shuffle. Individual UNSAT outcomes are distinct from caps. These known-text cases have zero recovery-gate credit.

Reproduce with the listed virtual environment and pinned local packets by invoking `scripts/sp1595_run.py pilot` and then `scripts/sp1595_run.py main`. The driver reads START.json and will resume existing compact receipts. A fresh timed replay needs new run and receipt directories and a fresh awake-clock origin. Run `scripts/sp1595_run.py toys -1` and `scripts/sp1595_run.py toys -135` to repeat the two toy comparisons.
