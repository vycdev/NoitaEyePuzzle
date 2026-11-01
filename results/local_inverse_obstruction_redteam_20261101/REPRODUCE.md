# Reproduction and preservation

The original scientific source is frozen at
7c88a6cbce67b26965c0848d5efac09272a39e57, UTC2026-11-01T22:37:35.834329+00:00.
FREEZE.json pins every source/proof/schema/protocol/static-audit byte.
Only Python3.12 standard library is required. No packages, data or network
downloads are needed. The unchanged754bootstrap sets one-thread libraries and
repository-local ignored tmp/cache. All actual scientific stages ran once.

In a FRESH checkout of the delivery commit with ABSENT ignored output storage,
make the task-local folders, then use the following exact original launch:

```sh
mkdir -p results/local_inverse_obstruction_redteam_20261101/generated/tmp results/local_inverse_obstruction_redteam_20261101/generated/cache
/Users/vycdev/eyeloop/venv/bin/python3.12 -I -S -B results/local_inverse_obstruction_redteam_20261101/boot754.py results/local_inverse_obstruction_redteam_20261101/supervise.py
```

The original supervisor deliberately enforces the absolute original deadline;
after November2 00:57:14UTC it refuses new science. It must not be edited or
resealed to pretend a later run is the original campaign. To regenerate the
literal catalogue streams for later independent inspection, under a NEW
authorization and in fresh absent storage, the exact stage commands are:

```sh
for stage in controls coldA coldB M1 M2 pilot_compare mainA mainB compare
do
  /Users/vycdev/eyeloop/venv/bin/python3.12 -I -S -B results/local_inverse_obstruction_redteam_20261101/boot754.py results/local_inverse_obstruction_redteam_20261101/driver.py "$stage" || break
done
```

These commands describe regeneration, not an authorization to bypass the joint
original controller. The original AUTHORIZATION, SUPERVISION and all receipts
remain committed. Existing output directories are refused, not overwritten.
FREEZE.json itself cannot be regenerated in place; freeze.py refuses resealing.
The pre-outcome static checker may be inspected without constructing science:

```sh
/Users/vycdev/eyeloop/venv/bin/python3.12 -I -S -B results/local_inverse_obstruction_redteam_20261101/boot754.py results/local_inverse_obstruction_redteam_20261101/static_check.py
```

All seven cold/main scientific streams and their SEAL are deterministic and
were compared in full bytes and semantics in this run. Control C error lists
iterate dictionary-key sets, so deliberate-fault diagnostic path ORDER is not
pinned across fresh processes; semantic error sets and control decisions are.
UTC, PID, CPU and stage log timing also vary. The generated manifest preserves
the ACTUAL original bytes, not a claim that administrative timing or error-order
bytes recur. Its5173457bytes stay ignored, with per-file sizes/SHA256 committed.

delivery_audit.py only reads already sealed own outputs and named committed
852 compact receipts; it never imports or launches a physical kernel. Its reads,
witness extraction, comparison, manifest and provenance work are covered by
the frozen fixed delivery/history allowances. It is a post-seal administrative
artifact, not part of the frozen scientific code. housekeeping.py likewise
folds only the two explicitly authorized committed handoffs and preserves their
exact byte text/provenance.
