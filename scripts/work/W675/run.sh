#!/bin/sh
# Rebuild from the repository root, no downloads or dependency installation.
set -eu
S=scripts/work/W675
G=generated/work_W675
R=results/work/W675
mkdir -p "$G" "$R"
export TMPDIR="$PWD/$G" CLANG_MODULE_CACHE_PATH="$PWD/$G/cache" PYTHONDONTWRITEBYTECODE=1
run_python() { python3 -B "$S/$1.py"; }
compile_program() { clang++ -O3 -std=c++17 -fno-modules -Wall -Wextra "$S/$1.cpp" -o "$G/$2"; }
run_both() {
    exp="$1"
    exe="$2"
    source="$3"
    for index in 0 1; do
        if [ "$index" = 0 ]; then
            engine=transport
            suffix=fast
        else
            engine=physical
            suffix=physical
        fi
        if [ "$exp" = contradictions ]; then
            "$G/$exe" "$G/$source$index.in" "$R/trie.txt" "$engine" >"$G/$exp.$suffix"
        elif [ "$exp" = window ]; then
            "$G/$exe" "$G/$source$index.in" "$G/legal$index.in" "$engine" >"$G/$exp.$suffix"
        else
            "$G/$exe" "$G/$source$index.in" "$engine" >"$G/$exp.$suffix"
        fi
    done
    cmp "$G/$exp.fast" "$G/$exp.physical"
    cp "$G/$exp.fast" "$R/$exp.txt"
}
date -u
run_python screen
run_python replay
compile_program walk walk
for exp in timing legal; do
    run_python "$exp"
    run_both "$exp" walk "$exp"
done
run_python width
compile_program width width
run_both width width width
run_python delay
run_python windows
compile_program windows window
run_both window window window
run_python prefix
compile_program phase phase
run_both phase phase width
python3 -B "$S/product.py" projected
python3 -B "$S/product.py" physical
for exp in tails orders trie hold; do
    run_python "$exp"
    compile_program "$exp" "$exp"
    run_both "$exp" "$exp" "$exp"
done
compile_program contradictions contradictions
run_both contradictions contradictions trie
run_python verify
date -u
