# W4FREEREAD29 protocol

Use synthetic, 29-card, nine-message practice packets with all 1,027 letters supplied and no copy ties. W4 permits at most four displaced cards per move row. Each emission reads the letter's slot, then the deck advances one slot and applies the letter's shuffle. The new experiment withholds the reader layout, reset permutation and all move rows.

The pinned files are the named EN0 and EN1 inputs and layout menu from step 1580, and the named FI0 certificate, R1 formula and EN1 stride-01 refutation receipts from step 1585. The survivor controller reads only the named step 1580 EN0, EN1, FI1 and EN0 shuffle packets, the three refuter receipts, their layout list and this step's own files. The solver children may open only their generated input packet and output. The separate evaluator reads the four explicitly named step 1580 synthetic answer files only after the sweeps close. FI0 carries forward step 1585's sealed sole-survivor result.

Each plant's seal records the exact order, provenance and source hashes. Run the first six EN1 survivors at 240 awake seconds for R1. If their mean exceeds 120 seconds, finish EN1's first pass and take EN0 and FI1 straight to the second pass. Otherwise interleave the remaining first-pass work in plant order EN1, FI1, EN0 and maintain alphabetical order inside each plant. Test up to three unresolved candidates per plant in sealed order with 1,800 awake seconds per variant. Use R1 and the step 1580 baseline together when memory allows and cancel the peer after its first valid certificate. Give EN1 and FI1 their second-pass work before EN0. The two known-wrong EN0 shuffle layouts are the first root-rejected layouts alphabetically. The third is the first layout that certifies EN0 or, if none does, the first survivor in the sealed ordering. All three shuffle calls get 240 awake seconds. A shuffle certificate stops the experiment.

If at least 7,200 awake seconds remain after the sweep, compare the exact unrestricted formula with independent exhaustive replay on two-letter, 5- to 7-card toys. Test every injective reader map and all W4 row pairs. Count and load the FI0 formula before search. Run free-reader FI0, FI1 and the FI0 suffix shuffle with 1,800 seconds each, and include EN0 only if a Finnish plant certifies and the budget fits. Keep the full FI0 shuffle cap before optional FI1 and EN0. The FI0 shuffle uses the step 1580 suffix cuts and shuffle rule with seed 1587500.

Measure elapsed awake time with the Mac uptime clock and child CPU time with wait4. Use two one-thread solver children at most, launch a second only with at least 10 GiB free plus inactive memory, and reap at each cap. The 4 GiB child watchdog applies during loading as well as search. The separate 5 GiB load ceiling cannot override it. Leave 180 awake seconds for closeout. Launch only with at least 6 GiB disk free. The practice panel earns no owner recovery-gate credit. No Eye input is part of the experiment.

Reproduce in a clean run directory with the pinned step 1580 inputs and step 1585 receipts available. Use the repository's Mac environment with Python 3.12.15, python-sat 1.9.dev17 and NumPy 2.5.4. Run these from the repository root in order. The pins command accepts the UTC and free KiB from an earlier resource snapshot when setup has already begun.

```sh
~/eyeloop/venv/bin/python -B scripts/fr1587_pins.py
~/eyeloop/venv/bin/python -B scripts/fr1587_sweep.py
~/eyeloop/venv/bin/python -B scripts/fr1587_stage2.py
~/eyeloop/venv/bin/python -B scripts/fr1587_grade.py
```
