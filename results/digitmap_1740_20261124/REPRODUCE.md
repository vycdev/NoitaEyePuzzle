# Reproduce DIGITMAP1740

On macOS with Python 3.12 and clang, run from the repository root. The run uses the
existing XNU pre-exec guard from commit `6ceee4c52`. Stages run in sequence, each
with one process. All replay writes land in the ignored task directory.

```sh
mkdir -p generated/digitmap_1740/tmp
printf '*\n' > generated/digitmap_1740/.gitignore
export TMPDIR="$PWD/generated/digitmap_1740/tmp"
clang -O2 scripts/sh1723_footprint.c -o generated/digitmap_1740/footprint
clang -O2 -DSH1723_LIBRARY -dynamiclib scripts/sh1723_footprint.c \
  -o generated/digitmap_1740/footprint.dylib
export DIGITMAP1740_REPLAY=1
for stage in 0 1 2; do
  generated/digitmap_1740/footprint 5368709120 600 python -B scripts/digitmap_1740_run.py "$stage" || break
done
generated/digitmap_1740/footprint 5368709120 600 python -B scripts/digitmap_1740_audit.py
```

The replay creates new clock receipts. `STAGE0.json`, `PROTOCOL.json`,
`PILOT.json`, and `EYE.json` are deterministic. The audit command checks the
committed scientific receipts with an independent membership implementation.
`STAGE0.json` contains exact source pins and candidate arrows. `PILOT.json`
contains all scored plant arrows and packet hashes. No generated corpus or
synthetic source text is required or retained.
