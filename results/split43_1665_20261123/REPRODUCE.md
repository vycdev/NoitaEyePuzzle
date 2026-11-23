# Reproduce the step 1665 practice split

Use Apple Silicon macOS, the Python and native solver versions in [FREEZE.json](FREEZE.json), and the archived step 1607 practice files at `../NoitaEyePuzzle-lane3/generated/h43_1607/` relative to the repository root. The preparation command verifies those copies against the step 1607 packet manifest. The split uses the prefix crop and root-domain JSON for each packet. It does not need the archived language tables.

From a reproduction checkout with empty step 1665 output directories and a clean index, run these commands with the local puzzle Python.

```sh
python -B scripts/sp1665_run.py preflight --start-utc "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
python -B scripts/sp1665_run.py exactness
python -B scripts/sp1665_run.py freeze
git add scripts/sp1665_*.py results/split43_1665_20261123
python -B scripts/check_artifact_budget.py
git commit -m "Freeze the Finnish prefix split"
python -B scripts/sp1665_run.py ladder
```

For a reproduction beginning from a commit that already tracks the step 1665 receipts, clear the copied checkout's step 1665 receipt directory first. The command copies a local instance of the freeze into the ignored work area. Search children receive only the puzzle packet, its prefix domains, and the protocol and timer files. They leave their sealed results and piece lists in `generated/split43_1665/`. The controller opens the answer only for grading the sealed plant result. Absolute time, conflicts completed under an awake cap, and PID values depend on the machine and workload.
