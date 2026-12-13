#!/bin/sh
# From the repository root. Regenerates receipts (including fresh timings).
set -eu
Q=scripts/work/W622
sh "$Q/build.sh" cubic inverse mixed recount powers powercheck chart chartcheck quadratic
python3 -B "$Q/main.py"
python3 -B "$Q/matched.py"
for job in controls mixed recount; do python3 -B "$Q/extension.py" "$job"; done
sh "$Q/run_additional.sh"
for direction in 0 1; do python3 -B "$Q/trim.py" "$direction" 1; done
python3 -B "$Q/verify.py" --controls
for job in controls powers powercheck; do python3 -B "$Q/powers.py" "$job"; done
python3 -B "$Q/chart.py" controls
for direction in 0 1; do
    for job in chart chartcheck; do python3 -B "$Q/chart.py" "$job" "$direction"; done
done
for job in controls 0 1; do python3 -B "$Q/quadratic.py" "$job"; done
python3 -B "$Q/final_checks.py"
