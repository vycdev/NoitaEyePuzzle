# Replay step 1987

The checks use Python 3.12, python-sat 1.9.dev17, and Apple Clang 21.0.0.
The [step 1985 replay](../corelearn_1985_20261128/REPRODUCE.md) identifies the
archived practice packets, pilot rule streams and memory-limited launcher.
The step 1987 runner reads those exact synthetic inputs, including the
explicitly pinned ladder rule streams, from their published local paths.

Work in a disposable checkout when replaying the tracked checkpoints. Keep
the original receipts. Use the same checkout path to reproduce the macOS
dynamic library hashes, which include the absolute install name. Place the
archived step 1985 launcher at its pinned generated path. Back up the copied
receipts and remove the copied `STAGE0_START.json` and `STAGE1_START.json` so
the runner creates fresh awake deadlines. All commands below use the launcher,
which checks the macOS private address-space budget.

```sh
py=~/eyeloop/venv/bin/python
work="$PWD/results/fastcheck_1987_20261128/generated"
limit="$PWD/results/corelearn_1985_20261128/generated/cl1985-limit"
mkdir -p "$work/cache"
export TMPDIR="$work/cache" TEMP="$work/cache" TMP="$work/cache"
"$limit" 5368709120 900 "$py" -B scripts/fc1987_run.py "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
"$limit" 5368709120 900 "$py" -B scripts/fc1987_profile.py
"$limit" 5368709120 4500 "$py" -B scripts/fc1987_oracle.py oracle 1
```

The successful oracle attempt reproduces the exact query sets and synthetic
packets using seed 19870200. It compares SHA-256 over the reset, name and move
domains, forced arrows, site and support masks, and action bytes. In a
contradictory case the hash describes the state at rejection. The full-read
comparison uses the ordinary command-line and C entry points.

For the timing replay, restore the published timing freeze and oracle
receipt after regeneration. Keep the new awake-clock checkpoints. Run

```sh
"$limit" 5368709120 2600 "$py" -B scripts/fc1987_oracle.py benchmark
```

The benchmark insists on an origin-published freeze and rechecks the pinned files. The standalone
binary accepts the same arguments as the original `sb1982-v1`.
The shared library exports `cl1985_check` with its original signature.
