# Step187 reproduction

Run from the repository root with Python 3.12 and Apple clang++ (C++17).
No third-party package is needed. Use one worker/thread, set numerical pools
to one, and keep TMPDIR/cache paths in this task's ignored generated directory.

```
mkdir -p results/known_text_propagator_rung_20261029/generated/tmp
mkdir -p results/known_text_propagator_rung_20261029/generated/cache
TMPDIR="$PWD/results/known_text_propagator_rung_20261029/generated/tmp" clang++ -std=c++17 -O3 -DNDEBUG -Wno-unqualified-std-cast-call results/known_text_propagator_rung_20261029/solver.cpp -o results/known_text_propagator_rung_20261029/generated/solver
TMPDIR="$PWD/results/known_text_propagator_rung_20261029/generated/tmp" clang++ -std=c++17 -O3 -DNDEBUG results/known_text_propagator_rung_20261029/tiny_oracle.cpp -o results/known_text_propagator_rung_20261029/generated/tiny_oracle
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_propagator_rung_20261029/run.py tiny
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_propagator_rung_20261029/run.py controls
nice -n 10 /Users/vycdev/eyeloop/venv/bin/python -B results/known_text_propagator_rung_20261029/run.py development
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_propagator_rung_20261029/audit.py
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_propagator_rung_20261029/audit.py manifest
```

The start and deadline are historical. Reproduction requires a new task-local
output directory, a newly authorized start/deadline, and new protocol/seals;
do not overwrite or restart these historical outputs. The tiny gate was run
once before adding instrumentation and rerun after instrumentation, before
the development freeze. Only the final-code complete receipt is TINY.json;
CLOCK.jsonl preserves both pre-freeze passes. No scientific constraint changed.

The development command authenticates the exact four step123 packet bytes
against that task's committed GENERATED_MANIFEST.json and opens no historical
evaluator key. Ignored packets currently exist in this clone at
results/known_text_deck_rung_20261029/generated/solver_worktree/pilot_0.packet.json
through pilot_3.packet.json. If missing, regenerate public synthetic packets
with the pinned step123 generator in a new task-local directory and verify
those exact manifest hashes. Never write into the historical output directory.
The plant trials are 123010002,123010000,123010003,123010001 in that order.
The driver copies only text/ciphertext observations into numeric solver inputs.

The numeric input header is N,A,m,uniform-cycle-flag,cap-seconds,
enumerate-all-flag,restart-node-base,body-count. Each body gives its length,
then plaintext tokens and ciphertext labels. No key/fixed-component field is
accepted by the production solver. Output statistics label pruning classes
as injection/element/distance/cycle/indexed-inequality/nogood; branch classes
are readers/S/U/T (the remaining two reserved counters are zero). Depth
histogram bins have width25 and count visited DFS nodes, including failed ones.

GENERATED_MANIFEST.json will pin the local inputs, executable, progress snapshots,
complete outputs and exhaustive solution-set receipts. OUTPUT_SEALS.jsonl pins
every primary output before independent legal-key/re-encryption checking.
DEVELOPMENT_PROTOCOL.json/.seal authenticate exact frozen settings/code/inputs.
Code pins must match throughout the binding batch.

No known-text result supplies the owner's unknown-plaintext recovery-gate credit.
The task is synthetic-only, so no outcome authorizes an Eye run here.

`audit.py` is post-seal validation code added after the binding batch. It checks
all pins/seals, then compiles `diagnostic.cpp`, a separate fully supplied-key
wrapper around the unchanged propagator. Three N83/m8 random-token fixtures
(seeds25670000..25670002) each exercise valid, last-ciphertext-corrupt and
wrong-distance-parity branches. They also compare nonidentity-deck gauge keys
with exact paired-site BFS. Historical evaluator keys are never read.
Finally the audit reuses N5/N7/N9 tiny observations with arbitrary S rather than
the uniform-cycle restriction, comparing complete all-key solution sets in six
additional cases. These are post-seal validation and do not regrade the rung.
The production executable and source remain unchanged throughout these checks.

The manifest command hashes only this task's explicitly owned generated tree.
It writes SUMMARY.json and GENERATED_MANIFEST.json; it does not hash any raw
Eye input, scratch file, historical evaluator answer, or another lane's data.
The summary's next task is a proposal only. No supplied-component unknown fit,
fresh rung, m16 probe or actual-Eye run starts during closeout.
