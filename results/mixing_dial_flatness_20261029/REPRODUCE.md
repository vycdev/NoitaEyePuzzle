# Reproduce the frozen mixing dial

Run from the repository on Python 3.12 with numpy/scipy, Node and clang++.
All BLAS/Node/native computation is single-worker. The source audit lists the nine
public pinned files. No network or private/game data is needed.

The committed protocol is immutable. For a fresh destination, preserve the same
protocol and seeds; the original UTC anchors must be replaced explicitly for a new
timed reproduction, and that change must be recorded. The original commands were:

```
export PATH="$HOME/eyeloop/venv/bin:$PATH"
python scripts/mixing_dial_flatness_20261029.py freeze
python scripts/mixing_dial_flatness_20261029.py stage1
python scripts/mixing_dial_flatness_20261029.py stage2
python scripts/mixing_dial_flatness_20261029.py stage3
python scripts/mixing_dial_flatness_20261029.py stage4
python scripts/mixing_dial_closeout_20261029.py audit
python scripts/mixing_dial_closeout_20261029.py report
python scripts/mixing_dial_closeout_20261029.py manifests
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

The report command prepends the ledger exactly once. Do not rerun it on the same
checkout without restoring only its own generated documentation edits first.
Saved generated packets permit audit without reopening original Eye files.
Stage4 intentionally exits nonzero at the frozen source failure; preserve that
failure and continue only the audit/report/housekeeping commands. Do not rerun it.
The exact step74 reference scalar rows are optional: if missing, the sweep marks
reference comparison unavailable rather than regenerating the retired analysis.
Clock files use max(UTC, monotonic+initial charge), on the owner-declared never-sleep
Mac. Generated logs, packet/count rows, native binary, I/O receipts and jobs are
covered by GENERATED_MANIFEST.json; historical pins are verified at every stage.
