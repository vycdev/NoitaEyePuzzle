#!/bin/bash
# W760 reproduction from the repository root. No witness is written anywhere.
set -euo pipefail
# 1. W745's rebuild of the W724 split (95,382 starts, 51,427 prior exclusions,
#    43,955 unresolved in 1,062 intervals); hashes compared after LF normalisation.
sh scripts/work/W745/build.sh rebuild pair paircheck
python3 -B -c "import sys; sys.path.insert(0,'scripts/work/W745'); import prepare745; prepare745.split()"
sh scripts/work/W760/build.sh
# 2. Controls: C1 tiny exhaustive (both split orders), C2 copy plants (both orders).
./generated/test760 tiny
./generated/test760 tiny copyfirst
python3 -B scripts/work/W760/controls760.py | ./generated/test760 plants
python3 -B scripts/work/W760/controls760.py | ./generated/test760 plants copyfirst
python3 -B scripts/work/W760/decision760.py plants
# 3. Eye decision (Tier 2 then Tier 1 per interval, copy-first order), with the
#    independent Python replay of any witness fed in memory.
#    NOTE: decision760.py expects the original W745 receipt at
#    results/work/W745_orig/split.json (copy results/work/W745/split.json there first).
python3 -B scripts/work/W760/decision760.py decision
# 4. Post-hoc diagnostics.
python3 -B -c "import sys; sys.path.insert(0,'scripts/work/W745'); import prepare745; print(prepare745.payload(),end='')" > generated/payload.txt
./generated/diag760 forced < generated/payload.txt
./generated/diag760 diag 3 4 5 < generated/payload.txt
./generated/diag760 diag 6 7 8 < generated/payload.txt
./generated/diag760 diag 9 10 < generated/payload.txt
./generated/diag760 diag 11 12 < generated/payload.txt
python3 -B scripts/work/W760/receipts760.py
