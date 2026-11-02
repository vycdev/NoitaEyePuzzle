# Step 886 reproduction

Run in this clone with the owner's absolute Python; never run in another clone.
Historical scientific source dependencies and public corpora are read-only.
Scripts refuse to overwrite their generated packet/row logs. For a new run,
copy this entire task directory to a new task-owned result path and update its
start/deadline and seed namespace. The retained bulk manifest describes this
run. No raw Eye data is an input. The scripts need Python3.12, numpy, scipy,
clang++ and the existing public source/library stack; no package was installed.

The native build commands are:

```sh
export TMPDIR="$PWD/results/alphabet_door_redteam_20261102/generated/tmp"
clang++ -O3 -std=c++17 -dynamiclib results/alphabet_door_redteam_20261102/native886.cpp -o results/alphabet_door_redteam_20261102/generated/native886.dylib
clang++ -O3 -std=c++17 -dynamiclib results/alphabet_door_redteam_20261102/cycles886.cpp -o results/alphabet_door_redteam_20261102/generated/cycles886.dylib
clang++ -O3 -std=c++17 -dynamiclib results/k0_redteam_dose_20261102/detect881.cpp -o results/alphabet_door_redteam_20261102/generated/detect881.dylib
```

All Python commands below use `/Users/vycdev/eyeloop/venv/bin/python -B`
followed by the task-directory filename and arguments. Run sequentially unless
the two-worker runner is explicitly used:

1. `compare886.py` (saved128/cell/text ciphertext/fold checks).
   `audit_saved886.py` reproduces the supplementary saved action/observer audits.
2. `price886.py` (fresh128 key draws/alphabet/route,128 accepted actions/letter).
3. `controls886.py`, then `control_replay886.py`.
4. `runner886.py pilot 128`, then `power886.py`.
5. `runner886.py main 1024` (fresh namespace886300000; pilot886200000).
6. `finish886.py`, `grid_replay886.py`, `spectrum886.py`.
7. `recount886.py main`, `recount886.py pilot`, `verdict_rebuild886.py`.
8. `deliver886.py` (notes/pending/report and ignored-bulk manifest).

The explicitly permitted public source adapter is copied to source886.py, with
local common/clock/storage, and imports historical public-source machinery via
read-only paths. Independent bank construction is in sampler886.py (uniform
independent subset for REF; the two fixed gap multisets for AW/AK). The source
book rotation and 759 null channel are unchanged. Deck permutations and seeds
are fresh; no saved 882 main draw is pooled into the main.

The additional action-sampler and observer saved-data comparisons are recorded
in ACTION_SAMPLER_REPLAY.json and OBSERVER_SAVED_REPLAY.json. They respectively
replay the declared SHA256-derived original proposal seed on128 saved keys,
and measure the1536 saved parent/null packets with index<128 across both parts.
Their exact field/range definitions and inputs are in the receipts and READS.
