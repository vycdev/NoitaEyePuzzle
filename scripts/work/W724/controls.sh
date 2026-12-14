#!/bin/sh
set -eu
S=scripts/work/W724
G=generated/work_W724
for task in test plants tolerance paneltest memorytest idleplants wideplants; do
    if test "$task" = paneltest; then
        python3 -B "$S/control.py" panel | "$G/$task" > "$G/$task.log"
    else
        python3 -B "$S/control.py" | "$G/$task" > "$G/$task.log"
    fi
    cat "$G/$task.log"
done
