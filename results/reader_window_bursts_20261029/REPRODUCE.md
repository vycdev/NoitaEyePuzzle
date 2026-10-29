# Regeneration, step 327

Python3.12/scipy in `/Users/vycdev/eyeloop/venv`; Node built-ins. No packages
were installed. All numeric/thread pools are1 and the Node worker uses
`--single-threaded --v8-pool-size=1`. No parallel worker is needed.

The frozen input files are the exact paths/hashes in PROTOCOL.json and SEAL.json.
Public pg1400 and pg11940 texts are the existing ignored source files; no private
input, game data or Eye plaintext is needed for synthetic regeneration.

Historical production order:

1. `theory_check.py`: new finite checks and N6 fixture, with both representations.
2. `worker.cjs pilot 64 327000000`, then `finalize.py pilot`.
3. `freeze.py`: actual pilot JSON round-trip finalization, synthetic Eye-finalizer
   rehearsal, complete protocol and code seal.
4. `worker.cjs main 20000 327100000`: 420,000 fresh synthetic pairs.
5. Main stream closed/hashed, `finalize.py main`, then independent `audit.py`.
6. Main summaries sealed before `eye.py`: the sole pre-registered count-only Eye
   read; `report.py` produces the note and pending rows.

Do not rerun producers into their historical destinations: worker outputs use
exclusive creation, and the old absolute deadline is intentionally frozen.
For a safe synthetic replay with a new budget and unused tag, run:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/reader_window_bursts_20261029/replay.py check_a 64
```

This serial helper copies the frozen worker under the owned ignored generated
directory. It changes only output locations and its controller deadline (30
minutes), retaining every scientific setting and seed. It verifies byte-for-byte
identity with the first64 complete main replicates (1,344 pairs). Use20,000 in
place of64 for the complete stream. It never reads the Eye input. Bulk copies
remain ignored and do not overwrite historical receipts. The main replay was
also executed during closeout and its receipt is retained separately.

Pilot rows were generated before the supplementary return13 field and independent
uniform-probe physical check were added; the power data and source/key outputs
were unchanged. freeze.py rehearsed the final aggregator from the serialized
pilot masks. Main generation uses exactly the worker sealed in SEAL.json.

The 95% pooled binomial intervals are frozen reference intervals. Fixed EN/FI
allocation is handled additionally by separately exact language intervals and
simultaneous conservative balanced-mean intervals in STRATIFIED_INTERVALS.json.
The natural-source exact finite-state formula is in THEORY.md; no support-only
closed-form mask probability is claimed.

The Eye score uses .5-smoothed categorical complete-burst frequencies pooled over
k1–k4, with bins1–24 and≥25. It is a descriptive composite score with dependent
pairs/bursts and mismatched window lengths, not a calibrated likelihood evidence
claim or a fitted reader/key recovery. Do not rerun or tune its one-read stage.
