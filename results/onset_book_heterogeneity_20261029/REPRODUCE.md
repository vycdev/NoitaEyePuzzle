# Step 253 reproduction

Run from `/Users/vycdev/code/NoitaEyePuzzle-lane4`. Requires Python 3.12,
NumPy 2.5.4 and SciPy 1.18.1 (the owner's existing venv); one foreground worker.
The frozen common module sets all numerical pools to one before importing NumPy.
No physical source simulation, fresh cohort, Eye input or network is needed.

Exact saved scientific inputs are the 32 paths, sizes and SHA-256 values in
`INPUT_CLOSURE.json`. Some ignored originals reside in the task-named other clones;
those clones are read-only. Do not discover substitutions by traversing results or
scratch. If an exact original is missing, report the missing pin as an external
blocker; do not replace a saved study with new draws. The only 234 rows selected
are completed `main_v2`, `id == TB3`, joined to the exact protocol jobs.

The original order was:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/prepare_253.py inventory
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/study_253.py rehearse
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/prepare_253.py outcomes
# Producer historical labels were added before the pre-pilot seal; recount repeated.
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/prepare_253.py outcomes
# PREPILOT_SEAL.json written, then verified unchanged after the pilot.
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/study_253.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/study_253.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/study_253.py main
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/validate_253.py
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/study_253.py regenerate
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/publish_253.py
```

Those original commands retain the historical absolute cap and refuse to replace
the main inference directory. Do not rerun them over sealed original artifacts.
Use the dedicated replay wrapper instead:

```sh
# Minimal table replay: sealed rows/tests to new generated/replay_summary/.
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/replay_253.py

# Complete numerical replay into new generated/replay_full/ (run only when needed).
# Identical frozen scientific functions, selectors and RNG namespace 253000000;
# only the replay clock origin and output paths change. No new study or physical draw.
/Users/vycdev/eyeloop/venv/bin/python results/onset_book_heterogeneity_20261029/replay_253.py --full
```

Both destinations must be absent so failed attempts are preserved. The summary
route verifies the output seal and compares table bytes. The full route verifies
frozen code/input pins, authenticates and recounts original packets, reconstructs
the instrument and pilot, runs the same 40 saved tests, independently validates,
and compares original row/test/table hashes. Timing receipts and path-bearing
manifests naturally differ. It uses no interrupted original 234 output, pilot,
clean duplicate or T0 response.

`GENERATED_MANIFEST.json` enumerates only this task's ignored bulk files, never a
broad results tree. Compact committed copies of cohort/book/language tables and
all 40 tests are rendered from the sealed output. `publish_253.py` changes no
scientific input or decision; its note/handoff are descriptive delivery artifacts.
Historical producer counts remain separately labelled. Failed-input rehearsals
and all exposure/order qualifications stay in the receipts and report.

Publication uses explicit owned paths only, then
`/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py` against the
owned staging set. Shared ledgers, map, AGENTS and other pending files are untouched.
