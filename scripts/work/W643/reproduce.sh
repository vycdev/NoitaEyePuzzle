#!/bin/sh
# From the repository root. Runs serially, never more than one heavy job.
set -eu
s=scripts/work/W643
t=generated/work_W643
export PYTHONDONTWRITEBYTECODE=1
sh "$s/build.sh" screen replay pencil backward alternate altback trim trimback charts chartback mixed double lift
sh "$s/small.sh"
python3 "$s/run.py"
python3 "$s/replay.py"
python3 - <<'PY'
import sys
sys.path.insert(0,'scripts/work/W643')
from run import *
for name,f in [('payload',2),('body',0)]:
    (TMP/name).write_text(common.wire(frame(common.data(),f)))
PY
"$t/pencil" <"$t/payload" >"$t/count"
"$t/backward" <"$t/payload" >"$t/back"
python3 "$s/check.py"
"$t/alternate" <"$t/payload" >"$t/alt"
"$t/altback" <"$t/payload" >"$t/other"
python3 "$s/altcheck.py"
"$t/trim" <"$t/body" >"$t/trims"
"$t/trimback" <"$t/body" >"$t/undo"
python3 "$s/trimcheck.py"
"$t/charts" <"$t/payload" >"$t/charts.out"
"$t/chartback" <"$t/payload" >"$t/chartback.out"
python3 "$s/chartcheck.py"
python3 "$s/sensitivity.py"
"$t/mixed" <"$t/payload" >"$t/mix"
"$t/mixed" inverse <"$t/payload" >"$t/mixback"
python3 "$s/mixedcheck.py"
python3 "$s/swapcheck.py"
"$t/double" <"$t/payload" >"$t/dbl"
"$t/double" inverse <"$t/payload" >"$t/dblback"
python3 "$s/doublecheck.py"
python3 "$s/lift.py"
python3 "$s/commutator.py"
python3 "$s/local.py"
python3 "$s/audit.py"
python3 "$s/certificate.py"
python3 "$s/core.py"
python3 "$s/paircore.py" direct
python3 "$s/paircore.py" inverse
python3 "$s/paircore.py"
