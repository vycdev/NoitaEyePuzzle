#!/bin/sh
# From the repository root. Recreate only W601 receipts and local helpers.
set -eu
src=scripts/work/W601
sh "$src/build.sh"
for task in signs replay ending gaps textsupport verify_support padding compact \
    census check_census train predict rewards conditional second power flanks \
    roles links strata local
do
    python3 -B "$src/$task.py"
done
python3 -B "$src/joint_run.py" 0 108
python3 -B "$src/joint_run.py" 108 216
python3 -B "$src/joint_check.py"
python3 -B "$src/audit.py"
