# Reproduction and scope

Commands run from repository root, with `/Users/vycdev/eyeloop/venv/bin/python`, Node single-threaded with V8 pool size one, `UV_THREADPOOL_SIZE=1`, all numerical thread pools one, `EDIT_NAMESPACE=271000000`, `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle`, and temp/cache in this directory's ignored `generated/` tree. Source/core dependencies and the nine public books are pinned in INPUTS.json; the canonical detector/counter and block-null law are shared. Runtime requires the listed completed lane3 source tree and the public data root. No Eye inputs or saved answer artifacts are dependencies.

Pre-pilot controls (run in a fresh generated directory; the rehearsal controller creates fixed names and refuses overwrites):

```
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon22_tc4_lf4_independent_redteam_20261030/mechanics.py > results/marathon22_tc4_lf4_independent_redteam_20261030/generated/toy.json
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon22_tc4_lf4_independent_redteam_20261030/extra_controls.py > results/marathon22_tc4_lf4_independent_redteam_20261030/generated/extra_controls.json
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon22_tc4_lf4_independent_redteam_20261030/pipeline.py stage rehearsal '[383000001,383000000]'
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon22_tc4_lf4_independent_redteam_20261030/rehearsal_controls.py
```

Pilot and main commands use `pipeline.py stage NAME '[TRIALS]'`, with pilot trials `[383010003,383010000,383010004,383010001]` and main trials exactly the 16 IDs in MAIN_FREEZE.json; repeat with empty `pilot_rebuilt` and `main_rebuilt` names. Each stage calls the shared source/base core, own physical mechanics, copied frozen null routing and shared detector/counter, then reloads and validates. `compare.py` authenticates producer streams against GENERATED_MANIFEST.json, selects only the frozen IDs and two arms, and compares sealed products. `final_report.py DESTINATION` renders the post-comparison prose. Report generator timing is a disclosed protocol deviation. `CHECKPOINT.json` is the earlier incomplete checkpoint, preserved as history; COMPARISON.json is the final result.

Regenerate in a fresh owned generated directory. Compare deterministic products listed in COMPARISON.json; timings, clocks and validation elapsed times are intentionally nondeterministic. The historic 32-group headline is not the n=16 comparison target. Null random proposals are feasible-conditioned but their mixing is uncertified.
