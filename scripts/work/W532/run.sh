#!/bin/sh
# Regeneration from repository root, sequential, no extra packages.
set -eu
S=scripts/work/W532
D=generated/work_W532
mkdir -p "$D" results/work/W532
if [ ! -e "$D/.gitignore" ]; then echo '*' > "$D/.gitignore"; fi
python3 -B "$S/prepare.py"
for job in main degree robust period longnull prefix line gap reuse predict one; do
    if [ "$job" = prefix ]; then python3 -B "$S/conditional.py"; fi
    if [ "$job" = line ]; then python3 -B "$S/lines.py"; fi
    sh "$S/build.sh" "$job"
    "$D/$job" > "$D/$job.log"
done
python3 -B "$S/interval.py"
python3 -B "$S/audit.py"
