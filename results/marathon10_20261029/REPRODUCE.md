Reproduce step 101, lane 2, marathon 10
=====================================

Use Python 3.12 with NumPy/SciPy and Node, with the delivered commit and the exact pins in PROTOCOL.json. Original start: 2026-10-29T12:01:26+00:00. Protocol SHA-256: `2494b1587ce6607f0222e19d4e1303faf1641f14347e89286797c52332f420e4`. Preserve original receipts; use a separate authorized output copy and re-anchor its CLOCK_BASE for a new run. Never extend the original expired clock or overwrite historical packets. No downloads, package installs or Eye inputs are required.

The nine public book paths/hashes come from the pinned step-92 source protocol and are resolved read-only under `/Users/vycdev/code/NoitaEyePuzzle/` by `NOITA_DATA_ROOT`. The step-93 C6 module is imported directly from that clone's `scripts/b_decomposition_20261029.cjs`; `measure` is called only with synthetic packets and `['C6']`. The existing CLI and Eye adapter are never invoked. Step-90/92 Q.source, K.makeKey, Q.measure, the iteration-58 detector and the exact card-v2 Python scorer are imported unchanged. The fresh step-98 `scalar_scores` and `returns` functions provide independent checks; its `scorer` command must NOT be run.

Historical synthetic reference files are the exact `generated/main_packets.jsonl` and `main_scores.jsonl` in each of `results/finite_m_card_s2_20261029/` and `results/finite_m_refine_20261029/`, authenticated by their committed manifests. Step-98 `CELLS.json` supplies the independent reference corner counts, and `SAVED_BASELINES.json` is preservation-pinned. Saved baselines are read, never redrawn. The saved step-94 m12/m16 trial/key-hash metadata (512 keys) is in this task's ignored `generated/calibration_jobs.json`. To regenerate only the saved-key displacement calibration:

```sh
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle UV_THREADPOOL_SIZE=1 node --single-threaded --v8-pool-size=1 results/marathon10_20261029/worker.cjs calibration results/marathon10_20261029/generated/calibration_jobs.json results/marathon10_20261029/generated/calibration.json
```

That replays historical keys and checks same-law hashes; it does not generate plants. The original pre-plant sequence was `run.py freeze`, then the commands below. The committed protocol, catalog and KEY_BITS are authoritative; do not retune the mixture, guards, settings, activation time, top-three selection or success rule.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon10_20261029/run.py validate
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon10_20261029/run.py pilot
```

Each encoder has 8 validation packets. A validation failure kills that encoder; keep its receipt and do not repair/replant it. STOP with **pipeline too weak** if either binding pilot comparison fails; no screen/confirm is permitted then. If both pass:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon10_20261029/run.py screen
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon10_20261029/run.py confirm
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon10_20261029/finalize.py confirm
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon10_20261029/finalize.py audit
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon10_20261029/run.py manifest
```

The original `run.py confirm` stops with `TypeError: unhashable type: dict` only after all 512 confirmation packets and all 512 full-card scores are written. This known metadata reporting defect is preserved in the sealed implementation. Continue with `finalize.py confirm` and `finalize.py audit` as shown: the adapter groups unchanged records by `book.id`; it never regenerates or rescored packets and implements the same frozen LOBO, verdict and audit arithmetic. IMPLEMENTATION_CORRECTION.json seals the existing packet/score hashes before this adapter runs. Do not rerun generation to work around the report error.

Validation base101010000 (8 per encoder), pilot101011000 (64 each m8/m20/full), screen101100000 (128 per survivor), confirm101200000 (256 per selected encoder). Allocation interleaves equal EN/FI counts by trial%9 and includes all nine books. Same trial gives identical source across encoders. Extra keys use SHA256 tags in worker.cjs and unchanged Mulberry32; source/key factories retain their original seeding. Validation selector101290001 chooses 16 physical-decoder packets per confirm encoder and 32 independent rescores. Every generated packet includes source/key hashes, recorded supplied key/plant for new encoders, detector maps where needed and exact S2/C6. The physical verifier uses label-to-site scatter state; independent C6 uses cross-dot/diagonal subtraction rather than the production nested label-deviation sum.

All clocks charge max(UTC elapsed, monotonic elapsed plus setup), with 10,800 seconds including delivery and a 600-second reserve. `C.env()` sets numerical/UV pools1 and task-local TMP/cache paths. One Python controller plus one awaited single-thread Node child at most; no helpers are detached. Bulk files are ignored under this task's generated directory and size/SHA-pinned in GENERATED_MANIFEST.json. No shared ledger/map/AGENTS/README writes or map build are part of this lane's commands. Stage outcomes, any corrections and delivery checks are recorded in the note and compact receipts.
