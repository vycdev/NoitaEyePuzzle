# Reproduce step534

No production packet, Eye input, old generated data, sibling checkout, network access or package installation is needed. Use Python3.12 standard library from the named venv; execute serially from the lane4 repository. One worker and one numerical thread are sufficient. The destination must be new, empty owned storage.

```sh
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/results/weighted_index_null_quotient_and_bounds_20261030/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/weighted_index_null_quotient_and_bounds_20261030/generated/cache"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
/Users/vycdev/eyeloop/venv/bin/python results/weighted_index_null_quotient_and_bounds_20261030/run.py rebuild --destination results/weighted_index_null_quotient_and_bounds_20261030/generated/a_new_empty_rebuild --new-operational-window
```

The flag bypasses only the historical operational cutoff check; it does not change any specification, law, code pin, horizon, cap, result, sampler or original receipt. It is for a future authorized reconstruction. The completed run's reconstruction omitted the flag. The rebuild authenticates FREEZE.json and SUITE.json, reconstructs every full state, rational kernel, color/lift, component, exact horizon and completed-packet law, consumes each serialized certificate through a second construction, reruns all controls and rehashed faults, checks all bin/production bounds, regenerates numerical prose, and compares CENSUS.json/REHEARSAL.json/NUMERICAL_REPORT.md. It writes only to the destination and appends an operational stage entry to the task-owned CLOCK.jsonl. Saved states/kernels/laws are not reconstruction inputs. The result is REBUILD_RECEIPT.json inside the new destination.

The full main and control certificates are intentionally ignored because they include all literal states and rational laws. GENERATED_MANIFEST.json gives every bulk file's SHA-256 and bytes. Compact CENSUS.json contains all exact per-case/horizon/cap comparisons and certificate payload hashes. REHEARSAL.json contains full control summaries, fault witnesses and bound checks. REBUILD.json is the completed empty-rebuild receipt. The mathematical proof is QUOTIENT_AND_BOUND_PROOF.md.

FRESHNESS_AMENDMENT.json preserves the preliminary frozen run and explains why it earns no fresh-suite credit. Its consumers and wrappers are byte-identical to the final ones; only scientific suite data differ. PREPARATORY_SUITE.json preserves its original specifications. All preliminary certificates can be regenerated from those specifications with the same engine, into a NEW task-owned generated directory, without reading saved states/laws:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import json, sys
from pathlib import Path
r=Path('results/weighted_index_null_quotient_and_bounds_20261030')
sys.path.insert(0,str(r))
import engine
out=r/'generated/a_new_preparatory_rebuild'
out.mkdir(parents=True,exist_ok=False)
for c in json.loads((r/'PREPARATORY_SUITE.json').read_text()):
    cert=engine.envelope(engine.build(c))
    (out/(c['name']+'.json')).write_text(json.dumps(cert,indent=2,sort_keys=True)+'\n')
PY
```

These match the preserved preliminary census certificates named in the bulk manifest. Earlier unfrozen development/fault-wrapper artifacts are retained as provenance, not scientific inputs or independent results. Their failures and changes are disclosed in PREFREEZE_REPAIR.json and FRESHNESS_AMENDMENT.json. Do not rerun historical `freeze`, `pilot`, `census` or `rehearse` modes in place: those modes are for an empty preparation and would overwrite receipts or reject existing destinations. Use the standalone rebuild above.

For the original staging validation (no research-map build):

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
git diff --cached --check
```

Only this result directory, the named report and notes/pending/step534_IDEAS_ROWS.md belong to step534. Shared ledger/maps and every old506 path remain read-only.
