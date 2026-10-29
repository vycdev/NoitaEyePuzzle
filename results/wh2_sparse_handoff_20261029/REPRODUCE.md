# Step180 reproduction

Use `/Users/vycdev/eyeloop/venv/bin/python` and Node on the owner's Mac. The original scientific run began at2026-10-29T16:02:02Z and used one serial worker with every numerical pool1; the original clock is not reused to authorize another experiment. Python bytecode is disabled. No package install or network download was needed. The shell lacks a `python` command, so the supplied venv interpreter is named explicitly. `nice -n10` is attempted; this sandbox denies setpriority and the command continues at inherited priority without escalation.

All actual producer/source dependencies authenticate against step171's protocol/module pins, and all step180 scientific files/preparation receipts were sealed in `protocol.json` before the first fresh source/key packet. `protocol.sha256` authenticates that protocol; `MODULE_PINS.json` duplicates the complete107-entry closure for inspection. Do not change a pinned file to replay. Books remain at their exact pinned paths; `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle` resolves the nine public books. Cross-clone source/code is read-only and bytecode writes are disabled. Do not substitute private fixtures, Eye arrays/pair tables/caches or running173–177 outputs.

The original serial preparation and experiment sequence was:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/prepare.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/prepare_extra.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/freeze.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/run.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/run.py screen
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/run.py confirm
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/run.py validate
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/finalize.py
```

These commands describe provenance, not instructions to overwrite preserved receipts. The pre-PRECHECK independent-regression checker repair and its full rerun are recorded in PREPARATION_REPAIRS.json/PREPARATION_EXTRA.json. `screen` and `confirm` emitted only NOT_RUN receipts: the primary paired pilot test failed. They drew no packets. The `finalize` command only writes compact receipt/case/manifest outputs; it cannot generate an experiment.

To replay every completed frozen group and verify packet bytes and every score/status field, run once:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wh2_sparse_handoff_20261029/reproduce.py
```

The replay uses only the existing sealed trial IDs and writes `generated/reproduction_pilot_jobs.json`, `generated/reproduction_pilot_packets.jsonl`, its IO receipt and `generated/reproduction_pilot.log`. It never overwrites original packet/score/protocol/clock receipts. The original pilot packet SHA256 is in GENERATED_MANIFEST.json. The reproduction utility rejects existing output files, preventing accidental overwrites. A later replay should use a separate task-owned output directory/prefix with the same pinned packet/scoring modules and exact jobs. REPRODUCTION.json records the delivery-time complete replay; it has no additional experimental credit.

Pilot namespace180020000, unused screen180100000 and unused confirmation180200000 are disjoint. Exact32/128/256 balanced EN/FI allocations and complete per-trial nine-book lists were sealed, including stages never run. Each group emits WH8, full-WH2 and TB3 in that order; the shared source and base key are generated once. WH8 and full-WH2 use the identical WH2 extra key; eight F sites are derived from existing guard_order with no additional RNG draw.

The physical decoder is `physical.py`; the separate detector/structure/run implementations are `recount.py`. `numeric.py` is a copied, authenticated independently written scalar counter; `counter155.py` is an exact copy of the finished lane4 counter. It is only a statistic specification and reads no data. `shape.py`/`onset.py` contain copied authenticated descriptive definitions. `stats.py` keeps155 count-fraction/midpoint statistics separate from171 rate-ratio/index statistics. No adopted packet-v5 box is used. The historical171 boolean-box check in preparation solely authenticates historical selector fields.

Bulk and caches stay ignored under this task's generated directory. GENERATED_MANIFEST.json records file sizes and SHA256 hashes; compact CASES.csv provides every fresh packet's scalars, structure, marginals, runs, guards and handoffs without plaintext/key bulk. Runtime reads are checked against the frozen allowlist, except generated jobs, which are separately hashed. The16 predetermined final records and first eight complete group replays are in VALIDATION.json. No actual-input run, solver or recovery gate follows this study.
