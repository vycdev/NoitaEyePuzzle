# Reproduce step 1247

The final scientific cohort is `prose/`: Project Gutenberg 1400, *Great
Expectations*, with the authenticated source path/hash in `prose/INPUTS.json`.
The original S3 receipt is pinned at `02816852c`; the 1242 discovery selection
is separate. Final synthetic sources assert exactly 378/404 equality ranks.
No finder, key fit, decoder, gate, private source or protected1245/1246 input is
needed. Python3.12, NumPy and SciPy suffice; all numerical library threads are1.

Use a new alphanumeric/underscore replay tag. This routes **all replay output**
to ignored `generated/ef1247/prose/replays/<tag>/`, including its receipts, and
gives that replay its own three-hour UTC budget. It preserves committed reports
and original receipts. Commands run serially:

```sh
export EF1247_COHORT=prose
export EF1247_REPLAY_TAG=rebuild_001
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPYCACHEPREFIX=generated/ef1247/cache
EF1247_PY=/Users/vycdev/eyeloop/venv/bin/python
"$EF1247_PY" scripts/ef1247_run.py check
"$EF1247_PY" scripts/ef1247_run.py pilot
"$EF1247_PY" scripts/ef1247_run.py eyes --count 200
"$EF1247_PY" scripts/ef1247_constraints.py
"$EF1247_PY" scripts/ef1247_closure.py
"$EF1247_PY" scripts/ef1247_runs.py
"$EF1247_PY" scripts/ef1247_rank.py
"$EF1247_PY" scripts/ef1247_powerplan.py
"$EF1247_PY" scripts/ef1247_replay.py
```

Final source/key streams are defined by `SEED_SHIFT=10000000000` plus the literal
seed formulas in `ef1247_run.py`; no metric-dependent rejection occurs. The main
800 C0 rows and360 pilot rows reproduce deterministically. Timestamps, timings
and free-space metadata are intentionally run-dependent. The optional exhaustive
observed-cell deletion continuation is `ef1247_delete.py`; its Eye geometry is
source-independent and its original result is at the top level.

`ef1247_report.py` renders the hand-off and is intentionally omitted from the
replay commands because it writes the owned cumulative notes and pending file.
Do not rerun `ef1247_repair.py`: it preserves the initial invalid419-tie cohort
and was a one-time correction. A clean replay directly uses the correct404 ties.

The top-level original numerical receipts used Kalevala verse, which did not
meet the requested prose source; they are retained as diagnostics. Their original
algorithm was committed at `06c90992d`, pushed after rebase as `cdc5ea8d7` (see `REBASE_MAPPING.json`). The initial prose discovery adapter also
imposed419 rather than404 ties. Its original rows/receipts remain in ignored
`generated/ef1247/prose/legacy419/`, with exact hashes in
`prose/DISCOVERY_MASK_REPAIR.json`. Neither invalid control cohort is final
evidence. `METHOD_CORRECTIONS.json` records the constant-score p-value repair,
source correction, mask correction and point-deletion/fresh-run distinction.

The generated manifest contains SHA256 and sizes for all owned bulk plus the
final code. No bulk, ciphertext dump, synthetic source dump or executable is
committed. The standalone summary is `notes/EYEFACTS_20261110.md`; the cumulative
fact list and solver constraints are `notes/EYE_FACTS.md`.
