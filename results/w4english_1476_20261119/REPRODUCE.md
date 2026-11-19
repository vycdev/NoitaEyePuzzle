# W4 English reproduction

Run from the repository root with `/Users/vycdev/eyeloop/venv/bin/python -B`. Use a clean task-local `generated/w4e1476` directory and a clean Git checkout. The controller stages use Darwin's awake clock, a repository-local temporary directory, two single-worker lanes, a 4 GiB watchdog and a 6 GiB disk floor.

1. Run `scripts/w4e1476_run.py stage0`. It checks the implementation at `3cd51e63c` and the frozen C1 assets, and rebuilds the pinned A and C native prefix exporters. It compares the regenerated domains and replays the two stored A cases.
2. Verify that `ORACLE_RULE.json` and `DEV_SEEDS.json` match their committed copies, then run `scripts/w4e1476_run.py stage1`. The oracle files contain only the specific clue used in each arm. The fifth-message crib arm rebuilds the longer prefix domains.
3. Run `scripts/w4e1476_dev.py stage2`. The controller exhausts 24 seven-card toys, rechecks the Finnish controls and commits the chosen fix if both controls are exact.
4. Run `scripts/w4e1476_dev.py stage3`. This requires the Stage 2 freeze commit. It regenerates the three English draws and their known-key checks, runs the paired controls, and seals captures before grading the new answers.
5. Run `scripts/w4e1476_close.py` for the compact report and hashes. The Stage 4 handoff is conditional on the development pass and has no solver launch.

## Input allowlist

- The 1473 freeze, its implementation and stage receipts, and the native sources pinned by the 1471 build receipts.
- The opened `A_en`, `A_fi`, `C_en` and `C_fi` synthetic packet, root and answer files pinned by 1473; only the two A certificate captures for archived replay.
- The 1412 English and Finnish C1 tables, 1473-pinned public English/Finnish sources, and the ordered 1414 move catalogue in `generated/hw1321/moves.npz`.
- The exact 1414 generator dependencies recorded in `GENERATOR_PIN.json`, including the published synthetic framing geometry.
- The task's own synthetic packets, oracle clues and outputs. The solver receives no answer argument in either Finnish validation or English development.

Output times, RSS and whole-capture hashes can vary. The deterministic replay checks compare certificate text and legal key data, apart from time and memory fields.
