# Step784 reproduction

The formal result is **FAILED_CONTROL**. Reproduction of the numerical data must not be described as restoring the failed blind ordering. The initial independent source hashes, original source snapshots, failed initial comparison, resolved comparison, minimal cases, live control ledger and repairs are retained.

Use the exact tracked commit and Python `/Users/vycdev/eyeloop/venv/bin/python` (3.12 with NumPy/SciPy), Apple clang++, and Node. No package installation was needed. Every numerical pool is one thread. Use at most two numerical workers. All Python entry points run through the unchanged `results/key_selected_return_20261031/boot754.py` with `-I -S -B`, via the task-local native `watch784` and non-login pipe launches. Key/source Node execs disable Python alarms and use `--single-threaded --v8-pool-size=1`. The task watcher derives from pinned watch765; future children report their own CPU clocks.

Inputs are byte-pinned in INPUT_PINS. The only Eye-value inputs are the four committed receipts named there. The public nine-book object is `results/eye_map_source_20261030/generated/books.json`; its size/hash is in GENERATED_MANIFEST. The unmodified 759/766/770/772/775/777/780 source/key/null/reducer code supplies the frozen prior. RECORD_LEMMA_FIELDS is the unmodified `results/marathon42_20261031/source781.cjs`; its public-corpus dependencies are imported read-only. The old780 bulk is streamed at `/Users/vycdev/code/NoitaEyePuzzle-lane2/results/slip_twin_text_20261031/generated/`, and781 bulk is streamed in the lane1 clone. Do not copy either bulk into a replay directory.

Build native observers with task-local TMPDIR:

```sh
env TMPDIR="$PWD/results/slip_dose_redteam_20261031/generated/tmp" clang++ -std=c++17 -O2 results/slip_dose_redteam_20261031/watch784.cpp -o results/slip_dose_redteam_20261031/generated/watch784
env TMPDIR="$PWD/results/slip_dose_redteam_20261031/generated/tmp" clang++ -std=c++17 -O2 -dynamiclib results/slip_dose_redteam_20261031/independent784.cpp -o results/slip_dose_redteam_20261031/generated/independent784_repaired.dylib
```

The original pre-disclosure sources are reconstructed exactly in fresh storage with the two small tracked reverse patches (run from this task directory):

```sh
patch -o generated/independent_initial784.py independent784.py INITIAL_PYTHON_RECONSTRUCTION.patch
patch -o generated/independent_initial784.cpp independent784.cpp INITIAL_DETECTOR_RECONSTRUCTION.patch
```

Their SHA256 values match INDEPENDENT_BEFORE_780_CODE. Compile the initial C++ snapshot to generated/independent784.dylib with the same command flags. The original snapshots remain preserved in ignored storage; the tracked patches avoid duplicate source archives. All other native libraries are read-only links to the pinned780 library bank; no old scientific code was edited.

Use `rebuild_readonly784.py` for any new saved comparison: it redirects the historical first-mismatch diagnostic to a trial/id/hash locator, avoiding the historical script's one-packet materialization. The initial task-owned duplicate was removed and is disclosed in REPAIRS. The worker entry command is:

```sh
results/slip_dose_redteam_20261031/generated/watch784 worker0 12900 results/slip_dose_redteam_20261031/worker784.py 0
```

Start the analogous worker1 command through a second non-login pipe. Jobs are JSON files under generated/jobs, ending `_0.json` or `_1.json`, with `script` and `args`; use a nonmatching temporary filename and rename it into the queue after the write is complete. The exact executed queue and completion/error receipts remain in ignored generated storage. A global generated/STOP ends only these own workers after the current job. No `ps` or unrelated process control is used.

For a standalone task helper after workers stop, pass `entry784.py` between watch784 and the helper path. It supplies the task import directory under the isolated bootstrap, as worker784.py does for queued jobs. Direct helper launches without this wrapper fail before importing common784 and produce no measurements.

Scientific order was pins/saved inventory; initial independent reconstruction and saved recount; contract resolution and full saved comparison; saved frozen geometry/return projections; integrated label fixtures and legality controls; pilot; instrument/power; fixed allocation; fresh main; forms only after every primary completes; independent physical/null/source/corner and seed validation; empty rebuild; note/ledger/map/artifact checks. The two control-order failures and the pilot no-value1 locator repair are explicit in REPAIRS. Historical failed controls are never silently regraded.

Pilot trials are784100000+index, main784200000+index. Index is even for English and odd for Finnish, public books rotate as759, and rejected source proposals advance by two within the same language. Sources use the unedited780 digest recipe with these fresh trial IDs. Every q on a trial shares its SB3L plaintext and baseline deck; random matching-index tapes are coupled across q, with public q-specific addresses only. q is fixed across alphabets. Main4096 per primary and1024 per own null, pilot256/64. Forms use the exact deterministic job list formula in forms784.py, unedited781 law, source no24 rejection before keys,1024 originals per machine/256 q6 nulls. All source failures and startup/no-value events retain explicit records; an unstarted or missing result is never zero.

To rebuild tables without drawing any new ciphertext, run `emptycheck784.py` through watch784. It asserts frozen input quotas first and compares canonical JSON with the stored full tables in generated/tables. Run validate784.py for each stage/slot to physically re-encrypt/decode every original, replay every null, directly check every final source, independently recount sixteen balanced blocks per primary and every fresh corner, and regenerate eight balanced source/key/packet trials. Replays write only task-owned generated/replay paths and refuse to overwrite existing source outputs. Use a fresh checkout/task output directory for a full seeded rerun; never overwrite or pool the historical cohort. The constants and hard time guard intentionally retain the original run's start, so a later rerun must use an explicitly documented new execution-clock adapter while preserving scientific code, seeds, settings and decision rules.

Full by-language tables and every scientific bulk file are located and hashed by GENERATED_MANIFEST. MAIN_TABLES/FORMS_TABLES/PILOT_TABLES are compact locators. MAIN_PAIRED stores exact counts, numerical tails and exact decimal tails; zero event counts are bounds. The note contains every primary metric and all paired endpoint comparisons. Descriptive additions written after the first cohort have zero verdict weight. The final ledger and both formal labels remain FAILED_CONTROL.
