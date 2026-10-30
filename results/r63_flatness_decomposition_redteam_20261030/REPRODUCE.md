# Reproduction

Requires the three step-644 `generated/main` files in the explicitly named lane-1 clone, the nine authenticated public files in that same step-644 `generated/public` tree, and the pinned step-644 committed closure in this repository. Authenticate them against the committed 644 manifest first. No Eye input is needed. Use Python `/Users/vycdev/eyeloop/venv/bin/python`, NumPy, and Node, one numerical worker/thread. The `generated/` manifest records sizes and SHA-256 of this run's ignored files. `STEP694_START` is a UTC Unix timestamp for the beginning of a new reproduction and controls the same 3-hour limit and 20-minute delivery reserve.

From the repository root, to preserve this run, make a fresh owned copy under ignored task storage and run sequentially:

```sh
D=results/r63_flatness_decomposition_redteam_20261030
W="$D/generated/reproduction-work"
mkdir -p "$W/generated"
cp "$D"/*.py "$D/AUTHENTICATION.json" "$W/"
export STEP694_START="$(date -u +%s)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python "$W/instrument694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/consumer_controls694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/pilot694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/census694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/historical_compare694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/finalize694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/rebuild_details694.py"
```

The fresh directory must be empty before the commands. Reproduction needs lane 7's named committed step-665 `SUMMARY.json` for the scoped comparison; it is byte-identical to this checkout's historical committed copy. The corrected harness is reproduced; the historical initial failures are documented in CONTROL_HISTORY and the original ignored attempt receipts. The actual detailed Markdown and the explicit opening-only/permutation-covariance tests were post-census in this run. Rerunning corrected code does not change that history. Synthetic plants are arithmetic controls, not cipher plants. The two resample implementations use the same new seed and algorithm for internal reconstruction; historical bootstrap intervals use another stream and are not compared byte-for-byte.
