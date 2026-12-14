#!/bin/bash
# launch.sh N PAR : run relabel 0..N-1 and deal 0..N-1, PAR at a time, interleaved.
# A job whose result.json already exists is skipped (a result is written only on completion).
set -u
cd ~/w745n
N=$1; PAR=$2
mkdir -p logs
for k in $(seq 0 $((N-1))); do
  for kind in relabel deal; do
    name=$(printf '%s%02d' $kind $k)
    [ -f runs/$name/result.json ] && echo "done $kind $k rc=skip" >> launch.log && continue
    echo "$kind $k"
  done
done |
  xargs -P "$PAR" -L 1 bash -c 'python3 -B scripts/run.py "$0" "$1" > "logs/$0$1.log" 2>&1; echo "done $0 $1 rc=$?"' >> launch.log
