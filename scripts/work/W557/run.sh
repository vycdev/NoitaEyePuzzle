#!/bin/sh
set -eu
S=scripts/work/W557
D=generated/work_W557
mkdir -p "$D" results/work/W557
export TMPDIR="$PWD/$D" PYTHONDONTWRITEBYTECODE=1
python3 "$S/prepare557.py"
for prog in scan replay bounds hist gaps words islands free sample powercheck alias
do
    sh "$S/build.sh" "$prog"
done
"$D/scan"
"$D/replay"
"$D/bounds"
python3 "$S/slots.py"
"$D/hist"
"$D/gaps"
python3 "$S/pairs.py"
"$D/words"
"$D/islands"
python3 "$S/atlas.py"
"$D/free"
python3 "$S/resolve.py"
python3 "$S/power.py"
"$D/sample"
"$D/powercheck" T
"$D/powercheck" N
python3 "$S/extra.py"
python3 "$S/grade.py"
"$D/alias"
python3 "$S/finish.py"
