# Reproduce the completed, partial step899 audit

This does not reproduce the requested fresh-book experiment: that experiment is
NOT_RUN. It reproduces the saved-packet recount, public-book preparation, vendor
key checks and blocked closeout. The two freeze receipts and original readings
must remain preserved; no complete precomparison rebuild is claimed.

Dependencies: Apple clang++, Node, Python3.12 at
/Users/vycdev/eyeloop/venv/bin/python with numpy/scipy. No package was installed.
Use OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, VECLIB_MAXIMUM_THREADS=1,
UV_THREADPOOL_SIZE=1. Set TMPDIR to this task's ignored generated directory.
Every Python command uses -B. Never invoke any old source/observer producer.

From the repository root, build the independent literal observer:

```sh
TMPDIR="$PWD/results/record_window_redteam_20261102/generated" clang++ -O3 -std=c++17 -dynamiclib results/record_window_redteam_20261102/observer899.cpp -o results/record_window_redteam_20261102/generated/observer899.dylib
```

Run audit899.py with the task Python. It reads only 894's saved synthetic
study_packets.jsonl and untouched_packets.jsonl and writes task-local cross rows.
Every packet's MAPW, LATE5, JOINT51, joint, S2, lag64, five raw bins, deep4+,
gaps2..12, doubles and first failing LATE5 clause is recomputed. CMm5 is unknown.
finish899.py checks the group totals against CONFIRM.json and summarizes the
serialized independent rows. To repeat after the original UTC deadline, change
only the task-owned clock origin in a separate replay copy; preserve the original
code and label that clock-only adapter. Do not overwrite the original receipts.

The public-book exposure allowlist was generated with:

```sh
git ls-files ':(glob)results/*/BOOK*.json' ':(glob)results/*/INPUT*.json' ':(glob)results/*/SOURCE*.json' ':(glob)results/*/*MANIFEST*.json' ':(glob)results/*/CORP*.json' ':(glob)notes/*.md' ':(glob)data/reference_texts/*manifest.json'
```

The explicit list is generated/exposure_paths.txt. books899.py searches only that
recorded metadata/notes list for candidate title/ID/author matches, then downloads
PG2565 and PG15988 without login. Network bytes may change; BOOKS.json pins this
run's exact bytes and URLs. The Newton URL in the closeout is taken from the
existing public-reference manifest. Bulk books remain ignored.

Vendor key jobs: for index0..63, A27/30 alternately, trial is the little-endian
first32bits of SHA256("899|key-build|index"), check=true. Save jobs under this
step's generated directory, then call the unchanged keys894.cjs adapter with
jobs/output paths, followed by keycheck899.cjs on its JSONL output. Both Node
calls use --single-threaded --v8-pool-size=1. Keycheck uses unchanged machine740
codec with ir (I_ARC) and old111 (K_N1) keys, exercising64 distinct keys per arm.
Sequences have1027 characters and use the separately specified899 namespace in
keycheck899.cjs. No vendor source-generation path is called.

The full-card external blocker and gated stages are explicit in MAIN.json,
AGREEMENT.json, CONTROLS.json, FORECAST.json and PILOT.json. Do not replace missing
counts, floors, intervals or p values with zeros. The original sample allocations
and no-selection rule remain in MAIN/FORECAST; this task authorizes no next run.
