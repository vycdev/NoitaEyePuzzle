# Step612 regeneration

All computational runs are serial and use one numerical thread. Run from the
repository root with the nine books matching BOOKS.json in the main checkout.
Do not run predecessor scripts or write into its result directory. Do not run
setup612.py, upgrade612.py or preparestudy612.py over frozen artifacts: these
are historical before-control preparation scripts; the final code is committed.

```sh
export PYTHONPYCACHEPREFIX="$PWD/results/mask_rare_event_adapted_20261030/generated/pycache"
export TMPDIR="$PWD/results/mask_rare_event_adapted_20261030/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
clang++ -O3 -std=c++17 results/mask_rare_event_adapted_20261030/adapted612.cpp -o results/mask_rare_event_adapted_20261030/generated/adapted612
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_adapted_20261030/validate612.py
```

The replay destination must initially be absent. Preserve an existing replay
instead of overwriting it. To rerun after the original four-hour cap, copy this
task tree into fresh ignored storage and change only the copied START.json UTC
and epoch to a current anchor. Keep original START/CLOCK/protocol/control rows
immutable. Clocks and measured runtimes are excluded from scientific canonical
comparisons. Inputs are authenticated again on each book load.

The original sequence was census612.py, censusrepair612.py, finishcensus612.py,
sourcebounds612.py, reachability612.py, freeze612.py, runcontrols612.py,
diagnose612.py, validate612.py, deliver612.py. Before diagnose612.py, compile its
independent implementation with
`clang++ -O3 -std=c++17 results/mask_rare_event_adapted_20261030/independent612.cpp -o results/mask_rare_event_adapted_20261030/generated/independent612`.
After the final redirected log writer exits, run refreshmanifest612.py with the
same absolute Python. It authenticates the now-closed logs and checks that the
numerical core and original control binary still match the before-control seal.
The initial census code was completed before its exact-pruning and T2 correction;
PREDECESSOR_PINS and the original generated rows preserve provenance. Re-running
census612.py with the final engine uses the corrected T2 rule and exact pruning,
so capped lower bounds and traversal timings need not match the initial probe.
The decisive finite-control and physical-control estimates have deterministic
seed replay through the final compiled engine.

study612.py implements the pilot, menu and main but refuses a failed census or
control receipt. No bypass or later launch is part of regeneration. The report
marks every prohibited stage explicitly. New owner/orchestrator direction and
a new frozen protocol are required for another scientific attempt.

Dependencies: Python3.12, numpy, scipy, clang++ C++17, and serial Node for copied
reference encoder comparisons. No installations or external downloads are needed.
GENERATED_MANIFEST.json records task-owned bulk, binary, packets, logs and caches
by size and SHA256, with the cache aggregate separate from scientific artifacts.
