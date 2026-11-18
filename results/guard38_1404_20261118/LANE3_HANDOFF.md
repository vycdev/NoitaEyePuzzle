# GUARD38 fresh 3/8 gate for lane 3

The input seal contains four independent 29-card L1249 plants and one matched English null. The solver sees 385 of 1,027 letters across nine messages and receives the readers. Card names and moves are unknown. The fixed portfolio runs the original width-20,000 and wider width-60,000 beams concurrently for 1,200 awake seconds each, in that order when pooling. Build each bank once with the 1388 recipe. Score its verified, complete, at-cap certificate union once with R0 and the frozen worst-message guard. Record the planted rows present in the expanded and final banks during grading.

The expected run takes about eight awake hours on two single-thread workers. The frozen ceiling is seventeen awake hours including a thirty-minute grading and closeout reserve. The six builder restarts use 1,200/1,200/1,200/600/600/600 worker-seconds per case, typically about 3,000 awake seconds with two workers. Then come six nested expansions, a root check, conditional repair, parity probing at 1,200 worker-seconds, and the 1,200-second concurrent beams. Conditional repair can add fourteen single-row waves and up to three paired tests. Preserve the six restart caps, expansion settings, conditioning and beam caps when using the outer clock. [Frozen protocol](GENERATION_FREEZE.json) · [Input and answer digests](SEALED_INPUTS.json)

## Lane 3 commands

From lane 3 with the input seal on `origin/main`, use the existing Python 3.12 environment with NumPy and SciPy. The lane 2 path supplies bytes for hash-checked binary and table copies. The adapter uses a fresh ignored `generated/gd1404/long_job` under the launching clone and enforces the 6 GiB disk floor.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/gd1404_job.py preflight /Users/vycdev/code/NoitaEyePuzzle-lane2
/Users/vycdev/eyeloop/venv/bin/python -B scripts/gd1404_job.py run /Users/vycdev/code/NoitaEyePuzzle-lane2
```

Stage, budget-check, commit and push `results/guard38_1404_20261118/JOB_SEALED_OUTPUTS.json` for all five cases. The evaluator command verifies those exact bytes on `origin/main` before opening any answer file. Retain the generated selected witnesses and banks by their sealed hashes.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/gd1404_job.py grade /Users/vycdev/code/NoitaEyePuzzle-lane2
```

Pass when at least three plants have 1,007/1,027 or more correct characters and both legal keys independently reproduce every ciphertext exactly, and the null has a complete endpoint with an abstention. A plant needs a valid guarded return. The evaluator reports exact texts separately and records each bank's planted-row retention. An output or grading-stage failure supplies no gate credit.

## Input inventory

The five files under `results/guard38_1404_20261118/packets/` are `en0.json`, `en1.json`, `fi0.json`, `fi1.json`, and `null_en0.json`. The loader reads `SEALED_INPUTS.json`, `GENERATION_FREEZE.json`, `SELECTION.json`, and `GUARD_THRESHOLDS.json` in the same results directory.

The builder reads the pinned lane 2 binaries `generated/rb1388/search`, `generated/rb1388/banks_tool` and `generated/rb1388/refill`. The wider beam uses `generated/bf1396/refill`. The builder and scorer share `generated/rb1388/lm_en.bin`, `lm_fi.bin`, `S_en.bin` and `S_fi.bin`. For byte parity the manifest also transfers `lm_en.npz` and `lm_fi.npz`. The runtime uses the four `.bin` tables. `GENERATION_FREEZE.json` gives original paths, sizes and SHA-256 for all copies and all source dependencies.

The runtime reads these files under `scripts/`: `gd1404_job.py`, `gd1404_clock.py`, `gd1404_guard.py`, `bp1400_build.py`, `bp1400_run.py`, `rb1388_run.py`, `rb1388_pipeline.py`, `tt1298_child.py`, `tq1283_child.py`, `tq1283_common.py`, `rx1254_soft.py`, `nh1266_soft.py`, `ln1350_run.py`, `lb1370_run.py`, `ng1381_run.py`, `fb1385_run.py` and `mc1383_run.py`. The freeze also pins the native build inputs `tt1298_search.cpp`, `b2_1358_banks.cpp`, `rp1348_names.cpp`, `fb1385_refill.cpp`, `fb1385_support.h` and `bf1396_refill.cpp`. The prepared binaries are the runnable artifacts.

For each case `TAG`, the 1388 builder and 1400 decoder consume the following files rooted at `generated/gd1404/long_job/`. The numbered prefix unions use 1 through 6, the pools use 0 through 5, the repair row indices use 00 through 26, and the parity rounds start at 00 and stop under the frozen probe rule.

- Controller pins and clocks in `receipts/START.json`, `CHILDREN.jsonl`, `POOL_TAG_i.json`, `POOLS_TAG.json`, `BANK_TAG.json` and `PROBE_SEAL_TAG_PROBE.json`.
- Original local copies `inputs/TAG.json` and `inputs/TAG.in`. Each `outputs/fresh_TAG_pooli.*` restart uses `.native_input`, `.soft.txt` for rounding, `.warm` and `.native_output`, ending in `fresh_TAG_pooli.json`. The expansion reads those six JSON keys, `inputs/TAG_unionN.pool`, then the generated `banks/TAG_unionN_d2_deg.bank` and accompanying `.json` counts.
- Conditioning reads `banks/TAG_d2_deg.bank`, `inputs/TAG_SOURCE.txt`, `inputs/TAG_ROOT.txt` and `outputs/TAG_ROOT.json`. On an UNSAT root it can read `inputs/TAG_REPAIR_Knn.txt`, `banks/TAG_REPAIR_Knn.bank`, `outputs/TAG_REPAIR_Knn.json` and its certificate stream. If the single-row sweep has no survivor it can read analogous `TAG_PAIR_nn_nn` files. It uses the resulting `banks/TAG_REPAIRED.bank` when repair ran.
- Probe inputs and outputs use `TAG_PROBE_ROOT`, `TAG_PROBE_Rnn_0`, `TAG_PROBE_Rnn_1` and `TAG_PROBE_Rnn_MERGE`. These are `.txt` packets under `inputs/`, `.json` summaries and `.json.bank` and `.json.domains` under `outputs/`. The merge reads the intersected `banks/TAG_PROBE_Rnn_merged.bank` and `outputs/TAG_PROBE_Rnn_merged.domains`. The final bank and domains are `banks/TAG_PROBE.bank` and `outputs/TAG_PROBE.domains`.
- Both beams use `inputs/TAG_READY.txt`, `banks/TAG_PROBE.bank`, `outputs/TAG_PROBE.domains` and the same language tables. The run creates `inputs/TAG_original.txt` and `inputs/TAG_wider.txt`. Independent verification and R0 read the beam summaries `outputs/TAG_{original,wider}.json` and their `.json.texts.jsonl` streams, plus the same bank, packet and language tables. Certificate streams are ordered original before wider and each counts only complete rows stamped at or before 1,200 seconds.
- Grading alone reads `outputs/TAG_decision.json` for guarded returns, the expanded and final bank, the corresponding sealed packet and `JOB_SEALED_OUTPUTS.json`. It resolves the matching lane 2 evaluator path from the input seal for each plant. The evaluator directory is separate from the lane 3 solver tree. Draw entropy, work bodies and evaluator answers do not enter builder or scorer calls.

[Original/wider portfolio](../bankport3_1400_20261118/PORTFOLIO_FREEZE.json) · [1388 builder](../bankrebuild_1388_20261117/FROZEN_BUILDER_PINS.json)
