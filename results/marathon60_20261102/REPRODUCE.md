# Reproduction and owned inputs

Python executable used: `/Users/vycdev/eyeloop/venv/bin/python` (3.12 with NumPy). `python` was absent from the tool shell PATH; no packages or global software were installed. Native code uses Apple clang++ with `-O3 -std=c++17 -dynamiclib`, one process at a time. Thread limits, TMPDIR, caches and bytecode control are set in m60_common.py. Every generated file is under this task's ignored generated directory.

The committed generated manifest contains SHA256 and size for every current bulk artifact, including public raw/normalized books, all source arrays, sealed answers/outputs, cost-shard rows, copied failed-build records and compiled libraries. The source generator is copied from930 with namespace/output-root replacement only. The A27 readability implementation is the same equations/thresholds, trained only on copied PG11/84; the normalized text hashes and numerical model hash are in EYE_PACKAGE_FREEZE. No source, ngram, word or output ranking parameter was tuned.

Primary serial invocation order in this run was:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_stage0.py
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_propose.py
# PROPOSALS/NOVELTY/STAGE1_FREEZE staged here, before simulation
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_screen.py
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_search.py
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_repair_controls.py
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_campaign.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_recount.py screen
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_recount.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_campaign.py gate
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_recount.py gate
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_cost_recount.py
```

The actual pre-repair aborted pilot is described in REPAIRS, its original freeze is PILOT_BUILD1_FREEZE, and partial first-attempt arrays retain their original generated names. Current pilot code uses source/key/null bases934101000/934111000/934121000, replacing the original934100000/934110000/934120000. The corrected six-case controls use independent934090000/934091000/934092000 namespaces. No first-attempt solver call or answer grade occurred.

All original scripts retain the actual934 clock/deadline and original frozen paths. Do not overwrite the original record by rerunning them later. For a seeded core replay in a **new** ignored output directory, with a fresh administrative replay clock and unchanged model/settings/seeds:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/m60_reproduce.py --directory results/marathon60_20261102/generated/replay_fresh_directory
```

This helper is provided for reproduction and was syntax-checked, not claimed as an additional executed full replay. It reuses or regenerates public book assets, checks normalized hashes, reruns controls/screens/cost/pilot/gate and independent recounts, and compares all decisions/selected outputs with the committed receipts. It earns no fresh gate credit. It changes only the new directory. If public book content has changed or disappeared, report that exact source-hash/network blocker; do not substitute another book after observing a decode.

Stage0's historical C1 replay uses only the explicitly authorized public930 stand-in at `results/c1k1_keygate_20261102/generated/standin_v2_C1`, with PG98 source934-independent historical seeds930010201/930011201 and key930800100, built from frozen930 native source into this task generated folder. It does not open an old answer file or any Eye array. If another clone lacks those ignored files, the fully seeded construction in m60_stage0.py reconstructs the public input; the committed REPLAY receipt preserves its input and output hashes and exact legal/ngram counts. The existing lane2 copy supplies the retained expected candidate set; read it there without writing to that clone. This historical check is not required to decode the new plants.

For the later Eye package, use the existing lane2 generated assets whose hashes are frozen. Another clone may read/copy those exact binaries/model/public texts from lane2 into its own generated directory as authorized by the owner; never write to lane2 from another lane. Generated Mach-O libraries embed their build path, so a different-path rebuild can have a different SHA despite identical logic. A source rebuild must preserve the original install name/toolchain to meet the binary pin, or use the exact retained asset. Do not weaken the package's pin checks. The primary frozen source compilation commands are retained in NATIVE_CONTROLS, NULL_BUILD and m60_eye_audit.cpp's documented `clang++ -O3 -std=c++17 -dynamiclib` build to `generated/eye_audit60.dylib`.

The later invocation is in EYE_RUN_M60.md. It accepts an explicit existing933 framed packet and never discovers raw Eye input or invokes the adapter. This task ran only two fresh synthetic package stand-ins; revision1 is preserved, revision2 merely enforces the audit binary hash too. Gate/cipher/search sources and pins did not change. To replay a stand-in after the934 deadline, use a new owned directory and a fresh administrative clock/seed, preserving the frozen search; never overwrite the existing successful stand-in or label it an actual Eye run.

Final delivery: `python scripts/check_artifact_budget.py` with the venv executable on staged own files, then own-files commit and `git push origin main`. On a rejected push, pull with rebase and retry. Lane1 owns ledger/map merging; no research-map build or shared-file edit here.
