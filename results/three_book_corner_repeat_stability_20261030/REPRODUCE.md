# Reproduction and scope

The run used `/Users/vycdev/eyeloop/venv/bin/python`, `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`, plus Node's `--single-threaded --v8-pool-size=1`. Commands below were run from the repository root; the original task clock and delivery guard are anchored to 2026-10-30 11:45:27 UTC, so a later independent rerun must deliberately replace the clock guard in an owned copy. Inputs are the immutable lane-1 archives identified in INPUTS.json and the factory closures and public books pinned by the two original studies. Do not overwrite a prior replay: the pilot creates its owned replay directories with exclusive creation.

1. `python results/three_book_corner_repeat_stability_20261030/authenticate.py`
2. `python results/three_book_corner_repeat_stability_20261030/controls690.py` and `python results/three_book_corner_repeat_stability_20261030/writer_controls690.py`
3. `python results/three_book_corner_repeat_stability_20261030/pilot690.py`, then `pilot_slow690.py` (repeated after the documented rehearsal fix; `repeat_gate690.py` projected the repeat census).
4. `python results/three_book_corner_repeat_stability_20261030/census690.py` then `tables690.py`, `sample_audit690.py`, `saved_audit690.py`, `extrema_audit690.py` and `ranking_audit690.py`. The final census was repeated after the rehearsal correction, and `repeat_compare690.py` checked its rows and samples byte-for-byte against the already validated first complete census.
5. `python results/three_book_corner_repeat_stability_20261030/pins690.py` and `package690.py`. The full unrounded tables are committed as compact JSON; the ignored bulk files and owned replay closures are recorded in GENERATED_MANIFEST.json. Caches and temporary outputs belong under generated/.

The first identity scan's role bug, the table-writer serialization omission and its interrupted census, the rehearsal book-order correction, and the Markdown-audit indexing correction are documented in the report. Timing receipts and CLOCK.jsonl preserve the order. Pilot populations were exposed and no natural contrast gated the census.
