# Step 1035 reproduction and preservation

Python: `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12); standard library, NumPy and SciPy. C++: Apple clang++, `-O3 -std=c++17`. Every numerical library is restricted to one thread by `cl1035_common.py`; the controllers start at most two numerical children. No package installation is required.

All new inputs, outputs, evaluator files, executables, copied public books, caches and temporary storage live under `results/cl_short_1035_20261104/generated/`. The committed generated manifest authenticates the full ignored file manifest. Historical 1030/1031 files are read-only; their committed pins supply exact source/binary/input/output commitments. Separate evaluator files are procedural separation, not an independent-human or OS-level blind.

The actual Eye survivors supply only32letters; the115letter comparison cell is frozen alongside the actual32letter target cell, and all12outputs are sealed before either is graded. Only the actual target cell can satisfy the5/6prerequisite.

The original run uses these entrypoints sequentially (controls can be prepared before the census but never run alongside its two numerical workers):

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_stage0.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_validate.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_eye.py freeze
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_checkpoint.py 'stage0 pins and frozen census'
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_eye.py run
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_recheck.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_checkpoint.py 'stage1 census and independent checks'
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_repair.py build
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_repair.py controls
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_repair.py prepare
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_repair.py run
```

Only a 5/6 exposed ladder pass permits `cl1035_gate.py refresh`, `freeze`, and `run`, in that order. The one fresh gate requires at least 3/4 owner-rule recoveries and zero emitted texts in all 12 negatives (a stricter no-readable-text rule). All 16 outputs are sealed before the evaluator compares answers. Only a fresh gate pass permits `cl1035_survivors.py prepare` and `run` on the frozen survivor-only queue. No failed/capped benchmark is retuned or retried. Each completed stage is checkpointed through the task-owned checkpoint script, including artifact-budget and whitespace checks, commit, rebase if needed, and push.

The scripts retain the original UTC start and enforce the finite run budget. They intentionally cannot silently start a new research run at a later date. To independently replay a preserved *synthetic* native input without changing the historical controller or rerunning the campaign:

```sh
TMPDIR=results/cl_short_1035_20261104/generated/tmp CLANG_MODULE_CACHE_PATH=results/cl_short_1035_20261104/generated/cache/clang clang++ -O3 -std=c++17 scripts/cl1035_portfolio.cpp -o results/cl_short_1035_20261104/generated/portfolio_replay
results/cl_short_1035_20261104/generated/portfolio_replay 4 /Users/vycdev/code/NoitaEyePuzzle-lane3/results/language_naming_1013_20261104/generated/models/A27_order5.bin 1035300000 1 < results/cl_short_1035_20261104/generated/inputs/ladder_full_comparison_16_0.in
```

The final argument toggles repair: `0` is the unchanged 1031 reduction, `1` is repair enabled. Exact root sets, finite complete sets and same-seed singleton first-witness evaluation counts are deterministic. Timed multi-root slices depend on machine speed; no bit-identical timing claim is made. Every output witness must be physically decoded and re-encrypted through the independent 992 Python implementation.

The necessary-condition census reuses the pinned 1030 binary. It enumerates every keyword, emits only counts/keyword IDs and uses no language model. `cl1035_independent.cpp` retains the separate 992 forced-body propagation and independently intersects all simultaneous frontiers; unchanged 992 full search additionally certifies sampled dead entries. A survivor of either census is not a key.

Final recount and report:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_recount.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_report.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cl1035_checkpoint.py 'closeout verified counts and handoff'
```

The initial control-only completed-root loop defect, its outputs, original compiled binary, and reconstructed original source are preserved under PRECHECK receipts and ignored generated storage. Final controls have the `verified_` prefix. These exploratory checks are included in the native-call recount and supply no exposed-ladder or owner-gate credit.

Scope correction: the original inherited metadata filter missed the literal protected namespace and directly read/hashed 15 confirmed committed metadata files from it, and also included that namespace in the initial metadata-discovery search (full searched-file count unrecorded). SCOPE_AUDIT1035 records that violation; the complete original read receipt is preserved. The corrected source filter excludes the literal namespace before any content access. There were no protected writes or job process accesses/signals. Reproduction must use the corrected exclusions and must not reopen those files.
