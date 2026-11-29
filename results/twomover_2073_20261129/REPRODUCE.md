# Reproduce step 2073

Use Apple clang and Python 3.12 with the repository's usual scientific environment.
Use a fresh copy of the step's ignored `generated/` directory for a new run. Set
`START.json` to the new UTC and `CLOCK_UPTIME_RAW` clock anchor. Keep all paths
relative to the repository. The step-2066 language tables and step-2068 public
books are pinned inputs. Their existing reproduce instructions describe rebuilding
those files. The source geometry comes from the tracked step-2068 practice receipt.

```sh
python -B scripts/tm2073_run.py intake
python -B scripts/tm2073_run.py baseline
python -B scripts/tm2073_run.py baseline-diagnosis
python -B scripts/tm2073_run.py build
python -B scripts/tm2073_run.py pilot
```

The baseline decision uses 3 of 4 reads. If it passes, skip the new build and pilot.
Otherwise the pilot needs 5 of 8 exact texts and two single-mover reads, both without
a reported second mover. Run `freeze` only if the applicable decision passes.
Commit and push the exact `FREEZE.json` and sources before invoking `gate`. The
runner verifies the pushed protocol before drawing P17 inputs. The optional
`third-mover` invocation can follow P17 if enough awake time remains.

The Python stage controller uses deterministic seeds from the stage and case tag,
and runs at most two single-threaded native readers. The build receipt records
the compiler flags and the language tables are the same for every blind case.
Each native process sees the supplied deck, advance and glyphs on standard
input. Ground truth stays in evaluator memory until the output hashes are sealed.
Process CPU determines the search clocks, so exact trajectories can vary by
machine speed. An interrupted pilot can continue through `python -B
scripts/tm2073_resume.py`. It verifies the original input and answer commitments,
preserves completed receipts, and uses the same awake deadline. The ignored-file
manifest contains the retained wire packets,
outputs, builds and evaluator records.

Run `python -B scripts/tm2073_close.py` to update the note, tracked row, research
map and shared ledger from the stage receipts. The closeout intersects only the
step's own ignored output tree.
