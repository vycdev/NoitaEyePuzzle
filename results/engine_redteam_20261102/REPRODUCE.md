# Step949 reproduction

Use the pinned commit in a separate clean checkout, Python3.12 stdlib and
Apple clang++ with C++17. No Python packages, production Python imports,
historical generated packets or Eye inputs are required. All numerical steps
are serial. Set `ENGRT949_START_UTC` to the new run's explicit ISO UTC start in
the environment; without it, the original run's hard awake deadline applies.
Archive the committed result receipts in that separate checkout before
reproduction. In its fresh output directory, start with empty CLOCK.jsonl and
MACHINE.jsonl, and no COMPARE*.json, DEPTH_COMPARE*.json or SUPPLEMENT_PACKETS.json
checkpoints; otherwise the comparison's resume support deliberately skips
already completed domains. Preserve original PINS.json, SPEC.md,
INDEPENDENT_SOURCE_SEAL.json and SOURCES.json as immutable reference inputs.
The original repository and its historical receipts are not modified.
Raw and normalized public-book hashes must match committed SOURCES.json;
changed public bytes stop source provisioning rather than silently changing it.

Run in order (use the venv Python executable):

```
python -B scripts/engrt949_checks.py build
python -B scripts/engrt949_checks.py check
python -B scripts/engrt949_mutants.py freeze
python -B scripts/engrt949_mutants.py build
python -B scripts/engrt949_mutants.py power
python -B scripts/engrt949_packets.py sources
python -B scripts/engrt949_packets.py build_aux
python -B scripts/engrt949_packets.py generate
python -B scripts/engrt949_compare.py
python -B scripts/engrt949_packets.py supplement
python -B scripts/engrt949_compare.py supplement
python -B scripts/engrt949_replaycheck.py build
python -B scripts/engrt949_replaycheck.py check
python -B scripts/engrt949_recount.py
```

Packet and domain files are frozen before their respective comparisons.
SUPPLEMENT_PACKETS.json is a separately frozen coverage addendum, retaining
the original PACKETS.json SHA. In a regeneration checkout, move the committed
supplement freeze out of the output location before the one-shot supplement
command, preserving its original bytes for comparison. Original generated
outputs are ignored; GENERATED_MANIFEST.json records their hashes and sizes.
Timing values, timestamps and resulting receipt hashes can vary; finite input
bytes, key/text sets, depth profiles, integer counts and source pins must agree.
Every new generation seed is in949000000..949999999; all listed source/book
choices and seeds are independent of any Eye input or output.

The replay CLI is unsubmitted and synthetic-smoke-tested only. Its later
actual-input contract and forecasts are INDEPENDENT_EYE_REPLAY.md. A positive
key cap yields INCOMPLETE. No command here loads actual-input data by default.
