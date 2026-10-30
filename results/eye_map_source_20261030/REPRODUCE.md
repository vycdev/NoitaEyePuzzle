# Step747 reproduction

The final source/scorer is the corrected version sealed in PRE_REDRAW_CIPHER_SEAL.json. All new trial IDs are747000000+; the valid64 paired screen blocks are747150000+, with32 EN/32 FI. Inherited machine RNG domains are unchanged by their pins. The original747100000+ screen is excluded and preserved under generated/initial_placement_attempt/ with its inputs, outputs, protocol and pins.

Use Apple Silicon macOS, Python3.12/numpy/scipy/ortools from `/Users/vycdev/eyeloop/venv/bin/python`, Node and clang++. No new package was installed. Public files and the code closure are identified individually by AUTHENTICATION.json; normalized books are generated/books.json. The final source uses actual book.book identities. The generated manifest gives SHA-256 and size for bulk inputs, packets, source diagnostics, draws, seed replays and excluded outputs.

For an isolated full corrected replay, from repository root:

```
/Users/vycdev/eyeloop/venv/bin/python results/eye_map_source_20261030/reproduce747.py
```

This creates only `results/eye_map_source_20261030/generated/standalone_reproduction/`, copies the named authenticated closure/public sources, compiles with repository-local TMPDIR, and runs the same corrected screen/audit/table rebuild. It shifts UTC guards to the replay start while preserving every seed and algorithm. It compares tables, selection, and complete packet SHA when original bulk is present. It refuses an existing replay directory. Historical receipts are never overwritten. This wrapper is supplied for future full replay; the task itself instead completed the exact eight-block packet regeneration, all-packet counter replay, independent physical/slow audits, and empty-directory tables/2000-draw rebuild documented in VALIDATION.json.

The direct pipeline files are source747.py/gibbs747.cpp, worker747.cjs, analysis747.py, study747.py, screen747.py and validate747.py. main747.py implements the pilot/instrument/power/main/robustness branches, which are NOT_APPLICABLE under the actual K0 construction stop. power747.py and the serialized controls exercise their finalizer/allocation logic without claiming pilot power. details747.py and carriage747.py are explicitly LATE_DESCRIPTIVE and do not affect any choice or label.

Two original clang invocations inherited macOS TMPDIR; their internal transient paths were not audited. Explicit task outputs and all bulk/caches are repository-local. The reproduction wrapper corrects the compiler TMPDIR handling. No raw Eye data, private fixture, game, login or other-process access is required.
