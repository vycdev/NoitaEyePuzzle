# Reproduce ARROWPRIOR1745

Run from the repository root on macOS. Use the Python, NumPy and SciPy
versions in `PROTOCOL.json` and the four public book files pinned there.
Use the original committed book versions or restore matching public copies.
The reader-biased arm uses the same source and reset seeds as the standard
arm, with a separate deterministic move-bias seed. The seed schedule is in
the protocol. Neither lane's sealed packets are needed for the pilot.

```sh
mkdir -p generated/arrowprior_1745/tmp
printf '*\n' > generated/arrowprior_1745/.gitignore
export AP1745_REPLAY=1
export TMPDIR="$PWD/generated/arrowprior_1745/tmp"
export TMP="$TMPDIR" TEMP="$TMPDIR" XDG_CACHE_HOME="$TMPDIR"
for stage in stage0 freeze pilot eye; do
  ~/eyeloop/venv/bin/python -B scripts/ap1745_run.py "$stage" || break
done
~/eyeloop/venv/bin/python -B scripts/ap1745_audit.py
```

Replay uses ignored `generated/arrowprior_1745/replay/` for new receipts and
the parent task directory for derived practice files. Run it after the
recorded experiment finishes. The fresh awake clock, replay locations and
freeze-revision fields differ from the delivery receipts. `DRAWS.json`
records physical replay and per-deck input hashes. `SCORES_SEAL.json` hashes
the 10-decimal score matrices before holdout grading. `PILOT.json` records
each deck's paired grades and the associated shuffle. `AUDIT.json` independently
recounts the ranked comparisons against the sealed score hashes. The score matrices,
learned weights, practice ciphertexts and reset labels stay ignored, and
the scripts regenerate them. Keep archived public inputs and commits intact.
