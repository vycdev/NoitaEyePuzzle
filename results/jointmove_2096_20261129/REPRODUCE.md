# Reproduce step 2096

Use the pinned Apple Clang 21 build and Python 3.12 environment. The historical
stage requires the allowlisted step 2092 replay packets and retained build
pins, step 2087 build recipes, the pinned public books, and the two frozen
language models. All outputs and caches go to this result folder's ignored
generated directory. Timed searches may explore different numbers of starts
on different machines.

The start receipt stores the original UTC and macOS monotonic clock. Use a
separate reproduction checkout and a fresh start receipt with the same
12,600-second task allowance. For a rebuild and the synthetic Stage 0 checks:

```sh
python -B scripts/jm2096_runtime.py
python -B scripts/jm2096_checks.py
```

The native integration smoke used the archived P-EN1 exact-deck residual
packet, with the current width-changing search and a fixed random move of the
true width, at a 35 CPU-second diagnostic cap. It checked a certified joint
read and an unchanged move across the control's trace.

```sh
python -B scripts/jm2096_run.py smoke
python -B scripts/jm2096_run.py freeze
```

The pilot runner verifies that the protocol and its build and inputs are
pinned on origin main before it draws any pilot sheets. Public book tags,
seeds, early-mover selection, baseline replacement, and both pass rules
are in the protocol. Pilot arm C receives the size solely to draw its fixed
random move. Arm J receives only ciphertext, the starting physical deck,
the space move, and both mover sites. Advance is fixed to one.

```sh
python -B scripts/jm2096_run.py pilot
python -B scripts/jm2096_run.py gate
```

The latter command enforces the P30 prerequisites. The benchmark outputs
are sealed by hash before the evaluator compares them with the planted
answers. Native processes receive only their declared wire fields.
