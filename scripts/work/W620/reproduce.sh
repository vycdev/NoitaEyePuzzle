#!/bin/sh
# Run in the repository root. All temporary outputs stay in generated/work_W620.
set -eu
d=scripts/work/W620
b=generated/work_W620
mkdir -p "$b" results/work/W620
export TMPDIR="$PWD/$b" CLANG_MODULE_CACHE_PATH="$PWD/$b/cache"
for program in census count6 diagonals groups joint reverse sparse split rank rank_replay coincident intersection
do
    clang++ -O3 -std=c++17 "$d/$program.cpp" -o "$b/$program"
done
python3 -B "$d/pillar.py"
python3 -B "$d/check.py" > "$b/recount.txt"
for program in plants audit_plants check_correction natural damage audit_damage bounds verify_bounds free split joint prose groups shared
do
    python3 -B "$d/$program.py"
done
python3 -B "$d/verse.py" diagonals
python3 -B "$d/verse.py" sparse
for program in rank rank_replay coincident intersection report
do
    python3 -B "$d/$program.py"
done
