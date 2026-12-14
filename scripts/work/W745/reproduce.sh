#!/bin/bash
set -euo pipefail
S=scripts/work/W745
G=generated/work_W745
O=results/work/W745
sh "$S/build.sh" rebuild pair paircheck lower test interval negative decide
python3 -B "$S/prepare745.py"
payload() {
    python3 -B -c "import sys; sys.path.insert(0,'scripts/work/W745'); import prepare745; print(prepare745.payload())"
}
payload | "$G/lower" > "$G/lower.log"
python3 -B "$S/controls.py" | "$G/test" > "$G/test.log"
"$G/interval" > "$G/interval.log"
python3 -B "$S/controls.py" | "$G/test" enhanced > "$G/test2.log"
"$G/interval" enhanced > "$G/interval2.log"
payload | "$G/negative" > "$G/negative.log"
python3 -B "$S/decision.py" plants > "$G/forward.log"
python3 -B "$S/receipts.py" controls
python3 -B "$S/decision.py" decision
python3 -B "$S/receipts.py" manifest
