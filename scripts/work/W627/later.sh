set -eu
d=generated/work_W627
s=scripts/work/W627
export TMPDIR="$PWD/$d"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
clang++ -O3 -std=c++17 "$s/later.cpp" -o "$d/later"
python3 -B - <<'PY' > "$d/later.txt"
import json
with open('generated/work_W627/in.txt') as f:
    for line in f:
        print(line,end='')
        if line.startswith('012345678 '):
            for i in range(9):print(next(f),end='')
            break
print(*[int(x==0) for x in json.load(open('results/work/W627/reach.json'))['41']['counts']])
PY
"$d/later" 0 < "$d/later.txt" > results/work/W627/even.txt &
pid=$!
"$d/later" 1 < "$d/later.txt" > results/work/W627/odd.txt
wait "$pid"
