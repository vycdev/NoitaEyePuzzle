Step782, lane3. Run from repository root through non-login pipes:
mkdir -p results/fence_rail_parity_20261031/generated/tmp results/fence_rail_parity_20261031/generated/cache
clang++ -O2 -std=c++17 results/fence_rail_parity_20261031/watch782.cpp -o results/fence_rail_parity_20261031/generated/watch782
clang++ -O3 -std=c++17 -dynamiclib results/fence_rail_parity_20261031/verify782.cpp -o results/fence_rail_parity_20261031/generated/verify782.dylib
zsh results/fence_rail_parity_20261031/launch782.sh prepare 840 results/fence_rail_parity_20261031/entry782.py prepare782 run
zsh results/fence_rail_parity_20261031/launch782.sh campaign 11000 results/fence_rail_parity_20261031/entry782.py pipeline782 run
zsh results/fence_rail_parity_20261031/launch782.sh validate 1800 results/fence_rail_parity_20261031/entry782.py validation782 run
zsh results/fence_rail_parity_20261031/launch782.sh rebuild 1800 results/fence_rail_parity_20261031/entry782.py validation782 rebuild
One serial numerical worker; at most2 including key child. Generated storage is ignored and task local. Existing outputs require fresh empty task-local generated subdirectories for full regeneration; do not overwrite sealed cohorts. Saved779 bulk remains streamed in its original clone, never copied. Runtime scientific dependencies and source laws are pinned in PINS.json; other clones are read-only.
The current start is fixed to2026-10-31T20:06:28Z. A later authorized replay needs a task-owned start and namespace, never an inherited clock. No raw Eye input, solver, key fitting or recovery credit. b/B15 Eye target is absent from the four allowed receipts and is deliberately unavailable; see FLAT_B_TABLES.
