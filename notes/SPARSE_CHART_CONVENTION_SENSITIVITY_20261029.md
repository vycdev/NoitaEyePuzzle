# Sparse-chart convention sensitivity — step 315, October 29, 2026

No readable text appeared or was sought. The synthetic finite table contains 60 cells, 83,868 fixed keyed tape descriptions and 1,341,888 four-bit copied-word trials; the independently coded pull/injection and physical/equality-kernel engines had zero disagreements. The table establishes convention sensitivity in this finite design, not an Eye cipher lever. [Full compact table and contrasts](../results/sparse_chart_convention_sensitivity_20261029/TABLE.md), [protocol](../results/sparse_chart_convention_sensitivity_20261029/PROTOCOL.md), [pilot](../results/sparse_chart_convention_sensitivity_20261029/PILOT.json), [main checkpoint](../results/sparse_chart_convention_sensitivity_20261029/CHECKPOINT_MAIN.json), [clean checkpoint](../results/sparse_chart_convention_sensitivity_20261029/CHECKPOINT_CLEAN.json) and [historical audit](../results/sparse_chart_convention_sensitivity_20261029/HISTORICAL_COMPARISON.json) give the receipts. Complete per-tick exact integer sums, fractions, contrasts and 54 physical witnesses are generated artifacts with a size/hash manifest.

## Frozen law and exact comparison

Five N,w pairs, k=0,1,2, both signs and both starts were fixed before main. Each letter's ordered tape is drawn with replacement and reused; all tape descriptions count with multiplicity. The sentinel is identity; charts and previous-label guard are discarded; persistent rotation, history and last output advance separately. Physical starts process their prefixes; history-only starts retain identity decks, prescribed histories and no last output. Lag 1 is before the first common-input update, and occupancy is measured even after the survival arrow first conflicts. The 18-length functional and the early/late windows were fixed in the protocol. The table shows occupancy changes against each convention's own k=0 baseline; the machine-readable contrast table also includes absolute occupancy and every horizon.

Of 60 paired contrasts, 40 differ in survival at at least one horizon, 38 in the 18-length mean, 54 in absolute occupancy at some tick, and 40 in a baseline-subtracted occupancy change. Early and late change averages differ in 40 and 39 contrasts respectively. All zero contrasts remain in the table. As a concrete witness, N=4,w=2,k=0 and empty tapes under physical prefix already differ at tick 1: sign + gives banks [2,3,0,1] and [2,3,0,1], while sign − gives [2,0,3,1] and [0,3,2,1]; outputs are (2,2) versus (2,0). At N=7,w=3,k=1 the positive-minus-negative physical-prefix mean survival difference is 14/121 and the early reader-change difference is 6/121. These are not universal symmetry claims; no full conjugacy map has been proved. The source prose alone does not determine rotation sign or whether the prefix is physically processed, so it does not determine the sensitive finite quantities.

After sealing, the N=7,w=3,positive physical-prefix row agreed with step 294's `main.json` and `comparison.json` at every one of 34 survival horizons, all 34 raw occupancy-difference sums, all 32 published occupancy-change ticks, and the early/late summaries. For k=0/1/2 the mean survival is **1, 30/121, 1957/14641**; early reader change is **0, 49/242, 437/2662** and late reader change **0, 14/121, 1583/29282**. The earlier targets were exposed, and this alternative table cannot retroactively change their chronology or make this blind.

## Pilot, chronology and limitations

Start 21:15:51 UTC; final code/design freeze and main start 21:20:05; main closure 21:29:44; clean regeneration 21:30:08–21:37:15 UTC. The final pilot took 60.3 seconds, including a 58.3-second N=5,w=2,k=2 four-convention timing rehearsal; its projected main plus clean time was 1,018 seconds, leaving the required reserve. The N=3 pilot covered 80 key descriptions and 1,280 short words, all periodic paths, both signs and start laws. Its fixtures checked noncommuting order, ephemeral guard, sign, prefix state, fixed tape reuse versus redraw, a globally relabelled physical trajectory, and an abstract exact first-conflict horizon. All recorded adversarial mutations were detected. A physical first-conflict witness was found only after main: N=3,w=2,k=1, tapes [(0,1)] and [(0,2)], physical positive, outputs (1,1),(2,2),(1,0), conflict at emission 3. The one-reader empty-second-prefix fixture checks the reset-state construction, not a full separate one-reader simulator; empty allowed-set behavior was checked as an enumeration boundary.

**Pilot sequencing defect:** the frozen `verify_witnesses` function compares loaded JSON lists to Python tuples and fails on serialized witness data. The pilot tested this function on in-memory witnesses rather than reloading its serialized witness file, so the requested full disk-path gate was not completely satisfied before main. This was found after main had run and cannot be repaired retroactively. A post-seal canonical-byte comparison validates all serialized witnesses, and the full independent clean rebuild is byte-identical for raw sums, tables, contrasts, report, witnesses and seal. The post-seal adapter, not the frozen witness validator, performs that normalization. Fault tests do not prove resistance to a self-consistently resealed alteration of raw sums; clean regeneration supplies the relevant check. The physical first-conflict witness and full serialized witness validation were post-main additions, not pre-main gate evidence.

No Eye/raw/corpus/private-fixture/historical-answer data were read, and no new encoder, natural-source campaign or LF4 extension was run. This is not an 83-site natural-source rate, a monotone k*w law, Eye likelihood, family exclusion, actual key information, or recovery-gate credit. One worker was used; numerical pool environment variables were set to one. No sleep, power or system settings were changed.

## Reproduction

From the repository root, with Python 3.12 and empty owned `generated/pilot`, `generated/pilot_clean`, `generated/fault_*`, `generated/main`, and `generated/clean` paths:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/Users/vycdev/eyeloop/venv/bin/python
R=results/sparse_chart_convention_sensitivity_20261029
$P "$R/pilot.py"
$P "$R/study.py" main "$R/generated/main"
$P "$R/finalize.py" "$R/generated/main"
$P "$R/postseal_audit.py"
$P "$R/study.py" main "$R/generated/clean"
$P "$R/finalize.py" "$R/generated/clean"
$P "$R/study.py" verify "$R/generated/clean"
```

The manifest records all generated files and their exact SHA-256 and sizes; main and clean files are deterministic and timestamps are excluded. The post-seal adapter reads only the two specified historical files. The frozen protocol, code and pilot hashes are in `FREEZE.json`; the post-seal witness adapter is intentionally outside that freeze.
