#!/bin/sh
# Regenerate in this checkout, invoked from the repository root.
set -eu
src=scripts/work/W822
gen=generated/work_W822
mkdir -p "$gen" results/work/W822
printf '*\n' > "$gen/.gitignore"
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/$gen"
sh "$src/build.sh" control screen width interval extended blocks affine returns exceptions panels error deadline schedule
python3 -B "$src/prepare.py"
python3 -B "$src/run.py"
(
    cd "$gen"
    ./width test all
    ./width list comparisons > width_list
    ./width pos comparisons > width_pos
    ./width list eyes >> width_list
    ./width pos eyes >> width_pos
)
for step in width interval extended blocks affine returns exceptions panels certificate brief error deadline schedule check
do
    python3 -B "$src/$step.py"
done
