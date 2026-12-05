#!/bin/sh
set -eu

cd "$(dirname "$0")/../../.."
w367_python=${W367_PYTHON:-"$HOME/eyeloop/venv/bin/python"}
w367_scripts=scripts/work/W367
w367_bulk="$PWD/generated/work_W367"
mkdir -p "$w367_bulk/tmp" results/work/W367
printf '%s\n' '*' > "$w367_bulk/.gitignore"
export TMPDIR="$w367_bulk/tmp"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1

run_python() {
    "$w367_python" -B "$w367_scripts/$1.py" "$2"
}

for w367_phase in "$@"; do
    case "$w367_phase" in
        compile) clang++ -std=c++20 -O3 scripts/work/W327/partition.cpp -o "$w367_bulk/partition" ;;
        qualify|audit) run_python replay "$w367_phase" ;;
        prepare|select|grade) run_python study "$w367_phase" ;;
        denominator-fit) run_python denominator_ablation fit ;;
        denominator-grade) run_python denominator_ablation grade ;;
        denominator-audit) run_python denominator_ablation audit ;;
        objective-bound)
            clang++ -std=c++20 -O3 scripts/work/W327/price_check.cpp -o "$w367_bulk/price_check"
            "$w367_python" -B "$w367_scripts/objective_bound.py"
            ;;
        projected-qualify) run_python projected_replay qualify ;;
        projected-prepare) run_python projected_order prepare ;;
        projected-select) run_python projected_order select ;;
        projected-grade) run_python projected_order grade ;;
        projected-audit) run_python projected_replay audit ;;
        stronger-fit) run_python stronger_search fit ;;
        stronger-grade) run_python stronger_search grade ;;
        full-prepare) run_python full_inventory prepare ;;
        full-select) run_python full_inventory select ;;
        full-grade) run_python full_inventory grade ;;
        full-audit) run_python full_inventory audit ;;
        full-histogram) "$w367_python" -B "$w367_scripts/full_histogram.py" ;;
        timing-only-draw) run_python timing_only draw ;;
        timing-only-fit) run_python timing_only fit ;;
        timing-only-grade) run_python timing_only grade ;;
        matched-pairs) "$w367_python" -B "$w367_scripts/matched_pairs.py" ;;
        transfer-rank-fit) run_python transfer_ranks fit ;;
        transfer-rank-grade) run_python transfer_ranks grade ;;
        full-histogram-gaps) "$w367_python" -B "$w367_scripts/full_histogram_gaps.py" ;;
        *) printf 'Unrecognized W367 phase %s\n' "$w367_phase" >&2; exit 2 ;;
    esac
done
