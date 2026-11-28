# Replay the Separator16 explanation experiment

The archived inputs are the exact synthetic packets and assignments pinned in
[step 1987](../fastcheck_1987_20261128/RETAINED.json) and
[step 1985](../corelearn_1985_20261128/REPRODUCE.md).
The intake rebuild also pins the archived step-1985 macOS install name.
Use the same checkout path and Apple Clang 21 with the archived launcher,
Python 3.12, and python-sat 1.9.dev17. Use a replay checkout or back up the
tracked receipts before starting fresh copies of the stage clocks.

```sh
py=~/eyeloop/venv/bin/python
work="$PWD/results/explainrefute_1990_20261128/generated"
limit="$PWD/results/corelearn_1985_20261128/generated/cl1985-limit"
mkdir -p "$work/cache"
export TMPDIR="$work/cache" TMP="$work/cache" TEMP="$work/cache"
"$limit" 5368709120 900 "$py" -B scripts/ex1990_run.py intake "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
"$limit" 5368709120 4800 "$py" -B scripts/ex1990_oracle.py audit
```

The audit rebuilds the explanation library, checks every ternary membership
assignment on the twelve enumerated decks, then regenerates the named query
panels from the saved seeds. Each rejected root contributes one candidate
reason. It gets a second check with every unmentioned membership free.
The intake and native oracle recover the two already-open practice witnesses
with the support supplied.

The timing runner verifies the origin-published `GATE_FREEZE.json` before
checking the 40 archived proposals. Replay with the matching frozen receipt
and native build pins. Binary digests include the absolute install names.
The timing gate controls access to `cl1990_search.py` and its independent
fresh seed freeze.

```sh
"$limit" 5368709120 4800 "$py" -B scripts/ex1990_oracle.py gate
```

The ignored retention manifest lists the native library, the packet wires,
query seeds or lists, reason streams and reading witnesses kept for replay.
Historical generated folders are inputs and retain their original locations.
