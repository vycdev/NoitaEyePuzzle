# Step109 reproduction

Original commands, run from repository root in order (all controller and numerical pools limited to1; one awaited Node child):

```sh
/Users/vycdev/eyeloop/venv/bin/python results/two_class_deck_20261029/stage0.py
/Users/vycdev/eyeloop/venv/bin/python results/two_class_deck_20261029/freeze.py
/Users/vycdev/eyeloop/venv/bin/python results/two_class_deck_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/two_class_deck_20261029/run.py screen
/Users/vycdev/eyeloop/venv/bin/python results/two_class_deck_20261029/run.py confirm
/Users/vycdev/eyeloop/venv/bin/python results/two_class_deck_20261029/run.py validate
/Users/vycdev/eyeloop/venv/bin/python results/two_class_deck_20261029/finalize.py
```

The original controller deliberately retains its historical UTC start/cap and exclusive output creation. Do not rerun it over the saved receipts. To regenerate bulk into a fresh ignored subdirectory without overwriting any receipt:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/two_class_deck_20261029/reproduce.py
```

Dependencies: Python3.12, scipy (MW tests), NumPy indirectly through scipy, Node; no new packages were installed. Python was absent from this shell's bare PATH, so its absolute venv path was used. The frozen transitive script and nine public corpus hashes/paths are in PROTOCOL.json. Sources are read only from `/Users/vycdev/code/NoitaEyePuzzle/`, using `NOITA_DATA_ROOT` as in step105. No Eye inputs are needed or permitted. The onset counter is a byte-exact copy of lane1 step106 onset.py, pinned in PROVENANCE.json.

Historical Stage0 input: only `results/static_label_bias_20261029/generated/pilot_packets.jsonl`, authenticated against that task's committed manifest. It contains896 packets,64 in each of14cells. If absent, document Stage0 unavailable; do not fabricate saved packets. TC sources are unchanged Q.source(trial,'A'), with nine public books pinned in the protocol. Missing corpora are an explicit failure, not replaced draws.

New namespace109000000. Pilot starts109020000 (64 per cell), screen109100000 (128 per cell), confirm109200000 (256 per cell). `balanced()` scans increasing trial integers, keeping32/64/128 EN and FI draws respectively, with EN at trial%9<3; sources are paired across cells in each stage. Key RNG: SHA256 compact JSON `[109000000,"key",m,level,trial]`, first32bits little-endian, Mulberry32. Uniform factory uses its unchanged deterministic RNG with these fresh trial numbers. Independent selection seed109290001. Frozen c levels are .066292153/.025507133/.015673386 at both m12/m16. Pilot topL3 and controls; screen all6; confirm m16-L2 and m16-L3 selected by the precommitted rule.

All1536 new packets include plaintext, legal key and ciphertext for supplied-key validation; this is synthetic calibration, not blind unknown-key recovery. No recovery gate or actual-input run is authorized by these outcomes. Generated hashes and sizes are in GENERATED_MANIFEST.json. Reproduction creates the same synthetic packets; it is not a fresh validation or an extension.
