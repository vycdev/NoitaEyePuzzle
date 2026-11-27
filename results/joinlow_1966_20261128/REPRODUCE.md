# Replaying step 1966

The frozen protocol is in [FREEZE.json](FREEZE.json). The controller uses
macOS uptime, two single-threaded workers at most, and a compiled pre-exec
launcher that sets the hard CPU and private address-space limits. The native
build and the dependency versions are pinned. Compare all producer outputs
with the recorded hashes before grading.

From the repository root, the original run sequence was

```sh
~/eyeloop/venv/bin/python -B scripts/jl1966_run.py intake
~/eyeloop/venv/bin/python -B scripts/jl1966_run.py validate_build
~/eyeloop/venv/bin/python -B scripts/jl1966_run.py freeze
# Commit and push the freeze.
~/eyeloop/venv/bin/python -B scripts/jl1966_run.py draw
# Commit and push the one-time draw.
~/eyeloop/venv/bin/python -B scripts/jl1966_run.py experiment
# The archived producer stopped on an adjacent repeat. Resume the same seeds.
~/eyeloop/venv/bin/python -B scripts/jl1966_fresh.py
```

Original clock and output paths belong to this run. For a new replay, use
a separate ignored folder under this result directory. With
`PYTHONPATH=scripts`, `jl1966_run.frozen_packet(folder, k, tag, kind)`
recreates an exact worker packet from [PRACTICE_PACKETS.json](PRACTICE_PACKETS.json).
Each ciphertext is stored once. The same file keeps the ordinary equality
tokens and space positions for each rung and both wrong patterns.

The practice answer scoring uses the exact synthetic packets from step
1956. If those local inputs are absent, use the recipe pinned in the
[step 1962 reproduction note](../joincrib_1962_20261127/REPRODUCE.md).
For a fresh regrade, pass the freeze and the saved seeds to
`jl1966_fresh.generate` in a new ignored evaluator directory, then apply
`jl1966_cases.make_pattern` to create the solver-only inputs. The receipt
for the fresh draw pins both packet types and counts adjacent glyph repeats.
The continuation producer regenerates the existing partial draw byte-for-byte.
The original controller held
answers in a separate evaluator directory and sealed the solver dispositions
and witness hashes before loading answers for grading.
