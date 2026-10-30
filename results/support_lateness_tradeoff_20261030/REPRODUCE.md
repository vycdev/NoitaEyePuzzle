# Step397 reproduction

Run from `/Users/vycdev/code/NoitaEyePuzzle-lane2`. Use `/Users/vycdev/eyeloop/venv/bin/python` (the unqualified `python` command is absent in the execution shell). Python 3.12, NumPy, Apple clang++ with C++17, and the recorded saved synthetic packets suffice. No corpus download or external service is needed. Every computation is serial. Set `PYTHONDONTWRITEBYTECODE=1`; numerical thread limits are set in common397 before importing NumPy. Put executables/logs under this task's ignored generated directory.

The exact read-only packet inputs and SHA256/byte pins are in INPUTS.json: step370 pilot/main in lane3, step381 pilot/main in lane6, and step386 pilot in lane2. Their committed generated manifests authenticate them before use. No other clone is written. All rows, including own nulls and no-triangle cases, are in GROUPS.csv. Stage1 uses the unchanged AST of step380's triangle_audit. The new longest-overlap tie breaker is explicitly preregistered; the counter itself is unchanged.

To reproduce from source, use an unused task-local output destination or preserve the primary receipts first. The delivered `verify397.py` makes `generated/verify397` with exclusive creation and checks primary outputs without replacing them; invoke it only once per fresh checkout/destination (an optional alphanumeric argument selects another fresh generated subdirectory):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/support_lateness_tradeoff_20261030/verify397.py
```

It recompiles the primary exact solver, reproduces all 72 cells byte-for-byte, and independently regenerates GROUPS.csv, DECOMPOSITION.csv and STAGE1.json into the fresh destination. Its clock retains this run's original cap; on a later date use the following standalone numerical commands, which do not run a new campaign or alter historical clock receipts:

```sh
clang++ -O3 -std=c++17 results/support_lateness_tradeoff_20261030/toy397.cpp -o results/support_lateness_tradeoff_20261030/generated/toy_rebuild397
results/support_lateness_tradeoff_20261030/generated/toy_rebuild397 results/support_lateness_tradeoff_20261030/generated/TOY_REBUILT.jsonl
clang++ -O3 -std=c++17 results/support_lateness_tradeoff_20261030/toy_legal397.cpp -o results/support_lateness_tradeoff_20261030/generated/legal_rebuild397
results/support_lateness_tradeoff_20261030/generated/legal_rebuild397 results/support_lateness_tradeoff_20261030/generated/LEGAL_REBUILT.jsonl
```

Before compiling, create `results/support_lateness_tradeoff_20261030/generated/tmp` and `generated/cache/clang`, and export TMPDIR, XDG_CACHE_HOME and CLANG_MODULE_CACHE_PATH to their absolute task-local paths. Do not run the two executables concurrently. Compare the rebuilt JSONL bytes with TOY_CELLS.jsonl and LEGAL_TOY_CELLS.jsonl. Seeds are 397000001 and 397000003; all named keys and A^8 words are exhausted before independent Monte Carlo. These keys are explicit finite toy families, not all S_N action banks. Six arms × twelve sizes × two ensembles =144 cells, each with 100,000 simulation draws. The sources emit full exact support PMFs and mean/SE controls for support, local repeats, and the pooled early-return ratio.

The law was fitted only once by freeze_frontier397.py and sealed in FRONTIER_SEALED.json/FRONTIER_SEAL.json before stage3.py read saved-arm rows. Preserve these files; do not refit after viewing held-out scores. stage3.py and stage4.py calculate the recorded transfer grade and placement. The legal-key companion was not used to refit or regrade the primary law. constructive397.py independently checks explicit long-orbit fixed8 keys and geometric triangles. CONSTRUCTIVE_CORRECTION.json records the initial toy/full-window ratio assertion correction without altering its physical witnesses.

No Eye file, array, hash, fitted key, private fixture, game/save/login, running excluded step output, external post/contact, other process, system/power setting or event log is needed. Only Stage4 uses the authorized E8/S2/floor scalars. Actual Eye overlap lengths are outside the scalar allowlist, so the delivered placement remains explicitly conditional on L. The single best next task in the note is a proposal, not executed here.
