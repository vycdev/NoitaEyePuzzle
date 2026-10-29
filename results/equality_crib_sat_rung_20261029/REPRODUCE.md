# Reproduce step322's development failure

Use Python3.12 with python-sat1.9.dev17 / CaDiCaL195; no new package or public data is needed. Set all numerical thread pools to one; the experiment does this before imports. Repository-local `generated/` holds packets, sealed outputs, corruption fixtures and logs. The historical encoder and physical checker are byte-identical copies of the named step318 files; no old truth packet is imported.

From the repository root, on the original clock window:

```
/Users/vycdev/eyeloop/venv/bin/python results/equality_crib_sat_rung_20261029/controls.py
```

This intentionally reproduces the recorded assertion failure; do not run `stages.py pilot` or `stages.py main` after it. Both demand the missing successful rehearsal receipt. The fixed original UTC clock must not be silently changed to resume this run after its window; a later authorized replication needs a new run and preserved historical receipts.

The two throwaway pair seeds are322001000–322001001; full-size supplied-control seed322001010; the six correspondence seeds322002000–322002005 are shared across readers. No pilot seeds or main seeds322000000–322000011 were generated. The prospective menu/runner is retained as unvalidated scaffolding. The complete generation, serialization, solve, seal, grade, re-encryption, independent physical replay, null and report-writing route ran for all24 rehearsal outputs before the additional control failed. Hash, scientific witness, count and seed corruption rejection, real timeout and explicit contradictory-crib UNSAT branches ran before that failure, but the aggregate success receipt was never reached; these are chronology/source observations, not a later repaired rehearsal.

The original low-priority command was `nice -n10` followed by the controls command, redirecting to `generated/controls.log`. macOS rejected the priority change and ran the command at its existing priority. No priority retry, process intervention, settings change, download or installation occurred.

`closeout.py` only packages existing receipts after the stop and writes the generated manifest; it does not run a solver or generate cases. `fold_stage0.py` is a one-time administrative fold and must not be replayed after its pending handoffs have been deleted.
