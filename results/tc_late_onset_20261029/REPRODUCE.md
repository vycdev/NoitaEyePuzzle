# Step121 reproduction

Original commands from repository root, serialized (Python3.12 venv; scipy, Node):

```sh
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/freeze.py
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/run.py replay
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/run.py screen
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/run.py confirm
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/run.py validate
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/audit.py
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/finalize.py
```

The first replay and pilot commands also requested `nice -n10`; the sandbox refused setpriority. Every awaited Node command requests nice10 too and is single-threaded with V8 pool1; numerical and UV pools are1. No detached process, installation or download. All computations were serialized. The priority limitation is documented, not bypassed.

Do not rerun the original controllers over historical receipts: they preserve an absolute start/cap, authenticate frozen code, and exclusively create packet/score files. For frozen-seed reproduction into a fresh ignored subdirectory:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/tc_late_onset_20261029/reproduce.py
```

This regenerates only the already selected pilot/screen/confirmation cohorts, authenticating packet and score SHA256/byte counts against GENERATED_MANIFEST.json. It does not rerun the research selection or write historical receipts. It is not fresh validation. No Eye data is needed or permitted.

Inputs are exact paths in protocol.json pins and the observed Node read inventory in PROVENANCE.json. Public book files are read only from `/Users/vycdev/code/NoitaEyePuzzle/` through `NOITA_DATA_ROOT`. Nine normalized corpora use the unchanged source adapters. Missing books or historical saved packets must be reported unavailable, never substituted. The saved replay inputs in this lane are only `results/two_class_deck_20261029/generated/confirm_packets.jsonl` and `confirm_scores.jsonl`, authenticated by that task's committed GENERATED_MANIFEST.json.

Frozen namespace121000000. Balanced allocation scans increasing trial integers starting121020000 pilot,121100000 screen,121200000 confirm; retain half EN (`trial%9<3`) and half FI, alternating retained languages, all9 books. Key: call unmodified TC.makeKey with m16,level3,c=.015673386 and the new trial. This deliberately retains TC's historical key salt109000000; fresh trial IDs prevent key/source reuse. Edit RNG: SHA256 compact JSON `[121000000,"source",arm,trial]`, first32bits little-endian into historical Mulberry32. Select validation packets with Python Random121290001. Sources and keys are paired across each stage's arms. Whole-plan opening-tree rejection is frozen; source/key draws are never rejected for scores.

The post-output `audit.py` is independent verification of frozen outcomes, not another cohort. It separately enumerates every structure score and P8 on the same32 selected confirmations and reconstructs96 accepted source plans from paired pilot baselines. It does not import the card scorer or alter any score, threshold, arm, draw or verdict.

All bulk belongs in ignored `generated/`. Compact protocol, scripts, receipts and report are committed. Lane1 owns shared ledgers/maps; this run writes only `notes/pending/step121_IDEAS_ROWS.md` for its handoff.
