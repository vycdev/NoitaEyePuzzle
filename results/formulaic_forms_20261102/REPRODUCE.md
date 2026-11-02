# Reproduce step911

Use a fresh checkout with this task's ignored generated/ initially empty. Keep
the committed receipts as the comparison target. Never delete prior evidence
to replay in place. Only synthetic public source files are needed. The frozen
keys879 adapter reads the exact lane1 dependency paths listed in PINS.json;
it never writes there. Those dependencies must be available at the pinned
hashes. No Eye input or909/910 result directory is involved.

From the repository root, use one worker and one numerical thread. The original
start was2026-11-02T14:33:32Z. Replay mode resets only the clock origin once in
generated/replay_origin.json; all source laws, seeds and statistics remain fixed.

```sh
export PYTHONDONTWRITEBYTECODE=1
export FORMULAIC911_REPLAY=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p results/formulaic_forms_20261102/generated/tmp results/formulaic_forms_20261102/generated/cache
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/runtime911.py
clang++ -O3 -std=c++17 -dynamiclib results/formulaic_forms_20261102/repeat911.cpp -o results/formulaic_forms_20261102/generated/repeat911.dylib
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/fetch911.py
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/catalog911.py
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/run911.py control
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/run911.py screen
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/encrypt911.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/encrypt911.py power
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/encrypt911.py confirmation
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/recount911.py
```

The driver preserves the real FAILED_CONTROL outcome. The standalone formula
uses the repaired Cook bank directly; the original bounded packing failure is
retained in CONTROL_REPAIR.json. Existing public bytes must match BOOKS.json;
fetch911 aborts if a mutable public download has changed. The excluded bilingual
prayer is pinned but never normalized or screened. No natural encryption occurs
because every source cell has zero MAPW. Package versions are in FINAL_CHECKS.
BeautifulSoup 4.15.0 and soupsieve 3.0.4 were installed only into the authorized
venv, using generated/cache/pip. No global installation was performed.

The cloned scientific code is byte-identical. New runtime911 remaps seed
namespaces to911; inherited 907 CI strings map deterministically into911 too.
Seeds use SHA256, never Python hash(). A 1024-set Newton stream, the one formula
fixture, and source-first document-order enumeration fully determine the run.
New recount source logic has only a JSON-key normalization repair. The raw
ciphertext-map diagnostic is independently rebuilt by partition signatures.
The original 903/907 observer results remain historical and unchanged.

Only close911 writes the report/pending file. It also hashes owned generated
files and checks frozen pins. The artifact-budget command is run on staged
metadata; no shared research-map build is allowed in this side lane.
