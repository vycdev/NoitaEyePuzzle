#!/bin/sh
# From the repository root. Replaces W628 own outputs only. For read-only replay use verify.py.
set -eu
src=scripts/work/W628
out=results/work/W628
tmp=generated/work_W628
mkdir -p "$tmp" "$out"
export TMPDIR="$PWD/$tmp" CLANG_MODULE_CACHE_PATH="$PWD/$tmp/cache"
compile() { clang++ -O3 -std=c++17 "$src/$1.cpp" -o "$tmp/$2"; }
run() { name=$1; shift; python3 -B "$src/$name.py" "$@"; }
for name in lp cover extended local joint_lp; do compile "$name" "$name"; done
compile price strong
for stage in solve audit controls subsets improve sat branch close; do run "$stage"; done
run price strong
run bound strong
run native body 1000 10000 1
run native payload 1000 10000 2 80
run curve body 3
run curve payload 4
run intermediate payload 4 14 500 3000 0 0
for j in 3 2; do
    run middle body "$j" "$((21-2*j))" 500 3000 1 60 payload_at4
    run middle payload "$j" "$((19-j))" 500 3000 1 70 payload_at4
done
run middle body 1 19 1500 5000 2 80 body_at2
run middle payload 1 20 1500 5000 2 80 payload_at2
for frame in body payload; do
    run restrict "$frame"
    run joint_sets "$frame" 5
done
run final_pairs
run local body 60000 3,136
run local payload 30000 9
python3 -B - <<'PY'
import sys
sys.path.insert(0,'scripts/work/W628')
from local import Mover,TMP
Mover('payload').run([9,6],90000,1,TMP/'payload_move_9.json')
PY
run collect 3_136 9_6
run all_six
run verify
