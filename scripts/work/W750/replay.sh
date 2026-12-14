#!/bin/bash
# From the repository root. Builds only in the permitted temporary folder.
set -euo pipefail
s=scripts/work/W750
b=generated/work_W750
mkdir -p "$b" results/work/W750
export TMPDIR="$PWD/$b" CLANG_MODULE_CACHE_PATH="$PWD/$b/clang"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
if [ -x "$HOME/eyeloop/venv/bin/python" ]; then export PATH="$HOME/eyeloop/venv/bin:$PATH"; fi
for k in past future segment chronology split orders null_segment triangle shared_orders radius_tiny assignments substitutions null_forward; do
    clang++ -O3 -std=c++17 -Wall -Wextra "$s/$k.cpp" -o "$b/$k"
done
clang++ -O3 -std=c++17 -Wall -Wextra -DSMALL "$s/triangle.cpp" -o "$b/tiny"
clang++ -O3 -std=c++17 -Wall -Wextra "$s/radius.cpp" -o "$b/radius_checked"
for k in segment chronology; do
    clang++ -O3 -std=c++17 -Wall -Wextra -DMIXED "$s/$k.cpp" -o "$b/${k}_mixed"
done
if [[ "${1:-}" == build ]]; then exit; fi
python -B "$s/screen.py"
python -B "$s/free.py"
for t in past future compare; do python -B "$s/census.py" "$t"; done
for k in symmetric common_segment regions witnesses deal_domain shared; do python -B "$s/$k.py"; done
for t in dates counts check; do python -B "$s/prescribed.py" "$t"; done
for k in shared_witness outcomes orders null_segment split triangle tiny_null shared_orders radius_check changes assignments partition substitutions null_forward mixed_segment mixed_domain mixed_witness certificate audit; do
    python -B "$s/$k.py"
done
python -B "$s/recipe.py" check
