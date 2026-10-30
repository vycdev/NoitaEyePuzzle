# Reproduction

Use a checkout with the 65 pinned inputs in `results/queued_reader_tape_grid_20261030/INPUTS.json`; compare the lane definition files in VALIDATION. Use an empty task-owned generated directory; no Eye inputs. The bulk manifest records hashes and sizes. One numerical thread and one process at a time:

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 EDIT_NAMESPACE=642000000 NOITA_DATA_ROOT="$PWD"
D=results/k0_reader_bank_size_screen_20261030
mkdir -p "$D/generated"/{pilot,main,validation,pilot_replay,main_replay,tmp,cache}
export TMPDIR="$PWD/$D/generated/tmp"
/Users/vycdev/eyeloop/venv/bin/python "$D/jobs642.py"
node --single-threaded --v8-pool-size=1 "$D/toys642.cjs" "$D/generated/toys.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/control642.py"
node --single-threaded --v8-pool-size=1 "$D/calibrate642.cjs" "$D/generated/instrument.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/calibrate642.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/graph_controls642.py"
node --single-threaded --v8-pool-size=1 "$D/driver642.cjs" "$D/generated/pilot/jobs.json" "$D/generated/pilot/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/report642.py" pilot
node --single-threaded --v8-pool-size=1 "$D/driver642.cjs" "$D/generated/main/jobs.json" "$D/generated/main/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/report642.py" main
cp "$D/generated/validation/jobs.json" "$D/generated/main_replay/jobs.json"
node --single-threaded --v8-pool-size=1 "$D/driver642.cjs" "$D/generated/main_replay/jobs.json" "$D/generated/main_replay/packets.jsonl"
node --single-threaded --v8-pool-size=1 "$D/discovery642.cjs" "$D/generated/main_replay/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/replay642.py" main
/Users/vycdev/eyeloop/venv/bin/python "$D/receipt642.py"
```

The original pilot replay job takes the first eight interleaved pilot IDs and `stage: pilot`. Main replay takes the first eight interleaved main IDs and retains `stage: main`. Reproduction runs the graph control before pilot, but the original execution ran it after main; it cannot retroactively satisfy the preregistered ordering. The original complete-packet calibration first used a repetitive fixture that made graph enumeration impractically slow, was interrupted, and was replaced before the pilot. Its first revised writer assertion expected eight early events in a four-lag bin; the corrected expectation is four. A Python syntax typo and a missing `python` shell alias were fixed before the successful calibration. No scientific packet or outcome was replaced.

## Control-first continuation

The continuation uses the original job files and namespace after creating empty `generated/continuation/{controls,pilot,main,validation,tmp,cache}` directories. It does not replace the original samples. In the same single-thread environment above:

```sh
export TMPDIR="$PWD/$D/generated/continuation/tmp"
node --single-threaded --v8-pool-size=1 "$D/control_packet642.cjs" "$D/generated/continuation/controls/packets.jsonl"
node --single-threaded --v8-pool-size=1 "$D/discovery642.cjs" "$D/generated/continuation/controls/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/graph_controls642.py"
node --single-threaded --v8-pool-size=1 "$D/toys642.cjs" "$D/generated/continuation/controls/toys.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/continuation_controls642.py"
node --single-threaded --v8-pool-size=1 "$D/driver642.cjs" "$D/generated/pilot/jobs.json" "$D/generated/continuation/pilot/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/continuation_check642.py" pilot
node --single-threaded --v8-pool-size=1 "$D/driver642.cjs" "$D/generated/main/jobs.json" "$D/generated/continuation/main/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/continuation_check642.py" main
node --single-threaded --v8-pool-size=1 "$D/driver642.cjs" "$D/generated/validation/jobs.json" "$D/generated/continuation/validation/packets.jsonl"
node --single-threaded --v8-pool-size=1 "$D/discovery642.cjs" "$D/generated/continuation/validation/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/continuation_check642.py" validation
```
