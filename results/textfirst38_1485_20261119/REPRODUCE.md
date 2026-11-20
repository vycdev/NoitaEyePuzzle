# Reproduce TEXTFIRST38

Use the named step 1480 and 1477 receipts to locate the original inputs. The archived 7/16 English replay comes from step 1469's floor control. The build reconstructs the step 1480 trace hook from the pinned step 1469 source and verifies its bytes before applying the arm T changes. The working directory is the repository root. The tools are Apple's clang++, the owner's Python 3.12 environment, and the frozen C1-P dependencies if proofs are needed.

Run the following in order with a new run-local `START.json` containing UTC, the current `CLOCK_UPTIME_RAW` reading and the initial free disk. Preserve the published receipts and original generated outputs when reproducing in another authorized clone.

```sh
~/eyeloop/venv/bin/python -B scripts/tf1485_run.py build
~/eyeloop/venv/bin/python -B scripts/tf1485_run.py check
~/eyeloop/venv/bin/python -B scripts/tf1485_run.py freeze
~/eyeloop/venv/bin/python -B scripts/tf1485_run.py pilot
~/eyeloop/venv/bin/python -B scripts/tf1485_run.py panel
~/eyeloop/venv/bin/python -B scripts/tf1485_run.py union
```

Proceed to each stage only after its admission check. The compact receipts give solver and watchdog limits, input/table hashes, trace results and actual stage decisions. The bulk manifest identifies local generated data by hash and byte count. Solver inputs in the pilot and panel contain the ciphertext, the supplied prefix and reader positions. The trace analyst reads the corresponding practice answer after the outputs and C1 decisions have been written.
