#!/bin/sh
set -eu
mkdir -p generated/work_W483
export TMPDIR="$PWD/generated/work_W483"
for program in enumerate calibrate
do
  if [ "$(uname)" = Darwin ]; then
    /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -O3 -fno-modules "scripts/work/W483/$program.cpp" -o "$TMPDIR/$program"
  else
    c++ -std=c++17 -O3 "scripts/work/W483/$program.cpp" -o "$TMPDIR/$program"
  fi
done
