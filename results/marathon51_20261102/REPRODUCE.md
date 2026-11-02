# Step876 reproduction

From `/Users/vycdev/code/NoitaEyePuzzle-lane3`, use the owner's absolute
Python 3.12. No package installation is needed; numpy/scipy are used by the
observer/reducer. `entry876.py` sets each numerical backend to one thread and
keeps temporary/cache paths under this task. Absolute startup did not stall,
so boot754 was not needed. All source and reference storage in other lanes is
read-only. Public book IDs/alphabet/edition hashes are in PUBLIC_BOOK_PIN.json.

The exact original sequence (under the original three-hour clock) was:

```sh
TASK_DIR="$PWD/results/marathon51_20261102"
TMPDIR="$TASK_DIR/generated/tmp" clang++ -O3 -std=c++17 -dynamiclib "$TASK_DIR/detector876.cpp" -o "$TASK_DIR/generated/native876.dylib"
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/protocol876.py"
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/study876.py" controls
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/study876.py" A pilot
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/study876.py" B pilot
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/study876.py" A main
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/study876.py" B main
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/null_control876.py"
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/eye_comparator876.py"
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/validate_finish876.py"
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/deliver876.py"
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/deliver876.py" manifest
```

The pilots A/B were actually concurrent, followed by concurrent mains A/B,
with no more than two single-thread numerical workers. Sequential reproduction
above gives the same study values. Original controls had one parsing-only
failure before producing any values; original validation had an int/string
histogram-key comparison-order failure after all fresh cohorts passed.
REPAIRS.json and VALIDATION_FORMAT_REPAIR.json preserve those qualifications.
The corrected validation entry does not edit the frozen study.

To regenerate **later**, without overwriting historical outputs or modifying
the frozen clock/source files, first compile the native detector as above and
run the task-local replay runner into a fresh output directory:

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$TASK_DIR/entry876.py" "$TASK_DIR/reproduce876.py" "$TASK_DIR/generated/regeneration"
```

It resets only replay output paths and replay start time, uses the same seeds,
sizes, laws, sources and reference inputs, redoes actual controls, pilots,
mains, nulls and validation, and asserts exact equality of all four historical
JSON report objects. The full runner is provided for reproduction; the original
run used the direct commands and the corrected saved-cohort validation.

The full later-replay runner was also exercised during this task: all four report objects and all eight packet/row files exactly match the originals, and the replay validation passes. See REGENERATION.json.

Scientific seeds are 876100000+i / 876110000+i for pilots and
876300000+i / 876310000+i for mains, i starting at zero. All PRNG seed derivation
is committed. No failed pilot is silently reused; both selected pilots passed.
`reference_rows.jsonl` is a task-local cache of all 1,024 step873 reference rows
augmented from their saved synthetic packets; inputs and exact hashes are in
REFERENCE.json. These inputs must be present to compare to the historical
I_ARC cohort; silently regenerating a different cohort is not equivalent.

Ignored bulk (packets, rows, logs, search receipts and native dylib) is listed
with byte size and SHA256 in GENERATED_MANIFEST.json. Compact JSON reports
contain complete distributions, both inclusive Eye tails, event counts and
intervals. No raw Eye data or plaintext bulk is committed.
