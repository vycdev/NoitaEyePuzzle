# Reproduce step 552

Run serially from the repository root. `gmp.h` and `libgmp.10.dylib` were taken from the existing `~/eyeloop/venv` gmpy2 wheel; other installations can substitute their own public GMP paths. `generated/` is ignored storage; preserve any prior runs before creating fresh empty `full` and `rebuild` directories. Set BLAS/OpenMP threads to one and keep caches in generated storage. The process takes about 17 minutes per phase run on this machine.

```sh
TASK=results/conveyor_theorem_witness_audit_v2_20261030
mkdir -p "$TASK/generated"
clang++ -O3 -std=c++17 "$TASK/census.cpp" -o "$TASK/generated/census"
clang++ -O3 -std=c++17 -Wl,-headerpad_max_install_names -I "$HOME/eyeloop/venv/lib/python3.12/site-packages/gmpy2" "$TASK/phase543.cpp" "$HOME/eyeloop/venv/lib/python3.12/site-packages/gmpy2.libs/libgmp.10.dylib" -o "$TASK/generated/phase543"
install_name_tool -change /DLC/gmpy2.libs/libgmp.10.dylib "$HOME/eyeloop/venv/lib/python3.12/site-packages/gmpy2.libs/libgmp.10.dylib" "$TASK/generated/phase543"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPYCACHEPREFIX="$TASK/generated/pycache"
"$HOME/eyeloop/venv/bin/python" "$TASK/controls.py"
"$HOME/eyeloop/venv/bin/python" "$TASK/run.py" full
"$HOME/eyeloop/venv/bin/python" "$TASK/run.py" rebuild
"$HOME/eyeloop/venv/bin/python" "$TASK/compare.py"
```

`rebuild` refuses a nonempty target and compares JSON-round-tripped sorted-key dumps with `full`. For the reported reconstruction the executables were also recompiled into a separate directory first. `compare.py` requires the committed 504 and 521 receipts and writes the compact N/arm receipts and post-seal comparison. The original final freeze is historical: do not overwrite it in a reproduction. The copied step 543 files retain their original names and attribution.
