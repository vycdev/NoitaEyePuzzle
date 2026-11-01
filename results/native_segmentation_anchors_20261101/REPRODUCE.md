# Reproduction

Use a fresh checkout or empty task-owned generated directory. Original ignored bulk is preserved; the run uses distinct `controls`, `pilot`, `main`, `rebuild_controls`, and `rebuild_main` directories and refuses to overwrite them. The only historical scientific inputs are the exact14 entries in792's INPUT_PINS; no historical ignored data are required.

All commands run from the repository root with non-login pipes. Set compiler TMPDIR to this task's `generated/tmp`. Compile `watch803.cpp` with `clang++ -std=c++17 -O2` to `generated/watch803`. No external package or source acquisition is needed.

Run, serially:

```
results/native_segmentation_anchors_20261101/generated/watch803 interrupt 10 interrupt_demo
results/native_segmentation_anchors_20261101/generated/watch803 controls 120 controls
results/native_segmentation_anchors_20261101/generated/watch803 pilot 120 pilot
results/native_segmentation_anchors_20261101/generated/watch803 main 280 main
results/native_segmentation_anchors_20261101/generated/watch803 rebuild 280 rebuild
```

The watcher invokes absolute `/Users/vycdev/eyeloop/venv/bin/python -I -S -B`, prints the first marker, enables faulthandler, disables inherited alarms, and invokes unchanged `results/key_selected_return_20261031/boot754.py`. The task script restores its own temp/cache paths after bootstrap and imports no scientific code from the bootstrap's historical paths. It creates no descendants. SIGTERM forwarding only targets the watcher's own newly created child process group; wait4 collects the child before any retry. Startup stall is checked at90 wall seconds and means less than1 worker CPU second. At most two fully collected startup relaunches are possible. CPU uses proc_pid_rusage nanoseconds and wait4 seconds/microseconds. Node is unused.

Then invoke `deliver803.py` through the same unchanged754 bootstrap, using the launch form recorded in the execution tools: a `python -I -S -B -c` first-statement marker/faulthandler/alarm reset, `sys.argv=[boot754,deliver803]`, then `runpy.run_path(boot754,run_name='__main__')`. This verifies the historical pins and unchanged scientific seals, proof-derived expected counts, complete canonical G bytes, collection receipts and the conservative inclusive worker/controller CPU bound. It copies the compact full witness, H, isolation and histograms and writes preservation/certification/generated manifests. One delivery-only receipt-key typo was corrected before successful final certification; sealed science was unchanged.

`GENERATED_MANIFEST.json` records hashes and sizes for ignored logs, original/rebuild fixtures, watch receipts and compiled watcher. Binary hashes can vary across compiler versions; scientific/renderer bytes are the reproducibility target. `REBUILD.json` names35 byte-identical completed files. Timing fields are descriptive and excluded from scientific equality; all decision/report/count/full-G products compare exactly.

Stage only the new task folder, its note and pending803. Run `scripts/check_artifact_budget.py` through task-owned `budget803.py` and unchanged754. Git commands use `-c pack.threads=1 -c index.threads=1 -c maintenance.auto=false -c gc.auto=0`. Commit only owned paths, push origin main, and pull --rebase/retry if another lane advanced main. Shared ledger/map files and other pending rows are never edited.
