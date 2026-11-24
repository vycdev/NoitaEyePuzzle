# Reproduce SHAREDNAME1741

Use macOS, the repository root, `~/eyeloop/venv/bin/python`, the OR-Tools
version in `PROTOCOL.json`, and at least 6 GiB free. The original measured
start was 2026-11-24 20:00:54 UTC. For reproduction, use a disposable local
checkout at the delivery revision. Replace `START.json` there with a fresh
UTC start and `CLOCK_UPTIME_RAW` anchor, and clear `CLOCK.jsonl` there.
Timing fields and pins of newly measured receipts will differ. The pinned
1740 scientific inputs and the seeds stay fixed.

```sh
mkdir -p generated/sharedname_1741/tmp
printf '*\n' > generated/sharedname_1741/.gitignore
export TMPDIR="$PWD/generated/sharedname_1741/tmp"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
clang -O2 scripts/sh1723_footprint.c -o generated/sharedname_1741/footprint
clang -O2 -DSH1723_LIBRARY -dynamiclib scripts/sh1723_footprint.c \
  -o generated/sharedname_1741/footprint.dylib
for stage in 0 1 2; do
  generated/sharedname_1741/footprint 5368709120 1500 \
    ~/eyeloop/venv/bin/python -B scripts/sn1741_run.py "$stage" || break
done
```

If the Stage 2 worker exits with the CPU guard while reducing cores, the
committed pre-resume checkpoint can replay the measured completion path.
The archived partial result contains six settled branch verdicts and the
G2S core. Keep the fresh start anchor under the same total budget.

```sh
git show 62d3780aa:results/sharedname_1741_20261124/EYE.json \
  > results/sharedname_1741_20261124/EYE.json
generated/sharedname_1741/footprint 5368709120 600 \
  ~/eyeloop/venv/bin/python -B scripts/sn1741_resume.py
```

With all nine branch verdicts saved, run the audit.

```sh
generated/sharedname_1741/footprint 5368709120 600 \
  ~/eyeloop/venv/bin/python -B scripts/sn1741_audit.py
```

Stage 0 is the unchanged DIGITMAP1740 replay plus the new group controls.
Its replayed prior receipt is a byte comparison in memory. The only archive
read by the runner is the exact set pinned in DIGITMAP1740 Stage 0.
`SHAPES.json` gives all cycle menus and per-window compatible element
counts. `PILOT.json` includes seeds, draw counts, input digests and individual
verdicts. `EYE.json` gives the branch and deletion certificates. `AUDIT.json`
records the independent finite and component checks.

The supplied planting naming tests whether the exact table model accepts a
constructively legal instance. The generic and independently embedded null
packets receive no hints. On the Eye branches a rejected shape or orbit size
is encoded as an empty clause for CP-SAT. Every other call uses the full
naming and action table model. The cycle and orbit bounds preserve all fits.
