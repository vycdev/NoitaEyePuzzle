# Reproduce the stopped map-continuity pilot

Use Python3.12 and Node with the delivered sources and the nine exact public books pinned in PROTOCOL.json. No new package is needed. All source/key/detector reuse is explicit in the protocol. This run's protocol and SHA are immutable historical receipts: archive this task output directory before a rerun, then initialize a new output directory/clock with the current UTC start and matching budget. Do not overwrite the original receipts or imported history. The historical script start is fixed and must be prospectively re-anchored for a later-date rerun.

From the repository root, using the owner venv:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_20261029.py init
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_20261029.py A
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_20261029.py validate
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_delivery_20261029.py prepare
/Users/vycdev/eyeloop/venv/bin/python -B scripts/map_continuity_delivery_20261029.py supplemental_validation
/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py
node --single-threaded --v8-pool-size=1 tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```

The delivered scientific path stops after PilotA. Do not execute B/references/eye: the frozen qualification gate failed. The unexecuted conditional helpers are not part of the reproduced result. `prepare` writes compact receipts/report/ledger/map and is one-time only; repeating it duplicates ledger history. The original arrays are generated/A_packets.jsonl and remain ignored. Validation seed202610290835 chooses16packets without replacement from the completed cohorts. Each packet's fields include source/key hashes and all detector passage arrows; the retained TSV needs no plaintext/key arrays. Numeric threads and Node pools are capped by the controller, which waits for every child.
