# Step332 reproduction

Python3.12.15 and python-sat1.9.dev17/Cadical195; one serial solver child, one-thread numerical pools. No installation was needed. The tool's login-shell PATH omitted `python`, so the original run used `/Users/vycdev/eyeloop/venv/bin/python` explicitly. The sandbox denied lowering each child's priority; no other process/settings were changed.

## Replay the frozen main without changing its source hashes

Use a new owned directory, copy source/protocol metadata only, and leave every historical generated output untouched:

```sh
replay_dir=results/equality_crib_sat_rung_v2_replay
mkdir -p "$replay_dir/generated/tmp"
cp results/equality_crib_sat_rung_v2_20261029/*.py "$replay_dir/"
cp results/equality_crib_sat_rung_v2_20261029/PROTOCOL_DEVELOPMENT.md "$replay_dir/"
cp results/equality_crib_sat_rung_v2_20261029/FREEZE.json "$replay_dir/"
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/$replay_dir/generated/tmp"
/Users/vycdev/eyeloop/venv/bin/python "$replay_dir/replay_frozen.py" --check-only
/Users/vycdev/eyeloop/venv/bin/python "$replay_dir/replay_frozen.py" --run --label main_replay
```

The wrapper verifies every frozen source hash and package version. It resets only the deadline origin **in memory**, preserving every source byte. It uses the frozen N8/A3, body length24, seeds332000000–332000011, class cap256, and per-arm caps: C0 plant/null60/30s, C1 plant/null180/15s, C2 plant/null60/15s. All144 outputs close before grading. It refuses an existing output label. Replaying exposed seeds is computational validation, never a fresh blind main. Runtime, enumeration order, and time-capped subsets can change with machine load; complete class sets are the scientific comparison. Input packets regenerate identically from the pinned seed/source law. No Eye input is needed.

## Rebuild controls and development stages

The committed source already contains the budget amendment. `prepare_budget.py` was a **one-time original-run constructor** and must not be rerun on the published amended source. It preserved the pilot revision in `PILOT_CODE_SNAPSHOT.json` and ignored `pre_budget_` source copies. It changed only time allocation, keeping the same8640s worst-case main allowance plus1200s reserve; no model/source/null/class/verdict change occurred.

For a full workflow audit in a new owned copy, also copy `PREASSERT_SUPPLIED.json`. Reset the deadline in memory before calling modules (or update only that new copy's clock origin before creating a new local freeze). The original call order was:

1. Supplied-key measurements in `PREASSERT_SUPPLIED.json` before reader-specific assertions.
2. `controls.guards()`, `controls.correspondence()`, `controls.extra_correspondence()`, `controls.rehearsal()`.
3. `stages.pilot()`; curve24/48/72/108 atN8/A3,3pairs/point, then fourth-pair/300s selection and separate C0 diagnostic.
4. After a PASS pilot, `budget_supplied.measure()`, then `budget_rehearsal.budget_rehearsal()` through the same `pipeline.execute_cohort` entry.
5. `stages.mainrun()`; only after the full144-output seal does it grade and finalize.
6. `curve_analysis.analyze()`, `rehearsal_bits.analyze()`, `pilot_counterexamples.analyze()`, `projection_summary.analyze()`, `main_bounds.analyze()`, `main_counterexamples.analyze()`, `information_limits.analyze()`.
7. `deliver.render_note()`/`deliver.update_ledger()` for the original delivery only; do not edit the shared ledger for a replay.
8. `stages.manifest()` under the same fresh deadline origin.

A minimal in-memory clock reset is:

```python
import datetime
import experiment, pipeline, controls, stages
now = datetime.datetime.now(datetime.timezone.utc)
for module in (experiment, pipeline, controls, stages, experiment.enc):
    module.START = now
```

Imports must resolve to the new owned copy. Import later budget modules after this reset so they inherit the new origin. Never overwrite the original results or treat this exposed-seed rebuild as new validation. A pilot rerun can select differently because its time limits are hardware/load conditional; use the frozen replay recipe above for the exact original main settings.

## Receipts and stopped branches

`GENERATED_MANIFEST.json` records SHA256/size for ignored packets, outputs, corruption fixtures, logs and archived pilot sources. All complete cohorts have separate seal/closed/finalized receipts. Both full rehearsals use the same two throwaway pairs; they are two software-route checks, not four independent scientific pairs. Every enumerated witness is checked by gather re-encryption and an independent card-position scatter/decode implementation, then by the disclosed equality/known-prefix constraints. Code/packet/output hashes, exact set blocking and deterministic input seed replay are checked before finalization.

The original36 correspondence cases deliberately reuse322002000..005 unchanged. Extra fibres use332002100..102. Rehearsal332001000..001, explicit LF4 guard search332003000 onward, curve332010000+100*index..+2, fourth pair+3, optionalN10 pilot332020000+100*index..+3, separateC0 pilot332030008, frozen main332000000..011. The unused322000000 main namespace was never drawn.

If a pilot time limit interrupts its final cohort, `recover_pilot_stop.py` reads only complete sealed grades, preserves the unfinished cohort ungraded, and recovers a selection only if four actual cases/reader establish>=3 complete within300s and every larger candidate is ruled out. Otherwise it records STAGE2_TIME_LIMIT. This adapter and `deliver_stop.py` were not needed by the successful original selection.

Curve/main certified-bound helpers preserve raw found counts. A zero-witness time-capped plant still has the independently verified generating class, certifying>=1class/>=0bits. A censored regression is neither a bound nor an estimate of the true information slope. Projection summaries separate key tuples from distinct named plaintexts without changing the frozen verdict. Counterexample files retain only representative legal alternatives below98%; they make no new solver calls and cannot turn a cap into an exhaustive pass.
