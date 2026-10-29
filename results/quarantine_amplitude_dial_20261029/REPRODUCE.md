# Step156 reproduction

Use Python3.12 and Node on this Mac. No additional packages, game data, Eye ciphertext or private fixture is required. All nine public book paths and historical runtime dependencies are individually listed and SHA256-pinned in protocol.json and MODULE_PINS.json. Exact public-corpus/C6 reads in lane1 are read-only. Run from the repository root; all new bulk/cache/temp stays in this task's ignored generated area. One single-thread worker at a time; do not run these commands concurrently.

Original order, within the single3.5hour charged-awake cap:

1. `run.py check_saved`: authenticate saved148pilot Q4/TS4 and121confirm TB3 bulk and scores, replay8each through unchanged code; fullcard/64lags/D66/physical decode. The first saved-only job adapter missed TB3 stage metadata; preserve that attempt and the corrected second replay. Only metadata differed; PRECHECK.json records the passing gate before fresh draws.
2. `freeze.py`: unchanged D66/legacy bytes and historical pins, all actual saved-source lazy imports, complete runtime/source pins, frozen protocol and SHA256. No fresh packet before freeze.
3. `run.py pilot`:32original+32alphabet-key-shuffle perQM1/2/4/8 andQTC, plus32paired plainTB3 references. Frozen rule selectsQM8; QTCfails.
4. `run.py screen`:128QM8 originals+128matchedcontrols. Frozen rule advances it despite S2 containment failing at this stage; no added eligibility.
5. `run.py confirm`:256freshQM8+256matchedcontrols. Frozen readingSHAPELEAD,8/256onset+shape,JOINT andstructure.
6. `run.py validate`:all1120freshpackets;16independent physical/numeric/all64lag/D66 checks and16fullpacketreplays.
7. `finalize.py`:actual runtimeIO audit,compacttables,report,generatedmanifest andsolependinghandoff. This is reporting only and never selects or draws.

Do not rerun the original stage commands in-place: they preserve historical receipts, use exclusive bulk creation and enforce the original deadline. For deterministic full packet regeneration after the historical deadline, run sequentially:

```
/Users/vycdev/eyeloop/venv/bin/python results/quarantine_amplitude_dial_20261029/reproduce.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/quarantine_amplitude_dial_20261029/reproduce.py screen
/Users/vycdev/eyeloop/venv/bin/python results/quarantine_amplitude_dial_20261029/reproduce.py confirm
```

Each checks every frozen pin, reconstructs the exact jobs from namespace/balance and compact decisions, writes into a new ignored reproduction directory, and asserts the complete packet SHA256 and size against GENERATED_MANIFEST.json. It has a separate one-hour operational timeout and earns no new result credit. FullpacketJSON contains key/source/ciphertexts and canonical passages; rescore with unchanged `card.score`, `onset.recount`, `shape.from_lags`, and frozen `run.simple`. PILOT/SCREEN/CONFIRM.json retain complete original/control/per-language card,interval,rank,lag andsimple-statistic tables.

QTC is specifically the canonical first-return restriction of full TC action cycles to79non-FIFOsites followed byQ4insertion. This convention is frozen explicitly in the protocol; it is not an assertion of byte equality of the final augmented actions to original TC or a test of every possible quarantine addition. No settings were altered after seeing scores.

No actual Eye input, unknown-key fit, readability scan, recovery gate or155output was used. The only Eye constants are quoted published aggregate lag counts and card constants. nice+10 attempts were denied with EPERM by the sandbox, and no elevation/system setting change was attempted.
