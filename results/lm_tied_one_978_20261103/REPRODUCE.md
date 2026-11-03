# Step 978 reproduction

Use Python3.12 with NumPy and clang++17. The pinned step975 V3 binary and step970 historical synthetic inputs/answers must be available at the exact paths committed in PINS.json and HISTORICAL_PIN_SUPPLEMENT.json. These inputs were present in this clone; no other clone or private data was needed.

In an isolated clean checkout with no existing978 outputs, set LMTO978_START to the new UTC start, create results/lm_tied_one_978_20261103/generated/tmp, and use that directory as TMPDIR. lmto978_common.py enforces one thread in numerical libraries and repository-local caches. Execute serially:

```
export LMTO978_START=$(date -u +%Y-%m-%dT%H:%M:%S+00:00)
export TMPDIR="$PWD/results/lm_tied_one_978_20261103/generated/tmp"
mkdir -p "$TMPDIR"
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lmto978_baseline.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lmto978_train.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lmto978_controls.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/lmto978_pilot.py
```

The control script builds with clang++ -O3 -std=c++17. For LM_WEAK, run lmto978_diagnose.py after the complete pilot has been sealed and graded; it receives planted answers explicitly and has no recovery credit. Then run lmto978_recount.py. Gate/Eye work remains conditional on the published power and owner-gate rules. Never overwrite retained outputs or seals.

Public-book URLs and raw/normalized SHA256 commitments are in BASELINE_BOOKS.json and MODEL_FREEZE.json. Fresh baseline sources use978100000+1000*rung_index+100*plant_index; key seed adds10000, kernel source adds50, wrong source adds75. Historical kernel sources use978300000+100*j+50. Pilot solver seeds use978320000+1000*cap_index+100*rung_index+global_plant_index. All native inputs and outputs have committed size/hash entries in SHA_MANIFEST.json. The20 reduced cases deliberately replay975's original seed975110001, rather than pretending to be new samples.

The initial engineering regression is retained separately. lmto978_engineering_v1_build.py regenerates its exact C++ source from the unchanged975 source into generated/engineering_v1/rebuilt.cpp; compare it with ENGINEERING_V1.json's source hash. It must not replace the formal binary. The final formal solver preserves V3 variable selection and orders the chosen split; full-size key comparisons distinguish equality of first representatives from exact reciprocal key membership.

At0x, wrong-crib roles are identical input problems with no false crib. They reuse the parent's sealed observation and are not independent repeat runs or negative controls. The ordering is deterministic, but wall-clock termination can vary under a fresh execution. Independent replay validates retained certificates without repeating searches or assuming identical timings.
