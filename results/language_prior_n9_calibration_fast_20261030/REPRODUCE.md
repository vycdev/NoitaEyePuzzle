# Step 613 reproduction

Work from the repository root. Python is `/Users/vycdev/eyeloop/venv/bin/python` on this Mac; it supplies NumPy and SciPy. C++ uses Apple clang++ 21 with `-O3 -std=c++17`. One computational worker; all numerical thread environments are set to 1 in `common.py`. `PYTHONDONTWRITEBYTECODE=1` keeps imports from writing outside task-local generated storage. No installation is required.

All scripts here resolve their own task directory. Do not run copied step-547 scripts from the historical directory: it is read-only. `START.json` contains this run's monotonic clock, which is machine-session specific. For an archival rerun in a clean disposable copy of this task directory, reset its START UTC/monotonic to the current time with a 14,400-second cap; retain the original clock receipts separately. This changes only replay timing, not scientific inputs or seed outputs. Do not describe a replay of already revealed seeds as fresh validation.

## Frozen scientific inputs

- Step 547 `PROTOCOL.json`, `SOURCE_DESIGN.json`, `STAGE1.json`, `STAGE2_SELECTION.json`, `STAGE3.json`, `GENERATED_MANIFEST.json`, and the exact saved solver native/TSV/catalogue files named in `EQUALITY.json`.
- Task-local copies of sampler, scorer, Fraction coefficient algebra, physical decoder, source model and geometry. `PROTOCOL.json` and `EXECUTION_FREEZE.json` pin their bytes. The B2 JSON model hash is `d69c62ed11563544df6923ff99a370eaf7d82ffaaf4c8d811bd3bb8816fd40e6`.
- N7 `results/language_prior_tiebreak_conditional_n7_20261030/STAGE1.json` and its report, for comparison/replay only.
- Fresh POS candidate tags are consecutive integers starting at 613100000; exact attempted tags, acceptance/discard reasons and source rejection counts are in `STAGE2_SELECTION.json`.
- Oracle fixtures are historical tags 518900000/1 at N9, 28+3 classes. Their native inputs, original full catalogues and independent scatter counts are manifest-pinned. No Eye input or private fixture is used.

## Commands used

The pre-case `freeze613.py` writes PROTOCOL and exact probability fractions and runs every verdict branch through the actual `finalize613.py` renderer. Run it only in a clean task copy with no pre-existing protocol. The successful protocol is preserved here; do not overwrite it to replay a later stage.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/language_prior_n9_calibration_fast_20261030/freeze613.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/language_prior_n9_calibration_fast_20261030/profile613.py
clang++ -O3 -std=c++17 results/language_prior_n9_calibration_fast_20261030/enumerate_fast613.cpp -o results/language_prior_n9_calibration_fast_20261030/generated/enumerate_fast613
clang++ -O3 -std=c++17 results/language_prior_n9_calibration_fast_20261030/enumerate_n9_531.cpp -o results/language_prior_n9_calibration_fast_20261030/generated/enumerate_n9_531
clang++ -O3 -std=c++17 results/language_prior_n9_calibration_fast_20261030/scatter547.cpp -o results/language_prior_n9_calibration_fast_20261030/generated/scatter547
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/language_prior_n9_calibration_fast_20261030/validate613.py
```

The enumerator choice and execution code are pinned in `EXECUTION_FREEZE.json` after passing controls and before fresh cases. In this delivered copy the base adapter points at `generated/enumerate_fast613`; the original 531 source and scatter source are unchanged. `FAST_BUILD.json` records the original binary/source hashes; rebuilding on a different compiler may change executable hashes while canonical catalogue values must remain identical. Re-pin only the disposable replay's binary receipt after recording that rebuild, never silently modify campaign receipts.

Collection, grading, replay and editorial output commands:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/language_prior_n9_calibration_fast_20261030/run613.py collect
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/language_prior_n9_calibration_fast_20261030/run613.py grade_all
PYTHONINTMAXSTRDIGITS=0 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/language_prior_n9_calibration_fast_20261030/replay613.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/language_prior_n9_calibration_fast_20261030/write613.py
```

`collect` requires all frozen execution hashes and equality/speed gates to pass. It never computes B2 during A-only selection, records every candidate, checks every eighth packet with the original complete enumerator when collection time permits, and seals all retained B2 outputs before `grade_all`. Every calibration tie is permanently ineligible as rung evidence. Stop at 52 new ties or START+12,600 seconds, reserving the last 1,800 seconds for grading, replay, audit and closeout. No sealed rung entry point exists in this task.

The exact chance polynomial is the product of `(w-1+x)/w`; prospective widths repeat in generation order. Power uses a common Bernoulli alternative, strict null p<.01, power>=.8 and exact critical-plateau certification. CP endpoints are dyadic brackets of width 2^-56. `replay613.py` independently groups equal-width factors, sums binomial terms downward, checks CP with SciPy, reconstructs quantiles without NumPy quantiles, checks source/AST identity and physically re-encrypts planted and catalogue witnesses.

Timing is workload/hardware dependent. Reproduction should compare complete canonical class/count JSON and scientific statistics, not transient clocks, logs or binary hashes. The manifest pins the actual ignored bulk from this campaign, including all solver/evaluator outputs and original spot checks; missing historical inputs can be regenerated from the pinned sampler seeds and original enumerator in disposable task-local storage, without writing the step-547 directory.

Only these task paths are staged. Run `/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py` on the staged changes. Shared ledgers/maps are lane 1's responsibility; step 613 supplies only `notes/pending/step613_IDEAS_ROWS.md`.

An additional independent row grader was pinned before any B2 grading in `ADDITIONAL_REPLAY_FREEZE.json`. After `grade_all`, run:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/language_prior_n9_calibration_fast_20261030/independent_grading613.py
```

It reconstructs lexical global-MAP winners, exact A maximum sets, all-six-naming material distances, margins, and posterior gains directly from sealed class rows. Its A posterior uses exact rational normalization and its B2 normalization uses `math.fsum`; it also re-encrypts the planted witnesses in all sixteen historical control packets. It checks the eight historical pooled ties against their manifest-pinned raw outputs too.

After the editorial writer has saved NEXT, `complete_render613.py` populates the frozen renderer's display fields from STAGE3/POWER, verifies the verdict is identical, and preserves its first emission under ignored generated storage. Its compact VERDICT decision input contains only the fields actually used by the frozen rule; the complete power certificates remain in POWER. This is the final data-population step, not a change to the renderer, grading or decision.

Final reporting additions are reproducible with `power_cost_bounds613.py`, `complete_render613.py` (after `write613.py`), and `editorial_additions613.py`. The last script retains every original report line and table row verbatim while adding the independent raw-grading receipt and the fresh lower-bound forecast `n*>4096, hours>36.745803`; no scientific or decision values change. Re-run `write613.manifest()` after these generated editorial snapshots exist.
