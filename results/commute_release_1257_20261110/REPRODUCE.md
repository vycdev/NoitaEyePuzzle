# Reproduce COMMUTEREL1257

Historical start:2026-11-10T13:21:47Z;10800s charged UTC/awake cap.
`cr1257_common.py` deliberately rejects a later historical run. For a fresh
reproduction use a new owned namespace/start and preserve these receipts.
Authenticate the1251/1252 files and the two reused normalized public books
against `PINS.json` before running. No new source identity or download is used;
the inherited cross-provider audit and Finnish reservation caveat remain.

From this repository (Python3.12 in the owner's venv):

```sh
export TMPDIR="$PWD/generated/cr1257/tmp"
export XDG_CACHE_HOME="$PWD/generated/cr1257/cache"
export CLANG_MODULE_CACHE_PATH="$PWD/generated/cr1257/cache/clang"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" results/commute_release_1257_20261110
clang++ -O3 -std=c++17 -dynamiclib scripts/cr1257_oracle.cpp -o generated/cr1257/oracle_scoped.dylib
clang++ -O3 -std=c++17 -dynamiclib scripts/cr1257_fast.cpp -o generated/cr1257/fast_encode.dylib
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_setup.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_sat_check.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_deadline_check.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_encode.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_background_check.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_close_final.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_pilot.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_eye_final.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_replay.py close
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_padded_cycles.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_joint_cyclic.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_integrate.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_proof.py S3 True
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_proof.py U True
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_proof.py S3 False
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_proof_fast.py U False
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_replay.py comm S3
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_replay.py comm U
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_finalize.py replays
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_validate_plants.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_pack.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_background_certificate.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_cells.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_handoff.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_finalize.py summary
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_finalize.py pins
/Users/vycdev/eyeloop/venv/bin/python scripts/cr1257_finalize.py manifest
```

Final S3 plant seed1257260000 and U seed1257760000; deterministic source/key offsets are recorded for
all240 packets. Edits sequentially select undetected changes at cells covered
by exactly one window, avoiding fixed background ties and duplicate atoms.
Thus physical substitutions and window-split units agree in this cohort.
This edit-location prior does **not** validate transfer to shared physical
edits inside several overlapping Eye windows. The displayed Eye split patterns
also receive checked shared-cell realizations; these are upper bounds for those
patterns, not a globally optimized physical-edit price.

Incremental SAT searches exact cardinalities; each supported cut is rebuilt
before posting. Global(b)/(c) model construction and search run in the same
single-thread controller, with a construction trace and CP search deadline.
No timer thread or global CP helper process is needed. The pilot uses4s per
optimisation and1s per extension call. U additionally freezes a3s shuffled whole-window pair scan; disjoint negative pairs supply a checked edit lower bound. Its unaccelerated development plants are excluded. Eye calls use at most900s per optimisation
and10s per extension, reserving time for replay and closeout. Any capped(b)
leaves only a lower bound. Supplied plant witnesses certify upper bounds after
the fitted output has been saved; this is not a blind recovery gate.

`REPLAY_CLOSE`/`REPLAY_COMM` use the independently implemented Python1251/1252
closure and commuting propagation to replay supported cuts, plus a second
cardinality encoding to check lower bounds. Positive map/H extensions and
physical packet encodings are checked independently. Development attempts and
their controlled stops are retained under task-owned ignored bulk and described
in `REPAIRS.json`. No other task's generated data is written.

Bulk packets, outputs, native libraries, sources, caches and development logs
are authenticated by `BULK_MANIFEST.json`. Exact plants regenerate from seeds;
time-capped bounds and the selected member of a tied optimum can vary with
machine load. Retain saved outputs to reproduce their exact hashes.

The committed lower certificates losslessly encode primitive support sets as fixed-width little-endian bitsets in base64; bit a identifies atom a in the stable window/offset ordering. Decode with int.from_bytes(base64.b64decode(value),"little"). All sufficient closure/commutation support sets fit under the per-blob budget; raw exploratory outputs remain ignored bulk. The independent commutation replay checks11,510 unique supported clauses plus the full pair screens and positive83-site witnesses.
