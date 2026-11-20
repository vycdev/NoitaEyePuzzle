# Reproduce the 391-letter Noita practice inputs

Use the same checkout, the pinned Python environment in `~/eyeloop/venv`, and the read-only step 1493 assets and public source bodies. [Freeze](FREEZE.json) · [Final adapter](FREEZE_ADAPTER.json) · [Opened inputs](OPENED_PACKETS.json) · [Bulk commitments](BULK_MANIFEST.json)

From the repository root, this command regenerates the four practice keys from the already published 1498 seeds and replays all nine messages per key. It also regenerates the development shuffle from the seed committed before Stage 0.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import k391_1525_run as job
from fg1389_run import match_null
from ds1484_packets import replay

job.setup()
packets = job.read(job.OUT / "OPENED_PACKETS.json")
freeze = job.read(job.FREEZE)
seed = job.read(job.OUT / "BULK_MANIFEST.json")["dev_shuffle_seed"]
assert job.generator.digest(seed) == freeze["shuffle"]["seed_sha256"]
parent = packets["cases"][freeze["shuffle"]["parent"]]
null, attempts = match_null(parent, seed)
assert null == packets["cases"][job.generator.NULL]
assert attempts == packets["shuffle_attempts"]
for tag, key in job.opened_keys().items():
    assert len(replay(packets["cases"][tag], key)) == 1027
print("Four practice keys and the matched shuffle replayed.")
PY
```

The per-case seals record the search commands, child caps and root inputs. The wrapper recreates the root inputs from the `OPENED_PACKETS.json` cases using `prepare_roots`. The `search` function invokes the two frozen engines and preserves lazy-then-E+P encounter order for selection. The pin adapter takes the admitted pools and computes the scattered crib via `View.pins`. The pinned child command is in its pool seal when a child launched. A repeat timed run can reach a different cutoff snapshot. The tracked hashes identify the original snapshots and picks.

## Run the sealed fresh panel

In the same lane 2 checkout, the command starts the handoff clock, verifies the dependencies and runs the sealed fresh cases. The evaluator regenerates the answers only after the union and repair decisions reach origin.

```sh
~/eyeloop/venv/bin/python -B scripts/k391_1525_run.py fresh-handoff
```

[Frozen sources and solver dependencies](FRESH_PLAN.json) · [Five sealed inputs](FRESH_PACKETS.json) · [Handoff check](HANDOFF_CHECK.json)
