#!/bin/bash
# W776 reproduction from the repository root (Windows original: clang 21.1.8, Python 3.12).
# Works in an ignored folder; no witness is written anywhere.
set -euo pipefail
W=generated/work_W776; mkdir -p "$W"/data "$W"/build "$W"/out "$W"/res; printf '*\n' > "$W/.gitignore"
cp data/derived/messages.json data/derived/trigrams.csv "$W/data/"
cp data/reference_texts/kalevala_english_pg5186.txt "$W/data/kal_en.txt"
cp data/reference_texts/kalevala_finnish_pg7000.txt "$W/data/kal_fi.txt"
cp -r scripts/work/W776 "$W/s"
W700="$PWD/scripts/work/W700" B="$W/build" sh scripts/work/W776/build.sh
cd "$W"; cp s/core776.hpp build/
E="-DW776_SEED=234899046LL -DW776_TURNS=4484 -DW776_NULL=0"
for x in test776 decide776 diag776; do clang++ -O3 -std=c++17 -w $E -Ibuild -Is s/$x.cpp -o build/$x; done
python3 -I s/payload776.py eye data > build/eye.txt
python3 -I s/payload776.py seeds data > build/seeds.txt
i=0; while read s T; do clang++ -O3 -std=c++17 -w -DW776_SEED=${s}LL -DW776_TURNS=$T -DW776_NULL=1 -Ibuild -Is s/decide776.cpp -o build/decide776_deal$i; i=$((i+1)); done < build/seeds.txt
for k in 0 1 2 3 4 5 6 7; do python3 -I s/payload776.py relabel$k data > build/relabel$k.txt; done
# C1, C2
./build/test776 1000 < build/eye.txt > out/c1_tiny.txt
for k in 0 1 2 3 4 5 6 7; do python3 -I s/plants776.py data $k > build/plant$k.txt 2> build/plant$k.json
  a=$(python3 -I -c "import json;d=json.load(open('build/plant$k.json'));print(d['dr'],d['step'],d['lo'],d['id'],d['s'])")
  ./build/decide776 one 6 8 $a check < build/plant$k.txt | grep -v '^WIT'; done > out/c2_plants.txt
# Eye decision with checker, false copies, nulls (decide776.exe on Windows)
python3 -I s/replay776.py out/eye_68.log build/eye.txt 234899046 4484 6 8 -- ./build/decide776 all 6 8 check
python3 -I s/replay776.py out/eye_67.log build/eye.txt 234899046 4484 6 7 -- ./build/decide776 all 6 7
python3 -I s/replay776.py out/eye_78.log build/eye.txt 234899046 4484 7 8 -- ./build/decide776 all 7 8
sed -i 's|\.exe||g' s/nulls776.sh; bash s/nulls776.sh deal0 deal1 deal2 deal3 deal4 deal5 deal6 deal7 relabel0 relabel1 relabel2 relabel3 relabel4 relabel5 relabel6 relabel7
# post hoc
./build/diag776 6 8 < build/eye.txt > out/diag_68.txt; ./build/diag776 6 7 < build/eye.txt > out/diag_67.txt
python3 -I s/fork776.py data 2000 > out/fork.json
python3 -I s/summarize776.py res
