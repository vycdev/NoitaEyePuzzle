# Reproduce NOADJ1775

Use Python 3.12.15 from the repository root. The pushed protocol pins the code, Eye-geometry scaffold, published scalar targets and four public source editions. The old 1774 score log and source copies are used only for the preliminary controls.

```sh
python -B scripts/nj1775_run.py reproduce pilot
python -B scripts/nj1775_run.py reproduce main
```

These commands verify the frozen dependencies against `origin/main`, restore missing public books from the exact recorded mirror URLs, and recreate the ignored score logs under `generated/noadj_1775/tmp/`. Each regenerated log must match the byte count and SHA-256 in its stage receipt. The temporary copy is then removed. Neither command reads the Eye messages.

The baseline, initial disk check and measured awake clock are in `START.json`. The three published Eye statistics were replayed once in Stage 0. `STAGE1.json` records the pilot separation and timing budget. `STAGE2.json` records the fresh comparison, and `CELL_SCORES.csv` presents the conditional and all-draw quantiles side by side. Use the `joint_pass` field for the cell verdict. For doubles, the decision uses natural zero-double rate and sample size, not interval membership. `STAGE3.json` records the independent replay and retained files.
