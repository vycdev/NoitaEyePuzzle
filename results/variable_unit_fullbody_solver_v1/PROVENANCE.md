# Full-body solver integration provenance

This directory contains a generated-source integration only. No private fixture, raw/ninth/actual snapshot, or book was opened, hashed, or searched.

## Source lineage

| File | Frozen input SHA-256 | Integrated output SHA-256 |
|---|---|---|
| `gate.py` | `results/variable_unit_fullbody_gate_v1/gate.py` — `FF810FBB990909ABEE51A17EEEB4D8534B6E7657D55E2324B5A1DF5B0AA7BB19` | `5FEDB64B46F50B89D54AA3CA1313CCE807FC137196E4A21767D349E9D6126F48` |
| `solver.py` | `results/variable_unit_lazy_domains_v1/attempt_02/solver.py` — `F6E712B83C0971D190429DABF4E990E1AB06005066AEE25E15CD48B062E4B153` | `6AB651F160B4C5832E707A9F8CBDC2A9500155A4E5BF91137F6E0DF62C812153` |

## Diff summary

`gate.py` preserves occurrence-mask and whole-body placement semantics. It replaces unbounded dictionaries with LRU caches capped at 128 occurrence masks, 8 projected results per body, and 4096 complete-key decisions. Whole-assignment unit validation precedes the whole-key cache lookup. The metric `allowed_cache_hits` is initialized and reported.

`solver.py` is a copy of the frozen lazy-domain solver with `PlacementGate` imported from the same directory. It calls `allowed(key)` only immediately after adding a new label assignment that makes `len(key) % 4 == 0`; each call remains inside the existing `try/finally` cleanup scope. The node-cap, branch order, unary/template mechanics, and completeness claims were left as in the frozen baseline. Gate metrics are included in the returned record.

## Controls and execution status

`STARTED.json` pins the first control attempt. Its driver, `controls.py`, failed at Python parsing before any solver ran. The rejected negative fixture was then found not to guarantee a fourth-label call. Both files are preserved unchanged.

`STARTED_attempt_02.json` pins the corrected generated menu and `controls_attempt_02.py`; attempt 02 was deliberately left unexecuted after the parent began an independent integration proof. Its negative case keeps all four unary units available while disagreeing on their order. No result from this directory is claimed as a passed run.

The parent reports that `results/fullbody_integration_review_v1/SOLVER_COMPLETION.json` passes its three literal controls, exercises the gate on positive and exhausted cases, and preserves cap behavior; the independent 512-case cache review also passed. Those are parent-reported results, not runs performed from this directory.
