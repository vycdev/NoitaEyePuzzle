# Reproduction

The read-only source archive is `/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030/`; use a clone with that completed 582 archive and its pinned canonical detector. No Eye input is needed. Run one command at a time with one numerical worker:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export STEP596_WORK=results/qt_triangle_flush_guard_attribution_20261030/generated/reproduction
mkdir -p "$STEP596_WORK"
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/controls596.py
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/extra_controls596.py
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/segment_controls596.py
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/physical_plants596.py
node --single-threaded --v8-pool-size=1 results/qt_triangle_flush_guard_attribution_20261030/detect596.cjs results/qt_triangle_flush_guard_attribution_20261030/generated/physical_plant.json results/qt_triangle_flush_guard_attribution_20261030/generated/physical_detection.json
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/physical_check596.py
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/physical_pair596.py
node --single-threaded --v8-pool-size=1 results/qt_triangle_flush_guard_attribution_20261030/detect596.cjs results/qt_triangle_flush_guard_attribution_20261030/generated/physical_plant_second.json results/qt_triangle_flush_guard_attribution_20261030/generated/physical_detection_second.json
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/physical_pair_check596.py
node --single-threaded --v8-pool-size=1 results/qt_triangle_flush_guard_attribution_20261030/harness596.cjs
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/finalize596.py
```

The `empty_rebuild596.py` test creates a directory exclusively. Run it only after moving any existing ignored `generated/empty_rebuild` to another task-local name, or in a fresh checkout:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/empty_rebuild596.py
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/prepare596.py sample
node --single-threaded --v8-pool-size=1 results/qt_triangle_flush_guard_attribution_20261030/recount596.cjs "$STEP596_WORK/sample_input.jsonl" "$STEP596_WORK/sample_censored.jsonl"
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/analyze596.py sample
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/prepare596.py pilot
node --single-threaded --v8-pool-size=1 results/qt_triangle_flush_guard_attribution_20261030/recount596.cjs "$STEP596_WORK/pilot_input.jsonl" "$STEP596_WORK/pilot_censored.jsonl"
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/analyze596.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/prepare596.py main
node --single-threaded --v8-pool-size=1 results/qt_triangle_flush_guard_attribution_20261030/recount596.cjs "$STEP596_WORK/main_input.jsonl" "$STEP596_WORK/main_censored.jsonl"
/Users/vycdev/eyeloop/venv/bin/python results/qt_triangle_flush_guard_attribution_20261030/analyze596.py main
```

Compare the pilot and main summaries with tracked `PILOT_SUMMARY.json` and `MAIN_SUMMARY.json`. `rebuild596.py` verifies the saved empty-storage ten-carrier replay and recomputes both tables from the full analysis rows in the default generated directory; `render596.py` re-renders the compact tables and generated manifest there. Scripts create output files exclusively where scientific stages write JSONL: choose a new `STEP596_WORK` for every replay. The physical fixture, detector and empty-rebuild scripts use the fixed task-local generated paths, so preserve the original manifest and run them in a fresh clone or after copying their output aside. The same pair of physical fixtures is label-conjugate, not two independent power trials.

The original 30-coordinate arithmetic fixture failed its repeat-three condition; it was extended once to 32 and passed. The initial physical search gave no canonical passages; its fixed deterministic search was adjusted once and passed. An initial timing-mutation harness asserted that the wrong delay must throw; the actual expected signal was the changed F boundary, and the corrected assertion passed. An aggregate unclassified count included coordinates outside alignments; the fixed bound control passed and all 288 passage-level pilot outputs were unchanged. Later, after the first tables were visible, conservative unclassified precedence was applied as documented in `CLASSIFICATION_CORRECTION.md`; raw pre-correction rows remain manifest-pinned.
