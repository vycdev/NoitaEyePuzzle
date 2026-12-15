#!/bin/sh
# Reproduce from repository root with stock Python 3 and clang++.
set -eu
src=scripts/work/W820
export PYTHONDONTWRITEBYTECODE=1
sh "$src/build.sh" check cover defer tight joint price steady whole moduli mixed color tape exchange split families wide_defer wide_joint wide_whole
w820_run() {
    task=$1
    shift
    python3 -B "$src/$task.py" "$@"
}
w820_run practice
w820_run model
w820_run decision
w820_run orbit controls
w820_run orbit pilot 65536
w820_run orbit forward &
first=$!
w820_run orbit reverse
wait "$first"
w820_run orbit null 65536
w820_run full
w820_run defer
for name in tight joint price steady whole; do w820_run deepen "$name"; done
w820_run retry
w820_run moduli
for level in 0 1 2; do w820_run frontier "$level"; done
w820_run mixed controls
w820_run mixed window
w820_run mixed forward &
first=$!
w820_run mixed reverse
wait "$first"
w820_run color
w820_run last_color
w820_run shapes
w820_run tape
w820_run conflicts
w820_run pergroup
w820_run exchange
w820_run split
w820_run families
w820_run family_edge
w820_run prefix
w820_run prefix_more
w820_run fresh
w820_run proofs
w820_run audit
