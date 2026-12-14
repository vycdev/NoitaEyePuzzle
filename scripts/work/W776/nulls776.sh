#!/bin/bash
# W776 nulls, one lane: run listed nulls sequentially (same code as the Eye decision, no 2-D checker).
# usage: nulls776.sh relabel0 deal3 ...   (run from the work folder)
for x in "$@"; do
  case $x in
    relabel*) python -I s/replay776.py out/null_$x.log build/$x.txt 234899046 4484 6 8 -- ./build/decide776.exe all 6 8 ;;
    deal*) i=${x#deal}; read s T < <(sed -n "$((i+1))p" build/seeds.txt)
           python -I s/replay776.py out/null_$x.log build/eye.txt $s $T 6 8 -- ./build/decide776_deal$i.exe all 6 8 ;;
  esac
done
