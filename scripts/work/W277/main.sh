#!/bin/sh
# Regenerate the frozen W277 screen from the repository root.
set -eu
py=~/eyeloop/venv/bin/python
scripts=scripts/work/W277
bulk=generated/work_W277
results=results/work/W277
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
utc() { date -u '+%Y-%m-%dT%H:%M:%SZ'; }
case "${1:-}" in
    groups)
        test -f "$results/qualification.json"
        "$py" -B "$scripts/bags.py" groups --utc "$(utc)"
        ;;
    physical|csv)
        source=$1
        for arm in first9 first5 independent; do
            "$py" -B "$scripts/bags.py" "$arm" --source "$source" --cpu 150 --utc "$(utc)"
            if [ "$source" = physical ]; then
                "$bulk/frontier" "$bulk/${arm}_physical.txt" 100 "$results/forward_$arm.json" "$(utc)" classify
            else
                "$bulk/join" "$bulk/${arm}_csv.txt" 100 "$results/join_$arm.json" "$(utc)"
            fi
        done
        ;;
    cover)
        for arm in first9 first5 independent; do
            "$py" -B "$scripts/cover.py" "$arm" --cpu 400 --conflicts 18000 --utc "$(utc)"
        done
        ;;
    *)
        printf '%s\n' 'usage: sh scripts/work/W277/main.sh groups|physical|csv|cover' >&2
        exit 2
        ;;
esac
