# Step 419 regeneration

Use `/Users/vycdev/eyeloop/venv/bin/python`, Node with `--single-threaded --v8-pool-size=1`, and the main checkout's corpus root. All workers run serially with numerical thread limits of one. Historical step 406 files and dependency pins are read only. Start/clock receipts charge wall elapsed as awake on this nonsleeping Mac; no system logs are used.

Stage 0: `python control419.py` on a fresh task directory with `START.json` and the copied frozen modules. This replays the named 406 seeds byte for byte and rehearses all verdict branches. Bulk packets and scores are ignored; manifests include bytes and SHA-256. Later stage commands and seals are recorded as they are frozen. Never execute a fresh draw after a binding pilot stop.

Stage1: `python anatomy419.py`, `python design419.py`, `python freeze419.py` (saved406 packets and finite permutations only; no fresh scientific group). DESIGN.json includes all exact integer counts, predictions, endpoint definitions and trial lists. SAMPLER_SEAL.json pins the full design and execution logic before Stage2.

Stage2: `python experiment419.py pilot`. Stage3: `python experiment419.py main`, permitted only if the sealed pilot power and selection both pass.

Final deterministic verification (no fresh cohort and no old scientific-clock requirement):

```sh
/Users/vycdev/eyeloop/venv/bin/python results/structured_key_dose_frontier_20261030/replay419.py results/structured_key_dose_frontier_20261030/generated/NEW_REPLAY_DIRECTORY
```

This recreates the two artificial groups and the same eight pilot groups at all twelve unique arms, checks packet/score SHA-256 and byte counts, then independently verifies physical keys, null invariants and aggregate equality. It never substitutes a fresh seed or overwrites the historical streams. The restored artificial aggregate is REHEARSAL_FINALIZED.json; REHEARSAL.json is rehearsal-control metadata.

Placement/report only (saved results): run `placement419.py`, then `closeout419.py` using the absolute venv interpreter and this task directory. No main command is permitted: POWER.json failed and SELECTION.json has no selected level. Exact Python/Node/numpy versions are in DEPENDENCIES.json. The unused initial run/setup archive copies were removed; experiment419.py is the sole scientific stage driver.

GENERATED_MANIFEST.json records all ignored local bulk, including serialized packets/scores, source hashes inside packets, exporter IO allowlists, resampling indices, rehearsal fixtures, logs and the failed metadata comparison. Hashes of changed logs after a later rerun describe that rerun; the committed historical manifest remains a receipt. A standalone replay does not need the original generated packet files: it uses the committed trial protocols, copied code, pinned public corpora and seals. Saved-packet anatomy regeneration does require the exact earlier406 packet stream, which can be reconstructed from406's committed protocol and frozen exporter if the ignored original is absent.
