# Reproduce the width-five continuation

Use the step 1655 checkout plus the five `scripts/cw1656_*` sources from this step in a separate lane-owned replay checkout. Use Apple Silicon macOS, the supplied `~/eyeloop/venv/bin/python` interpreter, python-sat 1.9.dev17 with CaDiCaL 3.0.0, and `clang++`. The driver checks the native solver and Python source pins. It compiles the awake-time callback as a local dynamic library with no helper thread. [CaDiCaL callback interface](https://github.com/arminbiere/cadical/blob/rel-3.0.0/src/cadical.hpp)

Put the six exact packets listed in [FREEZE.json](FREEZE.json) at their original generated paths. They can be copied from the lane that holds them or regenerated using the [step 1655 instructions](../widthfivecube29_1655_20261123/REPRODUCE.md). Keep the answer files outside the worker allowlist. The closeout alone grades the files at the three explicit answer paths from step 1653.

From the replay checkout, with no preexisting step 1656 receipts, run:

```sh
mkdir -p generated/cw1656
printf '*\n' > generated/cw1656/.gitignore
~/eyeloop/venv/bin/python -B scripts/cw1656_run.py
~/eyeloop/venv/bin/python -B scripts/cw1656_close.py
```

The original run called the runner first with `--freeze-only` and then with `--after-freeze`. The scientific settings and both English search paths match the final worker source. The [custody receipt](CUSTODY_AMENDMENT.json) and [patch](CUSTODY_AMENDMENT.patch) identify the only source change after the freeze. FI1's shuffle worker receives coordinates and trail scores in a separate input file.

Single-worker scheduled time and the number of conflicts completed before a cutoff can vary on a shared machine. [Stage 1](STAGE1.json) gives the expected exact finite counts. [Retention](RETENTION.json) gives the paths and hashes of any retained replay witnesses. The linked dispatch receipts contain phase timing, open leaf lists, assumption cores, and round counts.
