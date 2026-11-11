# COPYVAL1314 reproduction and solver interface

Run serially from the repository with Python 3.12, scipy, python-sat and Apple
clang++. No installation or network fetch was needed. The runtime limits all
numerical libraries to one thread. Temporary files, libraries, seals and bulk
summaries live only in ignored `generated/cv1314`. The run charges every elapsed
UTC second against 9,000 seconds, starting 2026-11-11 09:51:55Z, and checks a
6 GiB free-disk launch floor before each stage and plant.

```
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cv1314_run.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cv1314_run.py stage1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cv1314_run.py stage2
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cv1314_run.py stage3
```

Use an isolated repository copy or new task-local output directory when
regenerating; the driver deliberately rejects overwriting a cohort or freeze.
`INPUT_PINS.json` names the exact historical inputs, including the four public
1279 books and 1311 development partitions. `FROZEN.json` pins scientific code,
inputs, selection, seeds, budgets, six feature bins, smoothing and success rule
before any new plant. `BULK_MANIFEST.json` gives bulk hashes and sizes.

Fresh plants are the 1310/1312 Eye-shaped source generator with two physical
punctures: ten per law/language/source arm, 120 distinct source/key seeds, no
resampling. Both rule outputs and window groups are persisted and hash-sealed
before the evaluator accesses their planted letters. This is algorithmic
separation within one serial process, not a claim of process-level isolation.
Alternative enumeration capped at 5,000 or 20 seconds is explicitly listed-only;
an unresolved minimum counts as failure even though its fallback emits only
background. The stopped 51-plant 1312 prefix is preserved separately and excluded.

`COPY_TIES_WEIGHTED.json` stores background once and `windows[].ties` as explicit
zero-based coordinate pairs. Each window is one retraction unit, with feature
bin, fresh counts, error weight and cost. The error weight is the Jeffreys
smoothed any-wrong-window incidence; the pair-rate field uses direct kept
nonbackground ties. Duplicate support across windows is dependent. The cost
for retracting the whole group is `-log(error_weight)`, paid once per window.
These costs are heuristic source/key-prior estimates, not authenticated Eye
probabilities or an independently calibrated decoder objective.

Load directly from a solver with:

```python
from cv1314_load import load
packet = load()                     # classes, tie_set, window groups, costs
wid = packet['windows'][0]['window_id']
retracted = load(dropped_windows=[wid])  # recomputes all transitive classes
```

The loader also has `--drop` and `--path` CLI options. This release retains IDs
1, 2, 3, 4, 8, 11 and 14; always read IDs from the artifact (unknown IDs are
rejected; the loader docstring's ID 0 is only an illustrative placeholder).
Never retain the original
spanning ties after retracting a window; rebuild background plus remaining
direct groups. Replace prior copy preferences rather than unioning them.
Background retains its separate conditional source premise. No named letters,
fitted Eye key, readable Eye text or recovery-gate credit is supplied.

Only the frozen `5+|weak` feature bin is populated in this cohort, for each
rule. All seven Eye windows use that bin. The trimmed bin has 10 wrong direct
pairs among 2,052 kept ties, and 10 any-error windows among 161 retained windows;
Jeffreys smoothing gives 0.0051144666 and 0.0648148148, respectively. Its cost is
2.7362210781 natural-log units per retracted window. The untrimmed bin has
206/2,625 wrong direct pairs and 101/194 any-error windows, with smoothed rates
0.0786367098 and 0.5205128205. Empty bins retain the frozen .5 prior and are
unused by this Eye set; no between-window risk differentiation was validated.
