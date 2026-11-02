# Reproduce step931

Use a fresh task-owned output directory or preserve the existing generated
receipts before a new run. Never overwrite historical920/924/928 data. No Eye
ciphertext is needed or permitted. Python3.12, numpy, z3-solver and clang++ are
already installed; every numerical library uses one thread. Run one serial
numerical job at a time, under the frozen75machine-minute total and3.5hour
awake limits. The recorded start is2026-11-02T19:16:20Z; a later explicitly
orchestrated reproduction needs a clock-only adaptation in an owned copy.

The native engine is exactly results/joint_pairs_20261102/joint920.cpp. Copy its
bytes into this task's generated/joint931.cpp before stage0. The copy's SHA256
must match PINS and LADDER_FREEZE. The924 source/checker/SMT/readability copies
are delivered under scripts/joint_passages_v2_931*.py; ENGINEERING.md explains
the partial-supply adapter and path changes. Do not run old setup entry points.

All commands start at the repository root, with
`/Users/vycdev/eyeloop/venv/bin/python -B` (abbreviated PY below):

```
PY scripts/joint_passages_v2_931_run.py gate_start
PY scripts/joint_passages_v2_931_run.py stage0
PY scripts/joint_passages_v2_931_run.py freeze
PY scripts/joint_passages_v2_931_run.py prepilot
PY scripts/joint_passages_v2_931_run.py controls
PY scripts/joint_passages_v2_931_run.py prepare
PY scripts/joint_passages_v2_931_run.py ladder
PY scripts/joint_passages_v2_931_analysis.py ablations
PY scripts/joint_passages_v2_931_analysis.py forecast
PY scripts/joint_passages_v2_931_independent.py
PY scripts/joint_passages_v2_931_run.py gate_close
```

JOINT2.md is the final before-plant protocol. The initial pre-plant sentence
correction is retained in ENGINEERING.md and ignored INITIAL_* files. Raw and
normalized new public Gutenberg books730/36/160/514 are hash-pinned in BOOKS.
EXCLUSIONS records the available historical book union at freeze;
SOURCE_DISJOINTNESS resolves929/930's subsequently located exact source lists
without changing those four IDs. Main source/key seeds and all six nested masks
are recorded in INPUTS; every actual construction has its own generated receipt.

The stage0 historical867 R0 uses the exact public corpus container at the lane1
path in PINS, read-only, with the unchanged867 source sampler and recipe. That
input is regenerated and its canonical hash checked against R0PILOT. A separate
existing924 repaired packet is checked for18/18 and36/36 framing. No historical
answer from the Eye puzzle enters this replay.

Ladder solver calls see only ciphertext, lengths, the known opening/passage
coordinates, model dimensions, deterministic search seed and the explicitly
supplied key records. No plaintext crib or book identifier reaches search.
Truth remains separate under generated/answers until OUTPUT_SEAL. This is
procedural separation by the same executor, not operating-system blinding.

Cubes are hash-addressed by packet, bank, split and native-engine commitment.
A finished receipt is reused verbatim, including an UNKNOWN timeout receipt;
resuming a timeout does not extend that cube's search. A case UNSAT requires all
compatible banks and both exhaustive root halves to close. SAT witnesses are
physically verified; partial prefixes are never text candidates. Node counts
are search counters, not exhaustive key counts.

The924 null kernel generates a different legal I_ARC prose packet. Its actual
18passage/36opening/no-double/physical-roundtrip invariants are certified in
INPUTS and independently in CHECK. Donor plant0 key records replace924's donor
crib in the requested no-plaintext ladder. There is no f=0 model-nonmembership
claim: a known generating key exists. Any searched null SAT fails the protocol.

The Stage G collector is scripts/b2_gate_collect928.py with --output under
this task's gate_collection directory, invoked only for a durable RESULT and
inactive longjob state. Otherwise exact read-only PROGRESS counts are recorded.
Never change the longjob clone, its process or ~/eyeloop scripts. No JOINT live
request is authorized.928's live request is conditional on a formally certified
A27_GATE_PASS and uses byte-identical REQUEST_PAYLOAD after commit/push.

GENERATED_MANIFEST.json commits sizes and SHA256s for all retained bulk. Caches,
compiler outputs, downloaded books, native inputs/outputs, sealed truth and cube
receipts remain ignored. The final report and pending ledger rows are compact;
lane1 owns shared-ledger/map updates. Run the staged artifact-budget check, then
commit only931-owned files and push origin main, rebasing concurrent commits
if necessary.
