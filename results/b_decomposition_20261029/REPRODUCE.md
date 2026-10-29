# Reproduce step93 b decomposition

Use the delivered commit in a fresh lane1 checkout, Python3.12 with NumPy/SciPy and Node. The original start is2026-10-29T11:07:11Z; the original frozen protocol SHA is`639e6985970a2c3513028656f9192efcd88323dbd354c5f8475668f8caf759b6`. Do not overwrite these original receipts or historical fixtures. To rerun, use a separate clone/output copy and re-anchor START/CLOCK_BASE for the new run before freezing; keep the original definitions, budgets, namespaces and decisions. A rerun that changes source bytes has different pins and must say so.

The exact frozen code/input pins are in PROTOCOL.json; actual synthetic read paths and lane2 read-only hashes are in PROVENANCE.json. The nine pinned public books must be available at their named paths under this clone. Set NOITA_DATA_ROOT to this repository. No download or installation was needed here. The step82 saved fixtures are at `results/card_redteam_20261029/generated/checkout/results/card_redteam_20261029/generated/fresh_packets.jsonl` and `fresh_scored.jsonl`; ORACLES.json gives their full-file byte counts and SHA values authenticated against the committed historical manifest. Recreate missing step82 fixtures with that run's published commands, never with the new sampler or altered seeds. No historical Eye plaintext answer is needed.

The lane2 read-only files are `results/marathon8b_20261029/FINGERPRINT_CARD_V2.json`, `results/route_lock_followup_20261029/{PROTOCOL.json,worker.cjs}` and `scripts/marathon8b_encoders_20261029.cjs`. Current lane1 codec bytes match lane2. The actual source is the unchanged step76 `totalEye(trial,.6)` in `scripts/mixing_dial_confirmation_20261029.cjs`, with SAMPLER.diff pinned. No use of the lane2 route-lock worker is required for new generation; its code is evidence of the exact S01 import.

From the root, in order:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b_decomposition_20261029.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b_decomposition_20261029.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b_decomposition_20261029.py pilot
```

STOP if the oracles fail. STOP with “too weak to tell” if PILOT.json has an empty proceed list: no main or Eye command. The binding pilot is two-sided asymptotic MW with continuity/tie correction, Holm across six primary components, adjusted p<.01 and the same nonzero raw median direction as b. The original proceed list is C5/C6; this is an outcome, not a hard-coded selection.

For a passing pilot:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b_decomposition_20261029.py main
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b_decomposition_fix_allocation_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b_decomposition_20261029.py eye
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b_decomposition_20261029.py validate
```

The correction command is **required before Eye** because the sealed original generator uses a256-schedule prefix for the128 S01 packets. The driver preserves the original file and original summary, selects S01 membership only from frozen balanced(base,128), completes the22 missing EN packets, retains the22 surplus FI packets as ignored audit artifacts, and recomputes the same frozen analysis. It changes no model/statistic/key/source/gate or m8/full packet. The final six cohorts are balanced and cover all9books. Retained bulk contains854 distinct new packets, of which832 are analyzed, plus16 seed replays. The manifest includes original and corrected files, completion/replay jobs, IO receipts, logs and cached Eye arrays.

`eye` has exclusive-create output and gates on completed references and nonempty pilot proceed. It reads data/derived/messages.json **once**, removes c0, checks exact card-v2 b **first**, and computes only proceeding components and descriptive contribution tables. A mismatch writes definition-audit status and stops components. NumPy checks use cached arrays, with no new raw read. Do not execute this stage again in the same original run. No fitted Eye key is used, and no failed component may be added later.

The pre-Eye supplementary NumPy audit checked the first20 corrected main packets with `compare(values,S,all_six_ids)` from the controller; its receipt is PRE_EYE_VALIDATION.json. The required final audit draws20 packets using Python Random(2026102993), checks every synthetic component and ancillary Gini, then draws16 original packets for exact seed replay. The controller exports all numerical/UV pools1 and launches Node with `--single-threaded --v8-pool-size=1`, sequentially and awaited. Keep all temp/cache under the owned ignored generated directory. There are no closure counts or detached helpers.

`scripts/b_decomposition_delivery_20261029.py` is a **one-time** report/ledger/map updater. Repeating it duplicates ledger history; it is not a scientific stage. It folded pending step84/step92 fragments and then deleted them. After ledger work run:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py
node --single-threaded --v8-pool-size=1 tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```

Run the artifact command on staged changes. Keep large packet/key/text arrays ignored and commit only compact scripts, receipts, report and size/SHA manifest. Preserve AGENTS.md and prior protocols. No scratch traversal, other-clone writes, game/system access or external posting is needed.
