# Reproduction

Python 3.12, existing repository-local NumPy 2.3.4, LLVM clang++ with the existing MSVC standard library, Node for map checks. No installation. Set TEMP, TMP and PIP_CACHE_DIR to this task's ignored generated directory before invoking compilers or helpers; the Python controller also sets these itself before importing dependencies. Set PYTHONDONTWRITEBYTECODE=1.

Fresh checkout commands (do not overwrite or rerun existing frozen/sealed receipts):

```powershell
$taskGen = Join-Path $PWD 'results/near_class_recovery_gate_20261025/generated'
$env:TEMP = Join-Path $taskGen 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $taskGen 'pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
python scripts/near_class_recovery_gate_20261025.py prepare
python scripts/near_class_recovery_gate_20261025.py compile_solver
python scripts/near_class_recovery_gate_20261025.py train --lang en
python scripts/near_class_recovery_gate_20261025.py train --lang fi
python scripts/near_class_recovery_gate_20261025.py controls
python scripts/near_class_recovery_gate_20261025.py development
python scripts/near_class_recovery_gate_20261025.py fetch --lang en --book 1342
python scripts/near_class_recovery_gate_20261025.py freeze --lang en --seconds 600
python scripts/near_class_recovery_gate_20261025.py generate --lang en
python scripts/near_class_recovery_gate_20261025.py run --lang en
python scripts/near_class_recovery_gate_20261025.py evaluate --lang en
python scripts/near_class_recovery_gate_audit_20261025.py replay en
python scripts/near_class_recovery_gate_audit_20261025.py show en
```

Do not invoke `actual_run` unless the corresponding published gate passes. It asserts that condition before opening or hashing `data/derived/messages.json`. All8 outputs must be sealed before `evaluate`; all cases are fitted, so no held-out message claim is available. Seeds and exact binary/source/table commitments are in each FREEZE/INPUTS receipt.

After English fails, prepare the independently sourced Finnish pool in a fresh reproduction. Each individual source fetch intentionally reports an assertion after retaining its zero-root receipt; preserve those files before the next fetch. The following Python snippet reproduces the executed preparation without changing the frozen controller:

```python
import sys
sys.path.insert(0, 'scripts')
import near_class_recovery_gate_20261025 as g
for i, book in enumerate([13691, 13920, 36190]):
    try:
        g.fetch('fi', book)
    except AssertionError:
        assert g.read(g.OUT / 'SOURCE_fi.json')['complete_tree_roots'] == 0
    if i < 2:
        (g.OUT / 'SOURCE_fi.json').rename(g.OUT / f'SOURCE_fi_{book}_PREFLIGHT.json')
        (g.GEN / 'evaluator' / 'corpus_fi.json').rename(
            g.GEN / 'evaluator' / f'corpus_fi_{book}_PREFLIGHT.json')
```

```powershell
python scripts/near_class_recovery_gate_sources_20261025.py
python scripts/near_class_recovery_gate_20261025.py freeze --lang fi --seconds 600
python scripts/near_class_recovery_gate_20261025.py generate --lang fi
python scripts/near_class_recovery_gate_20261025.py run --lang fi
python scripts/near_class_recovery_gate_20261025.py evaluate --lang fi
python scripts/near_class_recovery_gate_audit_20261025.py replay fi
python scripts/near_class_recovery_gate_audit_20261025.py show fi
```

The executed development source differs from the final source only in timing/sleep-request/outer-deadline guards. BUILD.json and BUILD_v2.json preserve both source/binary hashes. DEVELOPMENT has zero fresh gate credit. Exact stochastic trajectories depend on runtime/CPU scheduling under the frozen 600-second cap; source/table/input generation is deterministic with the declared seeds. Reproduction is a new experiment, not retroactive credit.

After reviewing all outputs and writing the reading receipts, the completed-run checks are:

```powershell
python scripts/near_class_recovery_gate_audit_20261025.py check_inputs en
python scripts/near_class_recovery_gate_audit_20261025.py check_inputs fi
python scripts/near_class_recovery_gate_audit_20261025.py finish
python scripts/build_research_map.py
node tests/test_research_map.cjs
# Stage only the owned compact sources, receipts, report, ledger/map/brief and AGENTS.md.
python scripts/check_artifact_budget.py
git diff --cached --check
```

Existing result files are immutable receipts: do not rerun a stage against them. The final independent replay and artifact manifest include no Eye or private-fixture access. A new execution should use a fresh checkout/output directory and is a new experiment.
