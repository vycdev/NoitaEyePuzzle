# Reproduce the validation and synthetic comparison

Run from the repository root with the Python and python-sat versions in `FREEZE.json`. The four existing local prose copies are hash-pinned in that receipt. The original runner and protocol remain pinned. The continuation uses the same generation, SAT limits, scoring and proof checker, and retains any capped schedule as unresolved. It can still certify a minimum if a different schedule of that cardinality has a verified completion and all lower cardinalities were conclusively excluded. The command below makes no new stage markers and uses no public input.

```sh
mkdir -p results/linkedfork83_1634_20261122/generated
TMPDIR="$PWD/results/linkedfork83_1634_20261122/generated" python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
import linkedfork83_1634 as frozen
import linkedfork83_1634_continue as continuation

frozen.DEADLINE = frozen.uptime() + 1500
assert frozen.previous.digest(frozen.precheck()) == frozen.previous.digest(frozen.read("PRECHECK")["data"])
result = continuation.panel("pilot")
assert frozen.previous.digest(result) == frozen.previous.digest(frozen.read("PILOT")["data"])
print("Precheck and frozen pilot reproduced.")
PY
```

For each exclusion the receipt stores its schedule, the CNF digest and the digest and length of the verified RUP additions. Small proofs are included inline. Rebuild clauses from the same window and nominated schedule. For larger proofs the same pinned runner regenerates and rechecks them. Synthetic completions are checked as full maps before their hashes are recorded. The constructed example retains its completion and original arrow lists in `PRECHECK.json`.
