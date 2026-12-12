# From repository root. No installation or persistent compiler caches.
set -eu
case "$1" in
    union|intersect|boundary|weighted) ;;
    *) exit 2 ;;
esac
mkdir -p generated/work_W506 results/work/W506
d="$PWD/generated/work_W506"
export TMPDIR="$d" TMP="$d" TEMP="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
python3 -B - <<'PY' > "$d/columns"
import sys
sys.path.insert(0,'scripts/work/W506')
from screen import inputs
packet=inputs()
for j in range(83):
    hit={x for row in packet for x in row[2+j::83]}
    print(''.join(str(int(x in hit)) for x in range(83)))
PY
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 scripts/work/W506/"$1.cpp" -o "$d/$1"
case "$1" in
    union)
        for route in 0 1; do
            "$d/union" "$route" < "$d/columns" > "results/work/W506/route$route.txt"
        done ;;
    weighted)
        case "$2" in 0|1) ;; *) exit 2 ;; esac
        "$d/weighted" "$2" < "$d/columns" > "$d/weighted$2.txt" ;;
    *) "$d/$1" < "$d/columns" > "results/work/W506/$1.txt" ;;
esac
