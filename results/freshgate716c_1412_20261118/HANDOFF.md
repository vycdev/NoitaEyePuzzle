# Launch and grade FRESHGATE716C

Queue order is `longbudget_1394`, `gate38_1411`, then `freshgate716c_1412_20261118`. Finish grading and archiving the first two jobs before requesting this one. Run the following from lane 3. The runner copies its entire request source, so submit from the allowlisted intake. Lane 3 holds the evaluator answers under `generated/answers/` inside the results directory below.

```sh
set -e
p=/Users/vycdev/eyeloop/venv/bin/python
r=results/freshgate716c_1412_20261118
intake=/Users/vycdev/code/NoitaEyePuzzle-fg1412-intake
test ! -e "$intake"
git fetch origin main
if [ ! -d "$r/generated/launch_tree" ]; then
  "$p" -B scripts/fg1412_pack.py export
fi
cp -cR "$r/generated/launch_tree" "$intake"
(cd "$intake" && "$p" -B scripts/fg1412_job.py --verify-only)
mkdir -p "$intake/results/longjob/generated"
cp "$r/REQUEST_READY.json" "$intake/results/longjob/generated/REQUEST.tmp"
mv "$intake/results/longjob/generated/REQUEST.tmp" "$intake/results/longjob/generated/REQUEST.json"
```

After the job finishes, set `job` to the runner’s recorded clone path. `collect` checks `RESULT.json` and copies the five sealed attempts and progress files by hash. Publish the output seal and any cutoff witness replays before grading.

```sh
set -e
p=/Users/vycdev/eyeloop/venv/bin/python
r=results/freshgate716c_1412_20261118
job=/Users/vycdev/code/NoitaEyePuzzle-longjob-freshgate716c_1412_20261118
"$p" -B scripts/fg1412_grade.py collect --job-root "$job"
git add -- "$r/JOB_SEALED_OUTPUTS.json"
"$p" -B scripts/check_artifact_budget.py
git commit -m 'Seal fresh 7/16 puzzle outputs before opening answers'
git push origin main
"$p" -B scripts/fg1412_grade.py replay
git add -- "$r/WITNESS_REPLAYS.json"
"$p" -B scripts/check_artifact_budget.py
git commit -m 'Seal any reconstructed fresh 7/16 cutoff witnesses'
git push origin main
"$p" -B scripts/fg1412_grade.py grade
git add -- "$r/JOB_GRADE.json"
"$p" -B scripts/check_artifact_budget.py
git commit -m 'Grade the sealed four-hour 7/16 puzzle gate'
git push origin main
```

If a push is rejected, pull with `git pull --rebase origin main`, retry it, and continue after publication. The one-worker `replay` fills only gaps in the native cutoff snapshots and uses the original certificate order, scores, digests and times. The grader checks all four cutoffs and decides at the inclusive 14,400 s cutoff. Passing requires 3/4 plants at 1,007/1,027 or better with both legal keys replaying all nine messages exactly, plus a null that abstains with zero certificates at or above −2.46. Keep the pinned assets, packets, attempts and separate evaluator answers through grading.
