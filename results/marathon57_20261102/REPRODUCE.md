# Reproduction

Run from repository root with the supplied Python3.12 venv. There are no downloads, package installs or external services. Core files are copied from913 and exact encrypted_map from911; PINS.json records original SHA256 and source paths. The runtime sets every numerical library to one thread and redirects TMPDIR/cache to own generated/. Use `-B` to prevent import caches elsewhere. Clang builds run one at a time; all science executes serially.

```
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon57_20261102/runtime915.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon57_20261102/control915.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon57_20261102/recount915.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon57_20261102/close915.py
```

The first three commands rebuild native libraries, make64 fresh full-size key roundtrips, generate1024 fresh Newton sources and same-key nulls, and recount a fixed first128 in each cell plus every additional CMAP/C positive. Move only this task's generated/control packets/rows to a task-local generated replay subfolder if regenerating, preserving the original outputs; never overwrite historical evidence. A new run's UTC start must be supplied to the runtime adapter to avoid counting historical elapsed time; keep namespace915 for exact deterministic science replay. Do not reroll seeds until a control passes. Runtime machine charges append, so a reproduction should use a new task-local generated replay path and preserve old charges.

Input Newton SHA256 c9b5713cf76b1ecd3dd5954802d7976578248094b8a50aab2de08d9e8a88bc19. Second-book choice Gutenberg11 is frozen but no Alice packet is built/encrypted because stage0 fails. The public raw Alice text is available in lane3 small_key_gate generated/pg11.txt, hash pinned; no copied bulk is needed.

CMAP rows contain only ciphertext-derived map clauses and ciphertext LATE5/no-double for C. TE alone uses source passages. Bulk packets contain known synthetic pt/ct/key/source/null receipts; rows have all card and summary inputs. GENERATED_MANIFEST.json pins size/SHA256 of ignored files. PINS.json and CODE_PINS.json pin scientific provenance and final task code. Recount uses the independent sliding-map algorithm from913, direct lag loops, tuple-index plaintext repeats and a separately written BFS component map; it does not use the primary union-find to grade maps. No Eye input is needed or permitted.

Power/pilot/main receipts are intentional mandatory-stop records, not implementation blockers. No recovery is attempted and the98%-plus-equivalence owner gate is unchanged. No shared map build is run; lane1 owns shared-ledger integration. Stage own files only, run `python scripts/check_artifact_budget.py`, commit and push; rebase if concurrent lanes advanced main.
