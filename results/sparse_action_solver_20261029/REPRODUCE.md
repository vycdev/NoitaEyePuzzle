# Reproduce step 84

Use Python 3.12 with OR-Tools 9.15.6755. All three `scripts/sparse_action_*_20261029.py`
files are standalone; no historical cipher/scorer module is imported. The exact
nine public source paths and SHA-256 pins are in PROTOCOL.json. The driver tries
this checkout, then the owner's lane 1 and lane 2 checkouts, read-only, at those
exact paths. All nine pins were present in lane 3 in the original run. No fetch
or installation is needed. Do not run historical CLIs or target adapters.

Original start: 2026-10-29 09:40:38 UTC. The immutable protocol and FREEZE.json
were written before any synthetic instance, including the development oracles.
For a rerun, use a separate checkout/output directory, archive the original
receipts, and re-anchor START/CLOCK_BASE for the new run before freezing its
new commitment. Do not overwrite the original protocol or claim a later code
revision has the original code commitment.

Run these stages sequentially from the repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_run_20261029.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_run_20261029.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_run_20261029.py baseline
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_run_20261029.py sparse
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_run_20261029.py controls
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_run_20261029.py summary
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_scale_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_fixed_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_audit_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_compact_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sparse_action_run_20261029.py validation
```

The original Stage 3 disposition is recorded in SUMMARY.json and the report.
Never generate scaling cases after a failed Stage 2 gate. The driver reserves
1,600 seconds for delivery and refuses new child solves after 9,200 seconds.
Every child has a 30-second inclusive build/solve budget and a cap+1-second
external watchdog, except the explicitly frozen 5-second identification/oracle
calls and 10-second zero-swap hand oracle. A timeout is UNKNOWN and counts as
a failure in the gate, at the full 30-second comparison time.

Every solver invocation is sequential and uses one CP-SAT worker. Numerical
library pools are restricted to one. Temporary/cache files, packets, keys,
held-out answers, output keys and detailed logs stay under the ignored task
`generated/` directory. The committed manifest contains their hashes and sizes.
Outputs are SHA-256-sealed before evaluator comparison. Separate sibling
directories provide procedural separation, not OS-level blindness.

The generic and sparse full-mixing controls intentionally build identical
models. Their timing differences measure ordinary runtime noise, not a sparse
speedup. The only primary gate dose is the larger frozen dose at each N.
The zero-swap controls and tiny oracle recoveries never count toward the main
eight-instance gate or the four-success validation requirement.

`fixed` is explicitly a post-benchmark diagnostic, added after the initial
freeze: first paired EN/FI key at each tested N, larger dose, five-second cap,
same frozen solver. It checks scaled m=2 witness handling and earns no gate
credit. `audit` checks every generated known/held-out packet with independent
inverse-card motion and verifies all output seals. `compact` preserves complete
numerical receipts under ignored generated/receipts and replaces shared-step
key arrays with hashes in the committed copies; no metric or selection changes.

Stage only owned task files, then run the required prospective check:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```

Lane 1 owns README, AGENTS, IDEAS and the research map. The integration handoff
for this run is `notes/pending/step84_IDEAS_ROWS.md`; no map build belongs here.
