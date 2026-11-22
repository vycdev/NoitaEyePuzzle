# Replay ONESTEPCYCLE83

Synthetic replay has already regenerated the pilot byte for byte and
verified every saved certificate. A clean run of the commands below
matched all eight named receipts byte for byte, with a 13.332-second
awake checkpoint and 12.906 stage CPU seconds. No public or confirmation replay
remains authorized by this gate. For an independent clean run, use a
copy beneath the ignored task directory and copy only the files below.
The fixed corpora are local checked-in public reference editions.
No archives, hidden text or public glyph packets are needed.

```sh
set -e
origin="$PWD"
copy="$origin/generated/osc1623/replay"
mkdir -p "$origin/generated/osc1623"
printf '*\n' > "$origin/generated/osc1623/.gitignore"
for path in scripts/osc1623_cycles.py scripts/osc1623_footprint.py \
            scripts/osc1623_run.py scripts/osc1623_sealed_audit.py \
            scripts/cc1618_cycles.py scripts/ccc1621_charts.py \
            scripts/ccc1621_verify.py \
            results/overlap_1251_20261110/WINDOWS.json \
            data/reference_texts/kalevala_english_pg5186.txt \
            data/reference_texts/kalevala_finnish_pg7000.txt; do
  mkdir -p "$copy/$(dirname "$path")"
  cp "$origin/$path" "$copy/$path"
done
cd "$copy"
mkdir -p generated/osc1623/tmp results/onestepcycle83_1623_20261122
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export TMPDIR="$PWD/generated/osc1623/tmp" XDG_CACHE_HOME="$PWD/generated/osc1623"
python_bin="$HOME/eyeloop/venv/bin/python"
"$python_bin" - <<'PY'
import json
from pathlib import Path
import time
p = Path("generated/osc1623/start.json")
p.write_text(json.dumps(dict(start_utc="2026-11-22T17:59:07+00:00",
                            anchor_uptime=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                            conservative_initial_seconds=0)))
PY
for stage in preflight pilot audit decision; do
  df -Pk .
  if [ "$(df -Pk . | awk 'NR==2 {print $4}')" -lt 6291456 ]; then exit 1; fi
  if [ "$stage" = audit ]; then
    /usr/bin/time -p "$python_bin" scripts/osc1623_sealed_audit.py || exit
  else
    /usr/bin/time -p "$python_bin" scripts/osc1623_run.py "$stage" || exit
  fi
done
for name in FOOTPRINT TINY POSSIBLE FREEZE PILOT AUDIT AUDIT_ADAPTER GATE; do
  p="results/onestepcycle83_1623_20261122/$name.json"
  cmp "$origin/$p" "$p" || exit
done
```

The clock log is historical telemetry and will differ. The replay uses
the original start label in the freeze and a fresh uptime anchor to
enforce the budget. The audit adapter decodes a serialized tuple for
verification while leaving the frozen pilot scorer unchanged. No bulk
data or local cache is required as input for a later step.
