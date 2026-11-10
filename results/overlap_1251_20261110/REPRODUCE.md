# Reproduce step1251

Run from the repository root with `/Users/vycdev/eyeloop/venv/bin/python`.
No download, package installation, game data, decoder, or fitted Eye key is
required. All worker libraries use one thread. Run these commands serially.

```
python scripts/oc1251_run.py stage0
python scripts/oc1251_controls.py stage1
clang++ -std=c++17 -O3 -dynamiclib scripts/oc1251_fast.cpp -o generated/oc1251/oc1251_fast.dylib
python scripts/oc1251_run.py validate_native
python scripts/oc1251_controls.py stage2
python scripts/oc1251_controls.py matched
python scripts/oc1251_census.py stage3
python scripts/oc1251_census.py triangle
python scripts/oc1251_finish.py compact
python scripts/oc1251_finish.py joint
python scripts/oc1251_finish.py background
python scripts/oc1251_controls.py chance
python scripts/oc1251_finish.py audit
```

The scripts enforce this run's absolute three-hour deadline. For a later replay,
copy the task files to a new task namespace and set its own start; do not rewrite
these historical receipts. CP-SAT uses one search worker. The native dynamic
library is an ignored build product, not a committed binary. Python3.12,
python-sat, OR-Tools and clang++17 are the dependencies already present here.

Exact source paths, hashes and Git commits are in PINS.json. The two public
Gutenberg corpora are reused openly, normalized to A27 with space and Finnish
diacritics transliterated. Projection onto the declared equality classes is a
synthetic copy operation; these are not unedited natural-text packets. Seeds
are explicit in the controls scripts. Missing raw1246 matched-control files
can be read only from the exact authenticated lane2 paths recorded in
MATCHED_CONTROLS.json; they are existing public-ciphertext derivatives and
cannot be regenerated without the historical generator's own public inputs.
They are not full legal cipher draws. No other lane is written.

WINDOWS.json preserves the complete stable0–28 ID geometry and all background
equalities. D and discovery coincide exactly; U is their union with S3.
CONFLICTS_*.json list *all* minimal conflicting flag sets, their first exact
chart-path certificates and exhaustive feasible one-physical-cell relaxation
domains. REBUILT_CONTRACT.json supplies every flag clause and the one unique
maximum survivor per selection. Its separately feasible near-copy options
must not be imposed jointly: JOINT_SPLIT_CHECK records their contradiction.

The manifest authenticates larger detailed row-conflict, subset-enumeration,
and localisation records under ignored generated/oc1251. Redundant full
censuses are kept there rather than committed. REPAIRS.json discloses two
owned-session interruptions used only to replace slow exact implementations
by equivalent checked algorithms; seeds, model and outcomes were unchanged.
