# Step975 reproduction and continuation

The compact protocols and SHA_MANIFEST pin inputs, outputs, sources, archived engineering versions and the final executable. Python3.12/Z3 and clang++17 are required; no packages were installed. Only synthetic970 inputs were used. They already exist in this clone at the exact allowlisted paths in PINS; their public generation recipes and hashes are in the pinned970 source/receipts.

From a clean ignored output area, with those970 inputs available:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/tone975_build.py
TMPDIR="$PWD/results/tied_one_975_20261103/generated/tmp" clang++ -O3 -std=c++17 scripts/tone975_solver.cpp -o results/tied_one_975_20261103/generated/solver
TMPDIR="$PWD/results/tied_one_975_20261103/generated/tmp" clang++ -O3 -std=c++17 scripts/tone975_tiny.cpp -o results/tied_one_975_20261103/generated/tiny
results/tied_one_975_20261103/generated/tiny results/tied_one_975_20261103/TINY.json
/Users/vycdev/eyeloop/venv/bin/python -B scripts/tone975_controls.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/tone975_pilot.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/tone975_recount.py
```

Existing seals must never be overwritten. A later approved reproduction needs its own output area and newly recorded start clock; preserve the frozen physical solver/model, source recipes, seeds, caps and success rules. The fixed start in the historical common module deliberately rejects unrecorded later runs. Durations and UTC seals are measured outputs, so their byte hashes are archival commitments rather than a claim of timing determinism.

The fresh ladder implementation is prepared in tone975_ladder.py, including a verbatim owned759 detector compiled with repository-local TMPDIR. It was NOT executed: after Stage2 ended13:00:05Z, the executor's next returned tool observation was15:42:58Z, already past the three-hour new-cell cutoff. No fresh books were fetched or plants generated. REQUEST_DRAFT_975 is NOT SUBMITTED and prices that next run at80 machine minutes plus5 minutes reserve. Its80 calls use the frozen60-second cap, four fresh book IDs and five rungs. Gate and Eye work require the unmeasured1x/0x prerequisite; no authorization is inferred from the old two2x power plants.

After a newly authorized fresh ladder, run the independent recount and closeout, refresh the SHA manifest, stage only975 paths, run scripts/check_artifact_budget.py, then commit and push. Never build the shared research map from this side lane.
