#!/bin/bash
# Repository root. Use ignored replay receipts, never overwrite the originals.
set -euo pipefail
export W752_REPLAY=1 PYTHONDONTWRITEBYTECODE=1
S=scripts/work/W752
G=generated/work_W752
mkdir -p "$G"
mkdir "$G/replay"
sh "$S/build.sh" rebuild pair paircheck tiny controls math decide core cycles minimal roots
python3 -B "$S/rebuild.py"
payload() {
    python3 -B -c "import sys; sys.path.insert(0,'scripts/work/W752'); import rebuild; print(rebuild.w.payload())"
}
suite(){
    local suffix=$1
    shift
    "$G/tiny" "$@" > "$G/tiny$suffix.log"
    python3 -B "$S/plants.py" | "$G/controls" "$@" > "$G/controls$suffix.log"
}
pass(){
    python3 -B "$S/run.py" "$@"
    python3 -B -c "import json,sys; sys.exit(int(bool(json.load(open('$G/replay/pass$1.json'))['verified'])))"
}
suite ''
pass 0 0 240 240
pass 1 32 180 250
suite 4 times
pass 2 32 180 250
suite 5 times deep
pass 3 256 360 480
"$G/math" > "$G/math.log"
suite 6 times deep slots
pass 4 512 550 630
for label in core cycles minimal; do
    payload | "$G/$label" > "$G/$label.log"
done
payload | "$G/roots" "$G/replay/pass0.csv" > "$G/roots.log"
suite 7 times deep slots back
pass 5 1536 1250 1250
python3 -B "$S/summarize.py" 6
