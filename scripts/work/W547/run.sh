#!/bin/sh
# From the project root. Sequential. No installation or external data.
set -eu
mkdir -p generated/work_W547 results/work/W547
export TMPDIR="$PWD/generated/work_W547" PYTHONDONTWRITEBYTECODE=1
dir=scripts/work/W547
for name in main replay order free disjoint checkslots omit local recover checkskip incidence distance mixed prefix finalcheck; do
    case "$name" in
        checkslots) sh "$dir/build.sh" slots ;;
        free|omit|recover|incidence|mixed|prefix) sh "$dir/build.sh" "$name" ;;
    esac
    python3 -B "$dir/$name.py"
done
