# Collect and grade FRESHGATE38

Run from lane 3 after the runner finishes. Keep the original `generated/fg1438/launch_tree` and its separate `generated/fg1438/answers` in lane 3. The runner copy records its answer purge in `results/freshgate38_1438_20261118/generated/FG1438_START.json`. The collector takes the outer copy path and reads the five frozen attempts from its `generated/fg1438/launch_tree` subdirectory.

```sh
set -e
cd /Users/vycdev/code/NoitaEyePuzzle-lane3
p=/Users/vycdev/eyeloop/venv/bin/python
r=results/freshgate38_1438_20261118
export LONGJOB_WORKERS=1
git fetch origin main
job=$("$p" -B - <<'PY'
import json
from pathlib import Path
runner = Path('/Users/vycdev/eyeloop/longjob')
paths = [runner / 'current.json', *runner.glob('history/freshgate38_1438_20261118-*/current.json')]
rows = [json.loads(path.read_text()) for path in paths if path.is_file()]
row = max((row for row in rows if row['name'] == 'freshgate38_1438_20261118'
           and row['step'] == 1438 and 'clone' in row), key=lambda row: row['accepted'])
print(row['clone'])
PY
)
"$p" -B scripts/fg1438_handoff.py collect --job-root "$job"
git add -- "$r/JOB_SEALED_OUTPUTS.json"
"$p" -B scripts/check_artifact_budget.py
git commit -m 'Seal fresh 3/8 puzzle outputs before opening answers'
git push origin main

"$p" -B scripts/fg1438_handoff.py replay
git add -- "$r/WITNESS_REPLAYS.json"
"$p" -B scripts/check_artifact_budget.py
git commit -m 'Seal reconstructed fresh 3/8 cutoff witnesses'
git push origin main

"$p" -B scripts/fg1438_handoff.py grade
git add -- "$r/JOB_GRADE.json"
"$p" -B scripts/check_artifact_budget.py
git commit -m 'Grade the sealed fresh 3/8 puzzle gate'
git push origin main
```

If a push is rejected, run `git pull --rebase origin main`, retry the push, and continue only after publication. The collector verifies the pinned result, all five case seals and their listed artifacts by hash. The replay command rebuilds only evicted witnesses and checks their original certificate ordinals, scores and digests. The grading command verifies both published seals before the frozen fg1412 grader opens the four lane-3 answers.

The grader reports all four inclusive cutoffs at 1,200, 3,600, 7,200 and 14,400 seconds. The final cutoff decides the gate. At least three plants must return via R2 with at least 1,007/1,027 correct and exact replay of all nine messages under both legal keys. The matched null must abstain with zero certificates at or above −2.46.
