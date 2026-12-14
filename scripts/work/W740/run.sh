#!/bin/sh
# Regenerate in the repository root. This version runs sequentially.
set -eu
s=scripts/work/W740
g=generated/work_W740
r=results/work/W740
mkdir -p "$g" "$r"
export PYTHONDONTWRITEBYTECODE=1
for step in core controls; do python3 -B "$s/$step.py"; done
for step in literal decision independent; do python3 -B "$s/screen.py" "$step"; done
python3 -B "$s/replay.py"
python3 -B "$s/free_input.py"
python3 -B "$s/pack.py"
for tool in cover all; do sh "$s/build.sh" "$tool"; done
for method in join origins; do
    for step in test data; do
        "$g/cover" "$method" "$step" >"$r/${method}_$step.json"
    done
    for step in control full; do
        "$g/all" "$method" "$step" >"$r/${method}_$step.json"
    done
done
for tool in delay coupled; do
    sh "$s/build.sh" "$tool"
    if [ "$tool" = delay ]; then steps="graph gap"; else steps="reach walk"; fi
    if [ "$tool" = delay ]; then plants=delay_plants; else plants=feedback_plants; fi
    python3 -B "$s/$plants.py"
    for step in tiny plants $steps; do
        "$g/$tool" "$step" >"$r/${tool}_$step.json"
    done
done
for tool in span period address split switch; do
    sh "$s/build.sh" "$tool"
    case "$tool" in
        span) steps="subset orders" ;;
        period) steps="masks direct" ;;
        split) python3 -B "$s/split_input.py"
               steps="offsets intervals" ;;
        switch) python3 -B "$s/switch_plants.py"
                steps="plants run" ;;
        address) python3 -B "$s/address_input.py"
                 steps="plants run" ;;
    esac
    if [ "$tool" = split ]; then controls=controls; else controls=tiny; fi
    for step in $controls $steps; do
        "$g/$tool" "$step" >"$r/${tool}_$step.json"
    done
done
python3 -B "$s/check.py"
