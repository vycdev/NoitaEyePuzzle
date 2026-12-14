#!/bin/sh
# From the repository root. Run 'build' first, then A and B in either
# order (or concurrently). No shared outputs between A and B.
set -eu
d=scripts/work/W653
case "$1" in
build) sh "$d/build.sh" typed partition core charge cover omit cells lanes ;;
A)
    for job in routes local core arcs instants sensitivity heads extra necessary switch
    do
        python3 -B "$d/$job.py"
    done ;;
B)
    python3 -B "$d/boundary.py" typed
    python3 -B "$d/boundary.py" partition
    python3 -B "$d/depth.py"
    python3 -B "$d/charge.py" solve
    python3 -B "$d/charge.py" audit
    python3 -B "$d/omit.py" omit
    python3 -B "$d/omit.py" cover
    for job in price packing laneprices decide_lanes residual
    do
        python3 -B "$d/$job.py"
    done ;;
*) exit 2 ;;
esac
