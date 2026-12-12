set -eu
d="$PWD/generated/work_W506"
export TMPDIR="$d" TMP="$d" TEMP="$d" CLANG_MODULE_CACHE_PATH="$d/modules"
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 scripts/work/W506/weighted.cpp -o "$d/packing"
for mode in 0 1; do
    "$d/packing" "$mode" 30 7 < "$d/columns" > "$d/packing30-7-$mode"
    head -1 "$d/packing30-7-$mode"
    for q in 14 13; do
        "$d/packing" "$mode" 45 "$q" < "$d/columns" > "$d/packing45-$q-$mode"
        head -1 "$d/packing45-$q-$mode"
    done
done
