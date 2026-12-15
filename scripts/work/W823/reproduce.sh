#!/bin/bash
# From the repository root. No installations. Both searches are run
# serially here. Their individual process CPU limits are unchanged.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
s=scripts/work/W823
g=generated/work_W823
o=results/work/W823
mkdir -p "$g" "$o"
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
if [[ "${1:-}" = proof ]]; then
    python3 -B "$s/verify.py"
    exit
fi
python_bin="${PYTHON:-python}"
for prog in decision frontier spacing distance shared minimum wide classes phase alignment variants loose
do
    if [[ "$prog" = decision ]]; then
        clang++ -std=c++17 -Wall -Wextra -O3 -fsanitize=undefined -fno-sanitize-recover=all "$s/$prog.cpp" -o "$g/$prog"
    else
        clang++ -std=c++17 -Wall -Wextra -O3 "$s/$prog.cpp" -o "$g/$prog"
    fi
done
"$python_bin" -B "$s/practice.py"
"$python_bin" -B "$s/run.py"
"$python_bin" -B "$s/frontier.py"
"$python_bin" -B "$s/spacing.py" >"$g/space.log"
"$python_bin" -B "$s/distance.py" >"$g/distance.log"
"$python_bin" -B "$s/shared.py" prepare
for r in A B; do "$python_bin" -B "$s/shared.py" "$r" >"$g/clock$r.log"; done
"$python_bin" -B "$s/shared.py" compare
"$python_bin" -B "$s/minimum.py" prepare
for r in A B; do "$python_bin" -B "$s/minimum.py" "$r"; done
"$python_bin" -B "$s/minimum.py" collect
for name in wide truncated phase alignment variants
do
    "$python_bin" -B "$s/$name.py" prepare
    for r in A B; do "$python_bin" -B "$s/$name.py" "$r" >"$g/$name$r.log"; done
    "$python_bin" -B "$s/$name.py" compare
done
"$python_bin" -B "$s/cover.py" >"$g/cover.log"
"$python_bin" -B "$s/verify.py"
"$python_bin" -B "$s/joins.py"
"$python_bin" -B "$s/short.py"
"$python_bin" -B "$s/loose.py"
"$python_bin" -B "$s/stops.py" prepare
for r in A B; do "$python_bin" -B "$s/stops.py" "$r" >"$g/stops$r.log"; done
"$python_bin" -B "$s/stops.py" collect
"$python_bin" -B "$s/validate.py"
"$python_bin" -B "$s/audit.py"
