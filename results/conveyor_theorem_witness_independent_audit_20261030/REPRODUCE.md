# Synthetic step 543: reproduction and status

**FAILED_CONTROL:** the frozen Q80 adapter reverses site multiplication relative to its declared physical register. The commands below reproduce the historical frozen computation and the post-seal diagnosis, not a passed campaign. Do not silently repair and rerun the frozen census. `FREEZE.json` preserves the exact file and input hashes used; `SEAL.json` names the pre-comparison report whose bytes are now preserved as `SEALED_PROOF.md`. The original source laws and public menu are tracked in the prior task directory. The post-seal exact certificate comparison additionally reads the pinned ignored rational receipt in lane 2; its exact hash is recorded in `COMPARISON.json`.

Run from the repository root, with one numerical thread. The GMP header and library come from the existing gmpy2 venv package; the binary's load path is local to this Mac. Compile and run preflight:

```sh
TASK543=results/conveyor_theorem_witness_independent_audit_20261030
mkdir -p "$TASK543/generated"
clang++ -O3 -std=c++17 "$TASK543/census543.cpp" -o "$TASK543/generated/census543"
clang++ -O3 -std=c++17 -Wl,-headerpad_max_install_names -I/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages/gmpy2 "$TASK543/phase543.cpp" /Users/vycdev/eyeloop/venv/lib/python3.12/site-packages/gmpy2.libs/libgmp.10.dylib -o "$TASK543/generated/phase543"
install_name_tool -change /DLC/gmpy2.libs/libgmp.10.dylib /Users/vycdev/eyeloop/venv/lib/python3.12/site-packages/gmpy2.libs/libgmp.10.dylib "$TASK543/generated/phase543"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$TASK543/preflight543.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK543/symmetry_control543.py"
```

For a fresh disposable checkout, ensure `generated/pilot_frozen`, `generated/tree1`, and `generated/tree2` do not exist or are empty; the runner refuses to overwrite them. Execute, in order:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$TASK543/run543.py" pilot
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$TASK543/run543.py" full
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$TASK543/run543.py" rebuild
```

The rebuild compares every actual output tree file and asserts byte equality. `PATTERNS.json` is the compact extraction from the first census files. For post-seal checks, run `compare543.py`, `register_diagnostic543.py`, and `verify_exports543.py`; the last requires `generated/tree_mutant` not to exist. The first checks the archived sealed proof and original pinned producer rational file; the second deliberately uses corrected group actions as an explicitly post-seal diagnostic. Elapsed-time logs and compiled binary bytes are platform-dependent, not part of the byte-identical tree comparison. Ignored development files include the prematurely run pilot; see the main report for chronology and scope.
