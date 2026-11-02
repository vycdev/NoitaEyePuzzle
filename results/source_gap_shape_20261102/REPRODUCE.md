# Step872 reproduction

Use a fresh checkout with absent task `generated/` outputs; all cohort writers
refuse to overwrite packets. Public books and the unchanged866 key dependencies
are read-only at `/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/`.
Their actual source-book hash and the four allowed committed receipts are in
`INPUTS.json`. No raw Eye input or private fixture is required or allowed.

Python is `/Users/vycdev/eyeloop/venv/bin/python`, always launched with
`-I -S -B results/source_gap_shape_20261102/boot872.py SCRIPT ARGS`.
This task-local copy of754’s startup workaround adds the public site-packages
explicitly and keeps caches/temp files local. Dependencies are Python3.12,
NumPy/SciPy, clang++ and Node. No package installation occurred.

From the repository root:

```sh
mkdir -p results/source_gap_shape_20261102/generated/tmp results/source_gap_shape_20261102/generated/cache
clang++ -std=c++17 -O3 -dynamiclib results/source_gap_shape_20261102/source_native872.cpp -o results/source_gap_shape_20261102/generated/source872.dylib
clang++ -std=c++17 -O3 -dynamiclib results/source_gap_shape_20261102/detector872.cpp results/source_gap_shape_20261102/independent872.cpp -o results/source_gap_shape_20261102/generated/observe872.dylib
clang++ -std=c++17 -O3 -dynamiclib results/source_gap_shape_20261102/walk_native872.cpp -o results/source_gap_shape_20261102/generated/walk872.dylib
```

Run these task scripts through that absolute Python/boot command, sequentially
unless the two stated independent C/S runs are executed together:

1. `stage1_872.py`; `supplement_stage1_872.py`.
2. `study872.py keys rehearsal`; `study872.py C rehearsal`;
   `study872.py S rehearsal`; `controls872.py`.
3. `study872.py keys pilot`; then `study872.py C pilot` and
   `study872.py S pilot` (at most two numerical workers).
4. `select872.py`; `final872.py pilot`. Stop if `POWER.json.pass_power` is false.
5. `study872.py keys main`; `prepare_main872.py`.
6. `study872.py C main` and `study872.py S main`, at most two workers.
7. `final872.py main`; `recount_part872.py C`; `recount_part872.py S`;
   `delivery872.py`. Run delivery without redirecting its stdout to a file inside
   `generated/`, because it hashes all closed generated files into the manifest.

`common872.START` is the original run start. For a new reproduction, explicitly
set a new UTC start in a separate reproduction copy before running; otherwise
the original10800-second cap correctly rejects a later session. Do not change
scientific settings, source/key seeds, target bands or nulls. Seed namespaces are
stage1 `872100000..872100255`, text rehearsal/pilot/main
`872300000`/`872400000`/`872500000` plus index, and final walk
rehearsal/pilot/main `872320000`/`872420000`/`872500000` plus index.
Actual random streams use SHA256 of `[872, tags...]` as specified in common872.

The final active walk implementation includes the compatibility repair before
the fresh final rehearsal/pilot. Two earlier interrupted pilots and two earlier
walk rehearsals are preservation artifacts in ignored storage, excluded from
every selection and main table. Their row counts, causes and seed namespaces
are recorded in `REPAIRS.json`; no recreated failed run is necessary to reproduce
the reported scientific cohorts. The walk search uses declared time-based
restarts, so machine contention can change a hard completion path. Saved packet
arrays are authoritative for the independent recount. The source/key streams
and measured labels remain governed by the pinned code and fixed rules.

The decoder files do not import the forward encoder. `recount872.py` uses the
separately written native detector, BFS and recursive cycle traversal. All
closure outputs are exact without an occurrence-count ceiling; the inherited
simple-body-cycle length definition is retained. `recount_part872.py` checks
16 balanced packets per cell plus every CMm5 corner and rebuilds tables from
serialized rows. `final872.build` rebuilds the combined first-match verdict.

The graph reference is conditioned on supporting the supplied quotient. Neither
graph generation nor source sampling claims a recovered Eye key, unbiased
Markov-bridge sampling, equilibrium Gibbs sampling or an actual plaintext.
All exposed Eye targets and the W statistic are post hoc.
