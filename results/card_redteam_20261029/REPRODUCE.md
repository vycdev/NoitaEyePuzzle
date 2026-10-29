# Reproduce the card red-team

Use the delivered commit in a new isolated checkout, Python 3.12 with NumPy/SciPy and Node. No package installation is required. Preserve historical inputs/receipts. Set `NOITA_DATA_ROOT` to the read-only checkout containing the nine pinned books; their exact paths/hashes are in PROVENANCE.json. All owned bulk/cache/temp goes under `results/card_redteam_20261029/generated/`. No scratch access is needed.

The original start was 2026-10-29T09:06:57Z. SPEC.json and its SHA were sealed before historical source inspection; do not rewrite either. A rerun must re-anchor CLOCK_BASE.json using the same absolute venv Python and its new UTC start, with initial_charge zero and a single monotonic sample. Archive the original task receipts outside the rerun's output directory before recreating them; never overwrite historical step79/80 receipts. The original stage2 comparison inputs are absent on this Mac, so the driver reconstructs them with the historical packet generator and requires byte-identical manifest SHA values. This reconstructs fixtures only; fresh encoding/decoding and all scoring use new code.

Run from the repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/card_redteam_20261029.py stage1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/card_redteam_run_20261029.py stage2
/Users/vycdev/eyeloop/venv/bin/python -B scripts/card_redteam_run_20261029.py stage3
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/card_redteam_validate_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/card_redteam_delivery_20261029.py provenance
/Users/vycdev/eyeloop/venv/bin/python -B scripts/card_redteam_delivery_20261029.py report
/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py
node --single-threaded --v8-pool-size=1 tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```

Stage1 must match before Stage2. Stage3 writes PILOT_REFERENCE first via the completed Stage2 command, then draws exactly 32 per independent law in the 41,000,000 namespace. A failed pilot stops all main generation. A passing pilot draws 128 each m8/T_v2/full from the 41,100,000 namespace. `balanced` deterministically interleaves equal language counts from the original nine-book cycle. No outcome-based replacement, repair or reseeding is allowed. The driver exports one-thread numerical/UV pools, `--single-threaded --v8-pool-size=1`, and local temp/cache paths for every Node child. All children are joined. The validation sample is fixed by Python random seed 20261029404 and uses 16 main packets, or pilot packets if the main is stopped.

The post-result same-key diagnosis performs no new draw and changes no encoder: run `node --single-threaded --v8-pool-size=1 scripts/card_redteam_samekey_20261029.cjs results/card_redteam_20261029/generated/step79_packets.jsonl results/card_redteam_20261029/generated/step80_packets.jsonl results/card_redteam_20261029/SAME_KEY_DIAGNOSIS.json`. It independently re-encodes/decodes all 400 old m8/T_v2/full fixtures with their original keys, then compares every ciphertext.

`provenance` hashes only exact dependency/source names and this task's own generated subtree. `report` is a one-time ledger/map updater; repeating it duplicates ledger history. The staged artifact check must run after staging. Final Git delivery and clock are part of the same three-hour cap. Do not invoke historical research CLI stages or target feature adapters.
