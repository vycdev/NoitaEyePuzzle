# Reproduction — step 474

The frozen run started at 2026-10-30 03:58:55 UTC. It stopped scientifically at Stage 3 because K0-NAT E8 was 0.3250536864710093, below the predeclared 0.33 lower bound. Do not run main or retune this campaign. No Eye input is required or permitted.

Dependencies: the owner Python 3.12 venv with numpy/scipy, Node, and the exact imported repository files/public books pinned in INPUTS.json. The pinned 419/462 directories are read-only. All book paths are in the main clone. No package installation was needed. Environment pools and the Node V8 pool are limited to one; own children run sequentially at below-normal priority. TMPDIR and caches are under this task's ignored generated area.

The scientific entry points, in order, were:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/key_source_two_lever_corner_20261030/study474.py prepare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/key_source_two_lever_corner_20261030/study474.py coarse
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/key_source_two_lever_corner_20261030/study474.py calibrate
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/key_source_two_lever_corner_20261030/study474.py pilot
```

These commands write exclusive raw/rehearsal files and are one-time commands in a clean task output area. The original start/cap are deliberately retained; do not turn them into permission to start another campaign. For a newly authorized reproduction, preserve original outputs and use a separate task-owned area, declaring a new execution clock while retaining these scientific settings, seeds and pins. Never remove historical receipts to make a replay fit.

Every completed stage was then seed-replayed and rebuilt through the identical serialization/scoring/validation/finalization/numerical-report pipeline:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/key_source_two_lever_corner_20261030/verify474.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/key_source_two_lever_corner_20261030/deliver474.py
```

The verification commands also use exclusive output names; their successful receipts are committed in REPLAY_AND_REBUILD.json and individual *_REPLAY.json files. They use no new seeds. The final explanatory report wrapper is post-stop; the scientific numerical renderer is frozen in metrics474.py. Preparation recorded and repaired one validator bug before freeze, retaining the failed artificial fixture. All eight verdict fixtures and all 24 corrupt-stream tests passed before any scientific draw.

Exact seed allocation:

- Coarse: `balanced(474001000,8)`, same groups across 20 key/source cells plus full-dose PLANT control.
- Calibration candidates in OR4, OR3, OR2, OR1, OR0 order, each SUF then FULL: candidate index `i=0..9` uses `balanced(474010000+3000*i,16)`, with the same groups at its five positive doses. All remain below 474050000.
- Fresh pilot: `balanced(474050000,8)`.
- Frozen but never drawn main: `balanced(474100000,32)`.
- Bootstrap: 474005000; physical-power bootstrap: 474009000. Rehearsal fixture trial tags start at 474000000 and are artificial measurement rows, not scientific plants.

`balanced` selects equal English/Finnish group counts from the inherited trial-to-book map. For each calibration candidate, sample dose 1, then four adaptive positive midpoint doses in [0,1]. Select the observed median S2 closest to 67 in [55,80], tie lower dose, requiring both half medians in [45,95]. Keep the first three candidates in the fixed order. E8 does not enter the selection. The chosen cells are OR4/SUF .375, OR3/SUF .875 and OR2/FULL .3125.

FREEZE.json pins scientific code, grids and protocol before draws. INPUTS.json pins the complete inherited exact-path closure. COARSE_MAP.csv and CASES.csv are compact derived records; ignored packet/score streams, source replays, rebuilds and logs are inventoried by GENERATED_MANIFEST.json. All 52 completed stage seeds, 2,000 scored carriers and 1,027,000 original plaintext characters verify. The six floors, exact null invariants and first-return risk definitions are in PROTOCOL.json and the report. The 8-group pilot reference control failed; this is not a main population verdict, source/key family exclusion or recovery-gate result.
