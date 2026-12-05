#!/usr/bin/env bash
# Run from any working directory. All generated files stay in the W369 directories.
set -euo pipefail

cd "$(dirname "$0")/../../.."
source_dir=scripts/work/W369
bulk=generated/work_W369
results=results/work/W369
w369_compile_tmp="$PWD/$bulk/compile_tmp"
mkdir -p "$w369_compile_tmp" "$results"
printf '*\n' > "$bulk/.gitignore"
date -u '+W369 start %Y-%m-%dT%H:%M:%SZ'

for name in screen replay audit_toys equal_size count_screen specificity fiber_likelihood heterogeneity repeat_positive conditional_mcmc annealing; do
    env TMPDIR="$w369_compile_tmp" clang++ -std=c++17 -O3 -Wall -Wextra -Wpedantic "$source_dir/$name.cpp" -o "$bulk/$name"
done

"$bulk/screen" "$bulk/primary.bin" "$results/primary.tsv"
"$bulk/replay" "$bulk/primary.bin" "$bulk/replay.tsv"
python3 -B "$source_dir/primary_report.py" "$results/primary.tsv" "$bulk/replay.tsv" "$bulk/primary.bin" "$results/primary.json"
"$bulk/audit_toys" > "$results/toy_fibers.tsv" 2> "$results/toy_audit.txt"

"$bulk/equal_size" "$results/equal_size.tsv" "$bulk/equal_parents.bin" "$bulk/equal_refs.bin"
python3 -B "$source_dir/rank_report.py" equal "$results/equal_size.tsv" "$results/equal_summary.json"
python3 -B "$source_dir/equal_replay.py" "$results/equal_size.tsv" "$bulk/equal_parents.bin" "$bulk/equal_refs.bin" "$results/equal_replay.json"
python3 -B "$source_dir/source_replay.py" "$results/primary.tsv" "$bulk/primary.bin" "$results/equal_size.tsv" "$bulk/equal_parents.bin" "$results/source_replay.json"

"$bulk/count_screen" "$bulk/count_scores.tsv" "$bulk/occupancy.tsv"
python3 -B "$source_dir/coverage_replay.py" "$bulk/occupancy.tsv" "$results/coverage.json"
python3 -B "$source_dir/rank_report.py" counts "$bulk/count_scores.tsv" "$results/count_summary.json"

"$bulk/specificity" "$bulk/specificity.tsv" "$bulk/specificity_selected.bin" "$bulk/independent_coverage.tsv"
python3 -B "$source_dir/specificity_report.py" "$bulk/specificity.tsv" "$bulk/specificity_selected.bin" "$bulk/independent_coverage.tsv" "$results/coverage.json" "$results/specificity_summary.json"

"$bulk/fiber_likelihood" "$bulk/fiber_likelihood.tsv" "$bulk/fiber_replay.bin"
python3 -B "$source_dir/fiber_report.py" "$bulk/fiber_likelihood.tsv" "$bulk/fiber_replay.bin" "$results/fiber_summary.json"

python3 -B "$source_dir/normalizer_input.py" "$results/coverage.json" "$bulk/heterogeneity_norms.tsv"
"$bulk/heterogeneity" "$bulk/heterogeneity_norms.tsv" "$bulk/heterogeneity.tsv" "$bulk/bundle_selected.bin" "$bulk/bound_intervals.tsv"
python3 -B "$source_dir/heterogeneity_report.py" "$bulk/heterogeneity.tsv" "$bulk/bundle_selected.bin" "$bulk/bound_intervals.tsv" "$bulk/heterogeneity_norms.tsv" "$results/heterogeneity_summary.json"

"$bulk/repeat_positive" "$results/repeat_positive.tsv" "$bulk/motif_parents.bin" "$bulk/motif_selected.bin"
python3 -B "$source_dir/repeat_positive_report.py" "$results/repeat_positive.tsv" "$bulk/motif_parents.bin" "$bulk/motif_selected.bin" "$results/repeat_positive.json"

"$bulk/conditional_mcmc" "$bulk/conditional_mcmc.tsv" "$bulk/mcmc_selected.bin"
python3 -B "$source_dir/conditional_mcmc_report.py" "$bulk/conditional_mcmc.tsv" "$bulk/mcmc_selected.bin" "$results/conditional_mcmc_summary.json"
python3 -B "$source_dir/chart_robustness.py" "$results/primary.tsv" "$bulk/primary.bin" "$results/chart_robustness.json"
"$bulk/annealing" "$bulk/annealing.tsv" "$bulk/annealing_trace.tsv"
python3 -B "$source_dir/annealing_report.py" "$bulk/annealing.tsv" "$bulk/annealing_trace.tsv" "$results/annealing_summary.json"
python3 -B "$source_dir/manifest.py"
date -u '+W369 end %Y-%m-%dT%H:%M:%SZ'
