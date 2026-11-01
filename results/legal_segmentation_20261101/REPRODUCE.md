# Exact reproduction

Run from this clone's repository root with its committed historical dependencies present. Use a fresh checkout (or archive the existing task-owned generated directory first); `verify792.py` deliberately refuses to reuse its empty-rebuild storage. No corpus, key, source download, Eye input, old supervisor or other lane output is used.

```sh
mkdir -p results/legal_segmentation_20261101/generated/tmp results/legal_segmentation_20261101/generated/cache
clang++ -O2 -std=c++17 results/legal_segmentation_20261101/watch792.cpp -o results/legal_segmentation_20261101/generated/watch792
clang++ -O2 -std=c++17 -dynamiclib results/legal_segmentation_20261101/independent792.cpp -o results/legal_segmentation_20261101/generated/independent792.dylib
results/legal_segmentation_20261101/generated/watch792 interrupt_demo 10 results/legal_segmentation_20261101/demo792.py
results/legal_segmentation_20261101/generated/watch792 pilot 1200 results/legal_segmentation_20261101/study792.py pilot
results/legal_segmentation_20261101/generated/watch792 enumeration 2400 results/legal_segmentation_20261101/study792.py enumerate main
results/legal_segmentation_20261101/generated/watch792 native 1800 results/legal_segmentation_20261101/study792.py native native main
results/legal_segmentation_20261101/generated/watch792 validation 2400 results/legal_segmentation_20261101/verify792.py
results/legal_segmentation_20261101/generated/watch792 delivery 300 results/legal_segmentation_20261101/deliver792.py
results/legal_segmentation_20261101/generated/watch792 finalize 300 results/legal_segmentation_20261101/finalize792.py
```

The watchdog executes `/Users/vycdev/eyeloop/venv/bin/python -I -S -B` through unchanged `results/key_selected_return_20261031/boot754.py`. All Python sources start with an entry marker and faulthandler; task code resets boot's TMP/cache/namespace settings before numerical work. There is one serial computational child, with all numerical libraries at one thread. Shells use non-login pipes. No Node source replay is needed.

Absolute original start is recorded in `CLOCK.jsonl`; on this owner-described never-sleeping Mac all elapsed UTC is charged awake. A later independent reproduction must update the task-owned START constant before running, with its changed code hash explicitly recorded; scientific output comparison excludes clocks, source seals and watchdog timing. The original sealed study source must be retained unchanged for an original-run audit. The scientific canonical products are main rows/summaries, witness, enumeration, native attempts, channel transitions and renderer. `verify792.py` regenerates these in empty storage during the original run and compares them exactly.

The initial pilot was sealed before enumeration. The explicit actual-count69 production control was late; the correct first-match outcome is CONTROL_ORDER_MISSED even on a numerically identical rebuild. Do not reclassify this historical run as compliant by reordering its reproduction. To obtain pre-enumeration control-order credit requires a separately frozen future run.

Historical paths are explicit in INPUT_PINS; core751.cpp was located via790's named INPUT_PINS manifest. Only those historical scientific files are hashed; no 782/787 bulk replay is required. `GENERATED_MANIFEST.json` gives sizes and SHA256 hashes of ignored task bulk, excluding live administrative finalize/budget watcher files. `ARTIFACT_MANIFEST.json` hashes compact files, source and the frozen final clock, excluding itself. WATCH_SUMMARY checks collected, zero-exit scientific children and the interrupt-forwarding demonstration. The finalizer verifies every declared manifest hash after writing it.

After staging only owned files, the artifact check is run through the same boot wrapper in `study792.py budget`, with per-command Git configuration supplied by GIT_CONFIG_COUNT (pack.threads1,index.threads1,maintenance.auto=false,gc.auto0). Commit and push use those same four explicit `git -c` arguments.
