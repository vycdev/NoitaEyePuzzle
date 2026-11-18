# Launch and grade gate38_1411

From lane 3 after `longbudget_1394` writes its final `RESULT.json`, grade `1378_en1` and `1389_fi1` at all four cutoffs. The grader reads the old job copy and archives both finished attempts, the packets, revealed practice witnesses and replay assets under `generated/g38r1411/lb1394/`. It invokes the frozen ordinal replay if a cutoff witness was evicted. Submit only after grading and copying succeed.

```sh
set -e
p=/Users/vycdev/eyeloop/venv/bin/python
r=results/gate38ready_1411_20261118
"$p" -B scripts/g38r1411_grade.py remaining
git add -- "$r/lb1394_remaining"
"$p" -B scripts/check_artifact_budget.py
git commit -m "Grade the final two long-budget practice cases"
git push origin main
mkdir -p results/longjob/generated
cp "$r/REQUEST_READY.json" results/longjob/generated/REQUEST.json
```

After `gate38_1411` completes, copy its output and working tree before another request. The frozen grader needs the selected witnesses and both banks at the paths recorded in the output seal.

```sh
set -e
p=/Users/vycdev/eyeloop/venv/bin/python
run=results/gate38_1411/generated
job=/Users/vycdev/code/NoitaEyePuzzle-longjob-gate38_1411/$run
guard=results/guard38_1404_20261118
"$p" -B -c 'import json,sys; assert json.load(open(sys.argv[1]))["status"] == "complete"' "$job/RESULT.json"
mkdir -p "$run"
cp -cR "$job/work" "$run/"
cp "$job/RESULT.json" "$job/PROGRESS.json" "$job/JOB_SEALED_OUTPUTS.json" "$run/"
cp "$run/JOB_SEALED_OUTPUTS.json" "$guard/"
git add -- "$guard/JOB_SEALED_OUTPUTS.json"
"$p" -B scripts/check_artifact_budget.py
git commit -m "Seal all five fresh GUARD38 outputs before grading"
git push origin main
git fetch origin main
"$p" -B scripts/gd1404_job.py grade /Users/vycdev/code/NoitaEyePuzzle-lane2
git add -- "$guard/JOB_GRADE.json"
"$p" -B scripts/check_artifact_budget.py
git commit -m "Grade the sealed fresh GUARD38 puzzle gate"
git push origin main
```

If a push is rejected, run `git pull --rebase origin main` and retry the push before proceeding. Keep the generated witnesses and banks until grading and collection are complete.
