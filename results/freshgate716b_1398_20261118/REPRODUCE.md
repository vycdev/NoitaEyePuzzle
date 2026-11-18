# Reproduce step 1398

Use macOS arm64, Python 3.12, NumPy and the pinned step 1393 binary and scoring
tables in [FREEZE.json](FREEZE.json). The two pinned fifth-order tables are
read-only assets from lane 2. The books, editions, fetches, and model inputs
are pinned in [FRESH_CHOICE.json](FRESH_CHOICE.json),
[FETCH.jsonl](FETCH.jsonl), and [GENERATION_FREEZE.json](GENERATION_FREEZE.json).
The model uses the same public framing record and 449-character mask as
step 1389. No Eye ciphertext enters the solver.

These are the generation and run commands used in the original checkout.
The input-seal commit was pushed before `decode`; the output-seal commit
preceded `grade`. Preserve the original receipts and bulk if replaying.

```sh
python -B scripts/fg1398_gate.py stage0 2026-11-18T02:15:46+00:00
python -B scripts/fg1398_gate.py freeze_sources
python -B scripts/fg1398_gate.py freeze_runner
# Commit the frozen source choices, generation settings and wrapper.
python -B scripts/fg1398_gate.py generate
# Commit and push SEALED_INPUTS.json before decoding.
python -B scripts/fg1398_gate.py decode
# Commit SEALED_OUTPUTS.json and its case seals before grading.
python -B scripts/fg1398_gate.py grade
```

To rerun one saved input for the frozen 3,600 s call without overwriting the
official outputs, run the pinned binary against that input in a new ignored
directory. The complete branch prefix is deterministic. A timed call can run
a different number of nodes as machine load changes.

```sh
mkdir -p generated/fg1398/replays
generated/nc1393/fast generated/fg1398/inputs/en0.txt generated/fg1398/replays/en0.json
```

The case seals pin every native output and selected R2 witness. The bulk
manifest records the SHA-256 and size of the ignored files, including the
separately stored synthetic answers.
