# Reproduce KNOWN25

Use the repository root, macOS and `~/eyeloop/venv/bin/python`. Keep historical files intact and use a fresh checkout with a new task clock for reproduction. The `CONTROL_INPUTS.json` receipt names the opened synthetic packets, evaluator provenance, fixed language tables and root exporter. Bulk paths are relative to this checkout unless an archive pin specifies an absolute path. Some opened practice inputs and evaluator witnesses live in lane 1. Copy only those named inputs if needed, or let the input adapter find and verify them there. The two search executables are Python files copied byte-for-byte with `git show`. Their original blobs are `7d46524947464340e3a4c125a2973d4bb3502e26` (1488 control) and `d47fd4afd91408affa7db5eb3c682461ab9d20ee` (1741ad1cc port).

Set up a fresh ignored working directory and initialize the awake clock.

```sh
mkdir -p generated/kn25_1493/tmp generated/kn25_1493/cache results/known25_1493_20261120
printf '*\n' > generated/kn25_1493/.gitignore
export TMPDIR="$PWD/generated/kn25_1493/tmp" TMP="$PWD/generated/kn25_1493/tmp" TEMP="$PWD/generated/kn25_1493/tmp"
export XDG_CACHE_HOME="$PWD/generated/kn25_1493/cache" PYTHONDONTWRITEBYTECODE=1
~/eyeloop/venv/bin/python -B - <<'PY'
import json, shutil, time
from datetime import datetime, timezone
from pathlib import Path

receipts = Path("results/known25_1493_20261120")
(receipts / "START.json").write_text(json.dumps(
    dict(utc=datetime.now(timezone.utc).isoformat(), clock="CLOCK_UPTIME_RAW",
         awake_clock=time.clock_gettime(time.CLOCK_UPTIME_RAW), free_bytes=shutil.disk_usage(".").free,
         hard_seconds=14400, stage0_seconds=2700, lane=2, step=1493)) + "\n")
PY
~/eyeloop/venv/bin/python -B scripts/kn25_1493_run.py stage0
```

For the recorded preflight, start from a clean output location. The controller splits the count across individual cases using at most two workers, then checks the same estimates and controls. The original serial count and four individual archive counts reached their time limits. The run retained both receipts, reused the seven verified roots and completed the counts with an equivalent counter that omits per-family bookkeeping. Six initial supplied-key checks hit their wall limits. The rerun brought their key values and implied prefix decks into the root as singleton domains, checked every singleton against the recorded native root and used the same engine formulas and full-message replays. Search inputs stayed unchanged.

After a Stage 0 pass, `kn25_1493_run.py freeze` publishes the frozen source, inputs, budgets, selection and admission rule. Use `pilot`, then `dev` only on the prescribed pass. Pilot and development decisions are sealed before answer-based grading. `kn25_1493_close.py` regenerates the bulk manifest and resource receipt. Counts and time-dependent pool sizes may vary with system load.

For a Stage 2 pass, write `generated/kn25_1493/fresh_candidates.json` with two English and two Finnish public-domain catalog editions using the book fields in `pf1474_panel.book_metadata`. `kn25_1493_fresh.py prepare` fetches and audits those works and publishes the source reservation and opaque seed commitments before `seal` generates the packets. `solve` exports the givens and fixed solver dependencies to the task's solver directory, runs the frozen portfolio when the clock permits and publishes outputs and C1 commitments. Run `grade` only after those commitments have been published. Use the new-clock procedure in [FRESH_HANDOFF.md](FRESH_HANDOFF.md) for the sealed handoff. Transfer the ignored evaluator seed file separately from the solver export. Fresh seeds are revealed only in the fresh grade receipt.
