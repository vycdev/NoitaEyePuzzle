#!/bin/sh
# W760 build. Run from the repository root after W745's build.sh has
# redirected W724's headers into generated/work_W745 (prepare745.py split).
# Original run: Windows 11, clang 21.1.8 (x86_64-pc-windows-msvc), Python 3.12.
set -eu
G=generated/work_W745
mkdir -p generated
for name in decide760 test760 diag760; do
    clang++ -O3 -std=c++17 -I"$G" -Iscripts/work/W700 -Iscripts/work/W745 \
        scripts/work/W760/$name.cpp -o generated/$name
done
