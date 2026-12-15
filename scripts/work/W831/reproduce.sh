# Run from the repository root in an isolated worktree. Writes the W831
# receipts. For a read-only check use verify_local.py.
# check.py refreshes the summary receipt.
set -eu
dir=scripts/work/W831
sh "$dir/build.sh"
run_step() {
    program=$1
    shift
    python3 -B "$dir/$program.py" "$@"
}
run_step validation
run_step screen controls
run_step screen eyes
run_step proof
run_step wider controls
run_step wider eyes
run_step errors controls 0 5 full
run_step errors controls 5 8 min
run_step coordinate controls 0 8
run_step errors eyes 0 1 full
run_step coordinate eyes 0 1
run_step heads
run_step interval controls
run_step interval eyes
run_step depart controls
run_step depart eyes
run_step subsets 0
run_step subsets 1
run_step core_test
run_step trim 0
run_step trim 1
run_step gaps controls
run_step gaps reverse
run_step gaps forward
run_step gaps nobar2
run_step gaps nobar0
generated/work_W831/certificate
run_step free
run_step nulls831
run_step conditional
run_step sweep controls
run_step sweep eyes
run_step verify_local
run_step recheck
run_step clips
run_step minimum
run_step check
