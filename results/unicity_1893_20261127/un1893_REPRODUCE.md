# Reproduce step 1893

The frozen recipe is in [the toy protocol](un1893_FREEZE.json). It specifies the hypotheses, all source seeds, grid, caps and the calibration decision. It was on origin as `8fc27da93` before the first toy plant. The [independent projector protocol](un1893_SUPPLEMENT_PROTOCOL_V3.json) was on origin as `49eaf3512` before it touched the selected cases. Its [first pin](un1893_SUPPLEMENT_PROTOCOL.json), [second pin](un1893_SUPPLEMENT_PROTOCOL_V2.json) and [off-grid check](un1893_NATIVE_DEV.json) are preserved. Run in an authorized fresh checkout or archive the previous task receipts before starting a separate replay. Start a fresh `un1893_START.json` clock as in the committed receipt. Both an Apple Silicon C++20 compiler and Python 3.12 with NumPy and PySAT's CaDiCaL 1.9.5 backend are required. No additional packages, game files or public downloads were used.

```sh
mkdir -p results/unicity_1893_20261127/generated
export TMPDIR="$PWD/results/unicity_1893_20261127/generated"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/un1893_core.py
git show 8fc27da93:results/unicity_1893_20261127/un1893_STAGE0.json > results/unicity_1893_20261127/un1893_STAGE0.json
~/eyeloop/venv/bin/python -B scripts/un1893_toy.py run
~/eyeloop/venv/bin/python -B scripts/un1893_project.py run
~/eyeloop/venv/bin/python -B scripts/un1893_budget.py
~/eyeloop/venv/bin/python -B scripts/un1893_audit.py
```

The toy runner verifies the byte-pinned freeze and Stage 0 receipt against the committed versions before it runs. To reproduce the frozen run, use the original [Stage 0 receipt](un1893_STAGE0.json) after checking the preflight again, since timestamps and CPU vary. An initial pass of the intake expected abbreviated public message IDs and stopped before checking the scientific numbers. The corrected preflight uses the full IDs from the bundle. The scripts use the public books named in the freeze, and Stage 2 reads only the published aggregate Step 1878 receipt from the other clone. Capped results can vary with CPU granularity and solver timing. The source draws, key draws and exact census results should agree.

The curve receipts contain one entry per case and ten observed points per case. `named` counts distinct legally replayable named texts under the fixed ciphertext. `projected` counts the anonymous name orbits. A point without exhaustion is a lower bound in both columns. `physical_letters` counts the full closure of represented classes, while `observations` counts only the visited reset-tree nodes. The independent projector repeats selected points and audits complete short sets. Its fixed-source query counts physical keys after eliminating rotations. [L1249](un1893_CURVES_L1249.json) · [W4](un1893_CURVES_W4.json) · [Free moves](un1893_CURVES_FREE.json) · [Cross-check](un1893_SUPPLEMENT.json)

Stage 2 uses the exact count of global L1249 behaviors for the declared guard. W4/W6/W8 use conservative upper counts after rotations and record anchored lower and guarded variants separately. The free-move recurrence counts global behaviors by the union of orbits that visit some reader. A behavior fixes the glyph emitted by each one-letter text and the actions on all reachable glyphs. The displayed calculation uses 918 hard classes. The 811-class copy projection and the transferred Step 1878 discount are sensitivities in the receipt. [Full budget](un1893_STAGE2.json)
