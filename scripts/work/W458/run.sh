#!/bin/sh
set -eu
for stage in screen replay clock_check order_space recheck outgoing certificate verify_controls carrier tabs; do
    python3 -B "scripts/work/W458/$stage.py"
done
