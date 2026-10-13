Python standard library only. Four fresh deterministic known decks are recorded in CONTROLS.json.
Use a NEW output directory for separately authorized reproduction; do not reuse ACTUAL_STARTED.
python scripts/tier1_arbitrary_rotate_deck_cribs.py --mode controls --out results/tier1_arbitrary_rotate_deck_cribs_20261013_fresh
python scripts/tier1_arbitrary_rotate_deck_cribs.py --mode prepare --root . --out results/tier1_arbitrary_rotate_deck_cribs_20261013_fresh
python scripts/tier1_arbitrary_rotate_deck_cribs.py --mode actual --approval ROOT_APPROVED --root . --out results/tier1_arbitrary_rotate_deck_cribs_20261013_fresh
The last command accesses canonical data once and requires separate explicit launch authorization.
GAP_TRACES is gzipped ASCII JSONL; other generated JSON gzip files decode to one JSON value.
Conditional run entry offsets/phases are explicit. Unknown initial coordinates remain symbolic.
SOURCE_SNAPSHOT.py and any CONTROL_SOURCE_EPOCH files preserve executed bytes.
