#!/bin/sh
set -eu
Q=scripts/work/W622
sh "$Q/build.sh" linear trim
python3 -B "$Q/bidegree.py"
python3 -B "$Q/linear.py"
python3 -B "$Q/trim.py" controls
for direction in 0 1; do
    python3 -B "$Q/trim.py" "$direction" 0
    python3 -B "$Q/trim.py" "$direction" repair
done
