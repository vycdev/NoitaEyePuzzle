# BANKRETRO — step 1387, lane 2

**Unknown: the requested builder-bank recovery comparison could not run. Stage 0(e) failed because all five pinned 1362 banks are absent from the allowed lane-3 bulk directories. No new readable text appeared.** This is a missing-input result, not a decoder failure or a 0/4 recovery result.

The dependency check ran first. All five surviving input packets match the hashes and byte counts in the 1372 worker seals. Each has exactly `a`, `ciphertext`, `crib`, `language`, `n`, and `readers`: 29 cards, 27 unnamed symbols, nine messages, 1,027 characters, and 385 supplied characters. No answer fields occur. However, none of the five `generated/b2_1358/banks/<tag>_d2_deg.bank` files exists in `/Users/vycdev/code/NoitaEyePuzzle-lane3`. Their five original `<tag>.pool` row-seed files and all 50 saved builder components are also missing. The allowed `generated/bf1362` directory contains only unrelated lifecycle smoke banks, not these five banks. Local lane-2 b2 banks are older development cases, not substitutes.

The builder implementation exists: `b2_1358_banks.cpp` expands a supplied row-seed pool into a bank. Its original pools are missing here. Running a new timed source search would create replacement banks and would not establish equality to the receipt-pinned originals. No replacement was made and no other clone outside the task allowlist was accessed for recovery. Exact expected hashes, file sizes, missing component paths and packet pins are in [INPUT_AUDIT](../results/bankretro_1387_20261117/INPUT_AUDIT.json).

Per the explicit “Stage 0 FAIL: stop and report” instruction, checks (a) expansion replay, (b) seven-card brute force, (c) known-key round trips, and (d) saved-1378 R2 reproduction were **not run after this prerequisite failure**. No correctness-pass claim is made. Stage 1's four-set R2 regrade and its 27-set calibration verification were not run; [RULE_CHOICE](../results/bankretro_1387_20261117/RULE_CHOICE.json) records **no rule selected**. The historical R2 result is not new validation.

|Requested Stage 2 order|Certificates / return|Diagnosis|
|---|---|---|
|FI_c|unmeasured|Required pinned bank missing|
|EN_b|unmeasured|Required pinned bank missing|
|gate_null|unmeasured|Required pinned bank missing; null verdict unknown|
|EN_c|unmeasured|Required pinned bank missing|
|FI_b|unmeasured|Required pinned bank missing|

No repair, probing, decoding, certifier, answer opening or grading occurred. Truth-row coverage, truth S rank, best/worst accuracy, residual equivalence and all-nine replay are therefore unmeasured. Stage 3 was not triggered; no fresh-gate freeze, handoff, smoke job, cost estimate or long-job request was produced. No gate, Eye-run or family-exclusion credit accrues.

Start: **2026-11-17T20:50:18Z**. The research stop checkpoint was **174.19 seconds** into the 12,600-second cap; the short pre-audit interval is conservatively included from the first UTC record, with subsequent checks using `CLOCK_UPTIME_RAW`. Initial free disk was **82.02 GiB**. Zero numerical children were launched, so none remained to reap. Task writes are confined to the authorized paths; shared ledgers, other clones and historical pins are unchanged. No Eye, private fixture, unopened plant or game data was read or hashed.

Tracked number: **2026-11-17 | 1387 | input-only repair + root probing + frequency arm A | L1249, names unknown, 29 cards | 3/8 | builder-made dev result UNMEASURED (0/4 attempted; null unmeasured) | 1,200 s per decode planned; 0 decoder seconds executed.**

Audit reproduction and restoration instructions: [REPRODUCE](../results/bankretro_1387_20261117/REPRODUCE.json). Restore the five original banks and verify their recorded hashes before retrying BANKRETRO.
