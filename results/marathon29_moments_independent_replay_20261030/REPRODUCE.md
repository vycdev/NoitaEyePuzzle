# Reproduction and chronology

Use Python 3.12, NumPy and gmpy2 2.3.2, one worker and one numerical thread. The runner's UTC deadline is the original task deadline less the 1,200-second delivery reserve. For a later replay, import `run521` and change only its `DEADLINE` variable to a future UTC timestamp in memory; this is a clock-only replay exception, not a change to scientific inputs or settings. The runner writes task-owned output files. Preserve the sealed original elsewhere before repeating `census` or `pilot`, since those modes replace their receipts. The rebuild mode refuses a pre-existing `generated/empty_rebuild` directory; move or remove that task-owned directory before a new reconstruction.

From the repository root, the executed sequence was:

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/precheck521.py
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/control521.py
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/run521.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/run521.py census
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/supplement521.py
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/compare521.py
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/rebuild521.py
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/validation521.py
/Users/vycdev/eyeloop/venv/bin/python results/marathon29_moments_independent_replay_20261030/render521.py notes/MARATHON29_MOMENTS_INDEPENDENT_REPLAY_20261030.md
```

For the empty-storage comparison, the adapter was rerun with `compare521.GEN` set to the rebuilt directory, after checking byte-identical rebuilt source/action, curve, exact, summary and numerical-prose files; the new and original comparison receipts match apart from UTC. The renderer was run twice, once to the note and once to `generated/empty_rebuild/report.md`, and those bytes were compared. The report renderer and historical-schema adapter were written post-seal. The numerical score, status, canonical comparison, verifier, and generated numerical prose consumers were frozen before the pilot. Supplementary weight and direct-register controls were added post-seal, not retrospectively credited to the pilot.

Step 490's `PILOT_SEAL.json` authenticates the historical `NATURAL_K.json`; its catalogue pins each public source and each normalized byte stream. The sources are read by explicit pinned lane-1 paths. The producer files are read only after our seal, verified against git commit `a22f2f36f15fe36445ccab9efaa9875ddce7783a`; the producer rational bulk is also matched to both its certificate and generated manifest. No producer numerical engine is imported.

The ignored bulk manifest is a receipt of this run; clocks and installed package caches are not deterministic. The independent original-seal hashes and reconstruction pins allow exact verification without rewriting them. No physical natural-prose groups or Eye data are inputs.
