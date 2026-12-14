#!/bin/bash
# W745N reproduction (Linux/WSL with g++ and python3; run from the repository root).
# 1. Extract the W700/W724/W745 sources and inputs from the W745 commit into ~/w745n/src.
# 2. Patch eye-only constants into macros (patch.sh prints every changed line).
# 3. Build eye and relabel binaries; deal binaries are built per null by run.py.
# 4. Run the eyes, then 19 relabelled-glyph and 19 other-deal nulls (15 at a time), then summarize.
set -euo pipefail
H=~/w745n
mkdir -p $H/src $H/scripts
git archive c531cf108 scripts/work/W700 scripts/work/W724 scripts/work/W745 data/derived/messages.json \
    data/derived/trigrams.csv results/work/W671/deck.json results/work/W700 results/work/W724 | tar -x -C $H/src
cp scripts/work/W745N/*.sh scripts/work/W745N/*.py $H/scripts/
bash $H/scripts/patch.sh $H/src $H/pt > $H/patch_receipt.txt
bash $H/scripts/build.sh $H/pt $H/bin/eye 234899046 4484 0 rebuild pair paircheck decide
bash $H/scripts/build.sh $H/pt $H/bin/relabel 234899046 4484 1 rebuild pair paircheck decide
(cd $H && python3 -B scripts/run.py eye 0 > runs_eye.log)
bash $H/scripts/launch.sh 19 15
(cd $H && python3 -B scripts/summarize.py runs results)
