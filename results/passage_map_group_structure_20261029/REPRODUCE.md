# Reproduce the passage-map experiment

Use macOS or Linux, Python3.12 with numpy/scipy/ortools, Node and clang++. No package installation was needed. Numerical library thread counts are fixed to1 by the task Python module. Set `UV_THREADPOOL_SIZE=1`; use `node --v8-pool-size=1`. Run sequentially for the easiest six-worker limit. The original measured three-hour budget includes all orchestration and delivery.

Work in an isolated checkout. Read only the exact input paths in PROTOCOL.json, its nine public-book pins, and the named earlier methods. `NOITA_DATA_ROOT` must point to the original repository containing the copied public corpora and saved block-null input/start packet. Never substitute the private fixture or run a raw Eye detector. The sole saved INPUT replay is a check of the unchanged historical detector; every structural Eye calculation uses MAPS.json.

To reproduce without replacing committed receipts, select a fresh ignored output directory:

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
export NOITA_GROUP_OUTPUT=results/passage_map_group_structure_20261029/generated/replay
export NOITA_GROUP_START_UTC=$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')
export UV_THREADPOOL_SIZE=1
python scripts/passage_map_group_structure_20261029.py freeze
node --v8-pool-size=1 scripts/passage_map_group_structure_20261029.cjs replay
python scripts/passage_map_group_structure_20261029.py pilot
```

The pilot is mandatory. UNKNOWN fails; never apply the affine solver to the saved Eye maps after the failed pilot. Preserve original outcomes if a newer solver performs differently. The final implementation corrects a translation full83-cycle necessary-filter omission found by an independent control; all original pilot domains were<=30, so original outcomes are unaffected. Wall-capped search timing is machine-dependent.

Compile the enumerator with compiler temporary storage inside the fresh generated directory:

```sh
mkdir -p "$NOITA_GROUP_OUTPUT/generated/tmp"
TMPDIR="$PWD/$NOITA_GROUP_OUTPUT/generated/tmp" clang++ -O3 -std=c++17 scripts/passage_map_group_structure_20261029.cpp -o "$NOITA_GROUP_OUTPUT/generated/mapstats"
python scripts/passage_map_group_structure_stats_20261029.py eye
python scripts/passage_map_group_structure_extra_20261029.py
python scripts/verify_passage_map_group_structure_20261029.py degree
python scripts/verify_passage_map_group_structure_20261029.py finite
python scripts/passage_map_group_structure_relations_audit_20261029.py
node --v8-pool-size=1 scripts/passage_map_group_structure_20261029.cjs random
node --v8-pool-size=1 scripts/passage_map_group_structure_20261029.cjs affine
node --v8-pool-size=1 scripts/passage_map_group_structure_20261029.cjs block
python scripts/passage_map_group_structure_finish_20261029.py diagnostics
python scripts/passage_map_group_structure_stats_20261029.py random
python scripts/passage_map_group_structure_stats_20261029.py affine
python scripts/passage_map_group_structure_stats_20261029.py block
```

For each law, run `node --v8-pool-size=1 scripts/passage_map_group_structure_20261029.cjs pool LAW` then `python scripts/passage_map_group_structure_stats_20261029.py LAW`, with LAW `cycle83_swap1_100` or `nonabelian_letter_permutations`. Production stops each pool after1,800seconds or65,536packets, before testing ranks. For byte-exact scientific-input replay, set `NOITA_POOL_PACKET_CAP` to that law's recorded `packets` in its POOL.json; this replays exactly its original case-ID prefix, ignoring the per-law wall cutoff but retaining the overall clock cap. Unset that variable before generating the other production cohort. Every complete set matches all18lengths, consuming each passage once. Too few complete sets do not become an8192-sample p-value by bootstrap or repeated reuse.

After all distributions are complete, run `python scripts/passage_map_group_structure_finish_20261029.py compare`. Summary, raw generated map sets, enumerator input streams, per-set statistics and supplied-key audits are pinned in GENERATED_MANIFEST.json. The final C++ implementation adds a descriptive provenance split to every cohort without changing frozen primary counts; original prefix and complete-core replays are preserved. Timed-word syntax alone does not prove that off-overlap actions are positional. Run `python scripts/passage_map_group_structure_strict_relations_20261029.py` after the syntactic audit: it certifies396shorter-identity consequences and leaves2084not certified, with no independence claim or new p-value. No inferential endpoint was selected or dropped to improve significance.

The report/ledger helper writes the requested publication paths and should not be run as part of a read-only reproduction. Production closeout builds the research map, runs its Node tests and checks the staged artifact budget. Preserve AGENTS.md and historical pins; no new Completed sections, raw Eye reads, fitted key/plaintext, recovery gate or decoding.
