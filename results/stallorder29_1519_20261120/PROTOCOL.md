# STALLORDER29 protocol

Use the 1510-pinned eager E+P formula, root exporter, archived floor reader layouts, and 1515 C1 recipe. All packets are opened synthetic practices. An eligible certificate must replay all nine ciphertext messages exactly under a legal key. A rescue requires a C1 pick with at least 1,007 of 1,027 correct characters. Grade the sealed pool and C1 decision against the opened answer. A wrong pick is below the threshold on a plant or any pick on the matched shuffle.

The private copy of the CaDiCaL300 backend applies the hook in the native decision function after the usual variable selection, before the usual sign selection. When the stock decision is an active hidden emission variable, advance to the first earlier group with an eligible unassigned emission. Use the native queue or score to break ties among that position's variables. Other stock variable choices and the clause stream, inference, and blocking rules are preserved. A hidden position represented by a shared emission group uses its first occurrence in the ordered list. O1 reverses the hidden positions within each message. O2 sorts messages by decreasing hidden count, with message index as the tiebreaker, and uses forward position order. O3 prioritizes hidden positions in matching nine-card ciphertext windows with at least three repeated observations and identical first-occurrence label patterns. A window pair in one message must be disjoint. O3 uses message and position order within both priority classes.

For each single order run, use 900 awake seconds, one search worker, a 4 GiB RSS watchdog and a 400-text ceiling. The clock includes child startup and formula build. Grade O1, O2, and O3 on German 1. If no order passes, grade all three on English 1. If both pilots miss, close. Freeze the qualifying order with the earliest certificate time for its eventual C1 pick, then use the time to any qualifying certificate and declared order as tiebreakers. For the portfolio, start from scratch in each of three fixed 300-second slots, in O1/O2/O3 order. Feed the first 400 distinct eligible texts in slot order to C1. Portfolio times in the pooled receipt use fixed slot offsets. Per-order times start at that child's launch.

Use the other archive stalls and German 2 and English 2 as solve controls. The shuffle is 1510's archived German 1 matched suffix shuffle, scored with German 1's table. Defer portfolios for cases that already pass the winning order while reserving the first no-harm and shuffle comparisons. Drop those deferred portfolios first, then the second no-harm case, then the last stall if necessary. Count rescues and wrong picks separately for the two arms. Gate credit requires two rescues by one arm, a silent shuffle, and successful selection on the tested solve controls. The pilot gives credit only to an arm that was run on its own budget.

To rebuild the task-local backend in an empty `generated/so1519/native` directory, run `~/eyeloop/venv/bin/python -B scripts/so1519_build.py` under an active recorded awake clock. The builder verifies the PySAT 1.9.dev17 source archive and compiles only CaDiCaL300 with a single Apple clang worker. Run `~/eyeloop/venv/bin/python -B scripts/so1519_experiment.py stage0` and then `~/eyeloop/venv/bin/python -B scripts/so1519_experiment.py run` in a clean task output directory, with the archived practice packets from the listed receipts available. Engine, source, language tables, exporter and task code hashes are in the freeze and per-run receipts. Ignored pool, decision, log and input artifacts are listed by byte size and SHA-256 in the stage receipts.

For a new replay, initialize the clock once in the new run's empty result directory before building.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import json, shutil, time
out = Path('results/stallorder29_1519_20261120')
out.mkdir(parents=True, exist_ok=True)
work = Path('generated/so1519')
work.mkdir(parents=True, exist_ok=True)
(work / '.gitignore').write_text('*\n')
with (out / 'START.json').open('x') as stream:
    json.dump({'start_utc': datetime.now(timezone.utc).isoformat(),
               'start_awake': time.clock_gettime(time.CLOCK_UPTIME_RAW),
               'free_bytes': shutil.disk_usage(work).free}, stream)
PY
```
