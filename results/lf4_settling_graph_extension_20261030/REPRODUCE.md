# Step415 exact routes

Run from `/Users/vycdev/code/NoitaEyePuzzle-lane4`. Python3.12 standard library
only; no packages, network, corpora, seeds beyond the deterministic small
control RNG seed415, Eye inputs or historical implementation files are needed.
All generated destinations must be absent; no retained graph is overwritten.

Every computational command below uses exactly one process and these thread
settings. The sandbox denied the requested nice priority; do not change system
settings to work around that denial. No child/helper workers are spawned.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
```

Original prospective route (do not run freeze again):

```sh
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py prepare --dest results/lf4_settling_graph_extension_20261030/generated/preflight_accepted
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py pilot --dest results/lf4_settling_graph_extension_20261030/generated/pilot
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py produce --dest results/lf4_settling_graph_extension_20261030/generated/main
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py rebuild --dest results/lf4_settling_graph_extension_20261030/generated/independent_rebuild
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py compare --source results/lf4_settling_graph_extension_20261030/generated/main --dest results/lf4_settling_graph_extension_20261030/generated/independent_rebuild
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py manifest
```

For later regeneration, preserve FREEZE.json, PILOT.json and CONTROLS.json.
`--replay` starts a new operational clock allowance while preserving all frozen
scientific definitions, roots, caps and the recorded original forecast. It
does not regrade a cap or choose a different key. The elapsed original clock
is still recorded in CLOCK.jsonl for audit. Use new empty destinations:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py produce --replay --dest results/lf4_settling_graph_extension_20261030/generated/fresh_A
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py rebuild --replay --dest results/lf4_settling_graph_extension_20261030/generated/fresh_B
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/run.py compare --source results/lf4_settling_graph_extension_20261030/generated/fresh_A --dest results/lf4_settling_graph_extension_20261030/generated/fresh_B
```

The A constructor uses site->face decks; the separately written B constructor
hashes face->site locations and independently reconstructs all roots, actions
and transitions. Both serialize FULL deck/history/previous-face states.
The certificate consumer uses locations physics, inverse decoding, reachability,
independent iterative Tarjan SCCs, exact distance/rank equations, actual-arrow
maps and two-lap physical witness replay. It accepts an externally supplied
expected key and roots, not arbitrary values from the serialized graph.

Standalone physical certificate consumption is available per completed cell:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/lf4_settling_graph_extension_20261030/verify.py results/lf4_settling_graph_extension_20261030/generated/fresh_A/N6_A3 --N 6 --A 3
```

`prepare` rebuilds every positive/negative fixture and changed-and-rehashed
semantic carrier in empty storage, checks the complete oracle through length8,
and rehearses scientific report rendering and its false-status rejection.
It writes compact CONTROLS.json; a later preparation should be run in a copy
if preserving the original operational receipts. The original preflight_v1
and dev_smoke are development-only outputs, retained and manifested separately.
The first preflight_frozen attempt hit a relative-path metadata bug after its
controls; FAILED_CONTROL.json preserves that attempt. Only preflight_accepted
is the successful formal pre-freeze barrier. Every own graph is
sealed before its displayed result. No historical implementation was imported.

The main scientific seal includes graphs, certificates, full-state witness
traces, distance arrays, summaries, tables, embedding proof receipt and generated
scientific prose. The B reconstruction must match each sealed byte. TIMING.json
and clock/path metadata are outside the seal. Ignored bulk is pinned by
GENERATED_MANIFEST.json. RESULTS.json, CONTROLS.json, PILOT.json and
RECONSTRUCTION.json are the compact entry points. The requested report is
copied byte-for-byte from generated/main/SCIENTIFIC_REPORT.md.

No historical bulk is required. After sealing, only the allowed step356 note
and compact completed-reference certificates/counts may be compared; its graph
and engine implementations remain outside this rebuild. No task402/406/408-413/
419 output, private fixture or historical answer is an input.
