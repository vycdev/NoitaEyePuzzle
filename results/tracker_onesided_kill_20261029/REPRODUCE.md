# Reproduction

Run in a clean isolated checkout at the reported launch commit plus these task scripts. Keep the nine exact public source paths in PROTOCOL.json available read-only under `/Users/vycdev/code/NoitaEyePuzzle`; NOITA_DATA_ROOT points there. Dependencies: Python3.12/scipy, Node; no new package installation. Set PYTHONDONTWRITEBYTECODE=1 and all numerical/UV pools1. Create task-local generated/tmp,cache,logs and a CLOCK_BASE.json with current UTC/monotonic base before commands. Never overwrite this run's receipts or rerun the Eye adapter.

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/tracker_onesided_kill_20261029.py stage1
/Users/vycdev/eyeloop/venv/bin/python scripts/tracker_onesided_kill_20261029.py stage2
/Users/vycdev/eyeloop/venv/bin/python scripts/tracker_onesided_kill_20261029.py stage3
/Users/vycdev/eyeloop/venv/bin/python scripts/tracker_onesided_kill_20261029.py stage4
/Users/vycdev/eyeloop/venv/bin/python scripts/tracker_onesided_kill_20261029.py validate
/Users/vycdev/eyeloop/venv/bin/python scripts/tracker_onesided_closeout_20261029.py run
/Users/vycdev/eyeloop/venv/bin/python scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
```

The frozen trial bases are36000000(PilotA),36100000(PilotB),36200000(prospective reference; not run). balanced() fixes32EN/32FI per64-law arm; packet source/key RNG functions are unchanged imports pinned in the protocol. Jobs, packet arrays and exact source/key hashes regenerate deterministically. No step80 packet is an input. stage4 writes NOT_COMPUTED on this measured gate failure. Historical artifacts must be left untouched; regeneration belongs in a separate task-local output path.

For the detector audit, run the unchanged `scripts/isomorph_selection_matched_controls_20261028.cjs` with fs.writeFileSync redirected ONLY from its exact historical DETECTOR_CONTROLS.json destination to this task's DETECTOR_CONTROLS.json; reject every other write. This reruns128artificial packets and brute-force/inverse/renaming checks without Eye access or historical receipt mutation. The one-sided closeout script intentionally asserts this run's measured stop; a future scientific task needs a new protocol/trial range, not an overwritten receipt.

Bulk lives only under ignored generated/ and is committed by SHA/size manifest, not payload. No target packet is generated or hashed. All children are sequential and awaited; no persistent helper remains.
