# Step919 reproduction

Python: `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12, numpy). Native: Apple clang++, C++17, `-O3 -dynamiclib`, one thread. No package installation. Run from lane2 repository. Every command below is task-owned; no shared historical script is edited or executed as a top-level program.

Read-only public inputs are the exact lane3 normalized text/sequence paths in PUBLIC_INPUTS.json and the two explicit historical synthetic replay fixtures named in b2_crib_rung_pins.py. BOOKS.json supplies public Gutenberg URLs and raw/normalized hashes. Stage0 rebuilds the openings-only plan by executing unchanged904 plan904.py against an injected task-owned output path, then exactly replays one898 R0 case and904 pilot0. No 916/918 files or Eye files are dependencies.

```sh
export TMPDIR="$PWD/results/b2_crib_rung_20261102/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/b2_crib_rung_20261102/generated/cache"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_pins.py
clang++ -O3 -std=c++17 -dynamiclib results/b2_crib_rung_20261102/search919.cpp -o results/b2_crib_rung_20261102/generated/search919.dylib
clang++ -O3 -std=c++17 -dynamiclib results/small_key_gate2_20261102/source759_904.cpp -o results/b2_crib_rung_20261102/generated/source919.dylib
clang++ -O3 -std=c++17 -dynamiclib results/small_key_gate2_20261102/detect759_904.cpp -o results/b2_crib_rung_20261102/generated/detect759.dylib
clang++ -O3 -std=c++17 -dynamiclib results/b2_crib_rung_20261102/check919.cpp -o results/b2_crib_rung_20261102/generated/check919.dylib
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_freeze.py crib
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_generate.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_search.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_controls.py
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_grade.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_freeze.py gate
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_generate.py gate
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_search.py gate
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_grade.py gate
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_check.py
/Users/vycdev/eyeloop/venv/bin/python scripts/b2_crib_rung_close.py
```

The freeze/search commands deliberately refuse to overwrite existing protocols or outputs. Reproduction means a new owned task directory/clone with generated state absent, adapting only task path/clock constants before freezing. Historical task receipts are never deleted. Frozen scientific seeds, sources, framing, caps, nulls and selection remain unchanged. Generation is deterministic; elapsed timings/cap frontiers vary with shared machine load. Offset caps remain incomplete regardless of a saved-hit count.

Pilot seeds:919020000+100*A+i, i0..3. Gate:919030000+100*A+i. Keys:seed+1. Isomorph null:seed+10000. Wrong crib sources:seed+20000+j. Randomized64-menu ordering:seed+30000. Controls:919010999. Original R0 replay89804800;904 replay904400000. Plan/source/null code is executed unchanged through task-local module injection; explicit writes and compiler temporary/cache locations stay inside this repository.

All full packets, answers, outputs, decryption text, generated libraries and run logs remain ignored in generated/. GENERATED_MANIFEST.json records every retained file's bytes/SHA-256. All fresh cohort outputs must seal before evaluator answer access. The independent checker opens answers only after the corresponding full seal and verifies physical re-encryption, counts, exact warmup survivors, stable-order traversal coverage, null preservation and labels. No hidden language score exists.
