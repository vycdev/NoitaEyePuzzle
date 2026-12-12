#!/bin/sh
set -eu
export TMPDIR="$PWD/generated/work_W539"
mkdir -p "$TMPDIR"
compile() {
    tools=/Library/Developer/CommandLineTools
    if [ -x "$tools/usr/bin/clang++" ] && [ -d "$tools/SDKs/MacOSX.sdk" ]; then
        "$tools/usr/bin/clang++" -isysroot "$tools/SDKs/MacOSX.sdk" -std=c++17 -O3 "$@"
    else
        c++ -std=c++17 -O3 "$@"
    fi
}
src=scripts/work/W539
case "${1-}" in
  --burst) export W539_STOP=$(( $(date -u +%s) + 3600 ))
           compile -DBURST "$src/runs.cpp" -o "$TMPDIR/burst"
           burst_lane() {
               python3 -B "$src/burst.py" "$1" "$1"
               python3 -B "$src/burst.py" "$1" "$((1-$1))"
           }
           burst_lane 0 &
           lane=$!
           burst_lane 1
           wait "$lane"
           exit 0 ;;
  --clock) compile -DFOLDED "$src/period.cpp" -o "$TMPDIR/clock"
           exec python3 -B "$src/clock.py" ;;
  --pair) compile "$src/period.cpp" -o "$TMPDIR/pair"
          exec python3 -B "$src/pair.py" ;;
  --blocks|--runs) name=${1#--}
          compile "$src/$name.cpp" -o "$TMPDIR/$name"
          shift
          python3 -B "$src/$name.py" 0 "$@"
          exec python3 -B "$src/$name.py" 1 "$@" ;;
  --fold) compile -DFOLDED "$src/period.cpp" -o "$TMPDIR/period_folded" ;;
  --extend|"") compile "$src/period.cpp" -o "$TMPDIR/period" ;;
  *) exit 2 ;;
esac
python3 -B "$src/period.py" "$@"
