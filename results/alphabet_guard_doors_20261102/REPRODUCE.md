# Step 882 reproduction

Use the owner's Python 3.12 at `/Users/vycdev/eyeloop/venv/bin/python`. All numerical libraries run with one thread; launch at most two numerical workers. No raw Eye inputs are required or permitted. This step uses existing 879/K0, not concurrent 881. Do not read steps 880/881.

Provision the historical 879 read-only generated dependencies and public book/model/vendor dependencies described in its REPRODUCE.md. This run found them already present in lane3, lane1 and lane2; it did not modify another clone or install anything. The copied source adapter explicitly rejects scratch/raw-message paths. Scientific Eye reference values are committed receipts already used by879, principally876/EYE_COMPARATOR.json. Exact code/metadata hashes and the base commit are in INPUTS.json.

Run full regeneration in a fresh checkout with this task's generated outputs absent. Preserve the current generated receipts; scripts use exclusive creation to prevent accidental overwrite. Create `results/alphabet_guard_doors_20261102/generated/tmp` and `generated/cache`, set TMPDIR/XDG_CACHE_HOME there, and set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, VECLIB_MAXIMUM_THREADS, MKL_NUM_THREADS, NUMEXPR_NUM_THREADS, BLIS_NUM_THREADS and UV_THREADPOOL_SIZE to1. Compile:

```
clang++ -O3 -std=c++17 -dynamiclib results/alphabet_guard_doors_20261102/native882.cpp -o results/alphabet_guard_doors_20261102/generated/native882.dylib
clang++ -O3 -std=c++17 -dynamiclib results/alphabet_guard_doors_20261102/search882.cpp -o results/alphabet_guard_doors_20261102/generated/search882.dylib
```

Link task-local generated/native876.dylib and closures870.dylib to the read-only879 generated versions, and generated/nine882.dylib to879/generated/nine879.dylib. The source adapter provisions its other task-local read-only library links. Shell compilation must inherit task-local TMPDIR/cache; the initial run's unpinned compiler-transient qualification is in REPAIRS.json.

The common invocation below uses the already committed boot754 startup workaround; `entry882.py` then redirects task storage to882:

```
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/alphabet_guard_doors_20261102/entry882.py SCRIPT [ARGS]
```

Execute sequentially unless explicitly a two-worker pair:

1. `study882.py controls 8`; then `apre882.py` after its completion. The879 pilot tuples are power inputs only, never pooled into882 main.
2. Two workers: `study882.py mainA 1024 0 2` and `study882.py mainA 1024 1 2`; join both. `aseal882.py mainA`.
3. `study882.py delay0 512`; independently `theory882.py` may use the second slot. Join both. `aseal882.py delay0`.
4. Two text-free workers: `searchstage882.py 0 2` and `searchstage882.py 1 2`; join both. `selectkernel882.py` freezes the alphabet-indexed laws. Full current kernel grid is committed before search. No text is used by these workers.
5. Compile/run tiny_bound882.cpp and tiny_guard_bound882.cpp into task-local generated executables; save their JSON to TINY_BOUND_EXHAUSTIVE.json and TINY_GUARD_BOUND_EXHAUSTIVE.json. Run `guardcheck882.py`. These exhaustive rechecks do not tune a sampler.
6. `controls882.py`; it validates all folded codec cells and all prescribed faults through the real final label, including every label/empty branch. `bstudy882.py pilot 128`; `bpower882.py`; `foldreport882.py`. The serial pilot is correctly converted to a two-worker main forecast. Window selection is LATE5, then CMm5, then smaller w; forecast JOINT51<2% receives no main.
7. If powered and eligible, two workers: `bstudy882.py mainB 1024 0 2` and `bstudy882.py mainB 1024 1 2`; join both. `btables882.py`.
8. `review882.py mainA delay0`, retain its RECOUNT.json as RECOUNT_A.json; `review882.py pilot mainB`, retain RECOUNT_B.json; merge the two stage dictionaries into RECOUNT_ALL.json. Recount every CMm5/JOINT51 corner plus16 balanced packets/cell; all packets get a full-nine-cycle audit. Run `sourcecheck882.py`, `replaycontrols882.py`, `provenance882.py`, then `deliver882.py`.
9. `manifest882.py` records ignored output sizes/hashes and compact delivery counts. Stage only the task's new results files, notes/ALPHABET_GUARD_DOORS_20261102.md and notes/pending/step882_IDEAS_ROWS.md. Run the repository's staged artifact-budget check and `git diff --cached --check`. Do not run the research-map build or edit shared ledgers.

Scientific output is deterministic given the pinned historical/public dependencies and seeds. Timing, absolute paths, compiler UUIDs, logs and checkpoints need not be byte-identical. `FULL_TABLES.json` points to bulk full distributions; `GENERATED_MANIFEST.json` authenticates the retained bulk. Conditional empirical prior prices are not key entropy, and raw guarded-bank kernels are not silently equated with physical guard output kernels.
