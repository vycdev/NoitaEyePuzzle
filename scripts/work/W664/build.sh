#!/bin/sh
set -eu
mkdir -p generated/work_W664
if [ ! -e generated/work_W664/.gitignore ]; then
  printf '%s\n' '*' > generated/work_W664/.gitignore
fi
export TMPDIR="$PWD/generated/work_W664"
for program in "$@"
do
  if [ "$(uname)" = Darwin ]; then
    /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -O3 -fno-modules "scripts/work/W664/$program.cpp" -o "$TMPDIR/$program"
  else
    c++ -std=c++17 -O3 "scripts/work/W664/$program.cpp" -o "$TMPDIR/$program"
  fi
done
