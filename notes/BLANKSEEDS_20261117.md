# BLANKSEEDS — step 1368, lane 3

**Short seeded restarts did not decode either pilot.** Readable synthetic Finnish **fi0 was recovered exactly by language order**, at its first certificate (**39.22 s**), and remained uniquely accepted through 960 s. English en0 produced no text. These are L1249 29-card practice messages: supplied readers, **449/1,027 known characters**, all 27 rows and 29 names blank; the model forces row 0 to identity. No fresh-gate or Eye credit.

|Arm|Plant|Distinct texts|Wrong-position neighbourhoods|Best correct / accuracy|True text|Accepted / decoder|
|---|---|---:|---:|---|---|---|
|seeded|en0|0|0|none|no|0 / none|
|seeded|fi0|214,382|12,438|992/1,027 (96.59%)|no|0 / none|
|lm|en0|0|0|none|no|0 / none|
|lm|fi0|24,496|21|1027/1,027 (100.00%)|yes|1 / accepted|
|control|en0|0|0|none|no|0 / none|

Seeded: eight frozen seeds ×120 s per plant. Language order: one 960 s call per plant. Control: unchanged 1367 binary/order, 960 s on en0. Historical fi0 control is 120 s, 24,574 texts, 984/1,027 best, 0 accepted; it is not an equal-time control. Decoder selection deduplicates all texts within an arm: exactly one accepted text selects, two or more abstain, zero means none. Neighbourhoods group by identical wrong-position sets. Every searched witness independently passes exact L1249 legality and all-nine physical re-encryption; per-text accuracy, suffix mean and verdict are in pinned ignored CSV files.

**Correctness:** all three seeds and language order exhaust the seven-card toy to the same **one physical text** as the unchanged/new 1367 enumerators (original 23 prefix keys, 22 invalid suffix trajectories; 102,966 independent toy candidates from the preserved 1367 oracle). Default solution order is identical. Four dev known-key round trips and four C++/unchanged-Python rule comparisons pass; each nonempty search call/arm is sampled against that same rule. The saved wrong text reproduces **−2.730923846836**, rejected against **−2.46**. Used dependencies and LM tables match 1367 pins; the protected portfolio directory was not opened, so its recorded a2b702ed6 FREEZE hash is inherited, not newly verified.

**Five-line diagnosis (historical 1367 fi0 witnesses; dev only):**

1. All 24,574 historical fi0 texts: 39 positions always wrong (zero-based concatenation): 849, 858, 863–871, 873–879, 881–887, 889–900, 902, 905.
2. Positions ever wrong: 48; all lie in 849–913; exact set in DIAGNOSIS.json.
3. Rows always different from the true key: 2, 5, 6, 16, 22, 25; ever different: 1, 2, 5, 6, 16, 22, 23, 25.
4. Names different from the true key: none in any of the 24,574 witnesses.
5. First true-key departure in the default first-certificate path: depth 85 (root 0), forward row 5, cell 0: advance-adjusted value 1 instead of 19. No parameter is set by this open-answer diagnosis.

**Stage 2: DEV_FAIL; 1/4 correct decoder outputs.** All three calls received 960 s. en1: no certified text; 0 accepted, decoder none; fi1: best 944/1,027 (91.92%), 87,411 texts / 1,032 neighbourhoods; true text absent; 0 accepted, decoder none; null_en0: no certified text; 0 accepted, decoder none. **Stage 3 not triggered:** the three-of-four condition failed. No fresh handoff or fresh cases.

The language order scores newly fixed suffix letters with the input-only frozen table; ties prefer the cyclic shift baseline, then ascending values, when no letters become fixed. Seeded search randomizes MRV ties and each branch value. Branching, physical legality and exact text blocking otherwise stay unchanged. New arms use compact binary witness logging; the unchanged control uses its original JSONL logging. Recording overhead therefore differs and all work is charged to its own cap; no isolated ordering speed claim is made.

Start **2026-11-17T11:24:02Z**; report checkpoint **8418.0/10,800 awake seconds**. Minimum checked free disk **74.39 GiB**; one numerical worker/thread; **67/67 children reaped**, including the corrected initial grader build failure. No child is left running. Stage checkpoints, source/binary pins, corrections, call summaries and regeneration protocol: `results/blankseeds_1368_20261117/`. Bulk is under ignored `generated/bs1368`, with SHA-256/size manifest. No Eye input, protected fresh plants, private fixture, other-clone writes, shared ledgers, external posting, contacts, package installs or system changes.

NEXT: Run an oracle ladder supplying names or rows separately on en0, en1 and fi1 to isolate the full-blank search bottleneck.
