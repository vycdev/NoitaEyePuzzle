# Step888 reproduction

Original start2026-11-02T08:05:11Z; hard end12:05:11Z. Python3.12 is /Users/vycdev/eyeloop/venv/bin/python; clang++ supports C++17; numpy and node are already available. No package was installed. Every numerical library is constrained to one thread. At most two native solver children run, all joined by their controller. The historical step884 tree remains read-only.

Use a separate fresh checkout/output copy for a later replay, preserving these original compact receipts. Change only that copy's common888.py START to its newly recorded UTC start; never extend this original run's budget. Public corpora and source_sampler867.dylib are read from the exact step884/source paths described by step884's REPRODUCE.md. Its bootstrap_replay884.py documents regeneration from committed source if the old generated libraries are absent; do not run a bootstrap that writes to preserved historical results. Rebuild those dependencies in the replay copy instead. This run used the existing local files and no downloads.

From repository root, prefix Python commands with PYTHONDONTWRITEBYTECODE=1 and use the absolute Python above. Set TMPDIR to "$PWD/results/label_wall_20261102/generated/tmp" for compiler calls. Commands:

1. Create generated/tmp and generated/cache. Run instrument888.py, then diagnose888.py; run snapshot888.py for exact initial-site counts. The latter is diagnostic-only and emits SNAPSHOT, not SAT/UNSAT credit. It can replay a deterministic prefix within the total30-minute diagnosis allowance when load prevents reaching an already recorded point. The original second attempt completed within300s; no diagnostic time cap was extended.
2. Read PREDICTION.md before LU2 construction. Compile: clang++ -std=c++17 -O3 results/label_wall_20261102/LU2.cpp -o results/label_wall_20261102/generated/LU2.
3. Run controls888.py. Stop on any FAILED_CONTROL. It independently enumerates all eight tiny catalogues and tests32 historical full-size cases, then six deliberate grading faults.
4. Run run888.py pilot. Only if its rule passes, run run888.py curve. The script fixes fresh seeds before creating plants. No new arm or cap may be selected afterward.
5. Run run888.py refute independently of curve passage. Its true WALK positives must reach SAT first; otherwise this stage is FAILED_CONTROL and its wrong candidates do not run.
6. A bank stage requires LU2_OPEN. If it did not open in the replay, do not execute or credit any bank/null rung.
7. Run recount888.py. It does not call the production grade or label functions, checks every serialized row and physically re-encrypts every completed key.
8. Run finish888.py report, finish888.py ledger, the map builder and test, then finish888.py manifest. Ledger edits are delivery work, not needed for numerical replay. Do not rerun them against the shared live ledger just to replay science.

All bulk inputs, answers, sealed outputs, diagnostic samples, binaries and logs are under this task's ignored generated/. GENERATED_MANIFEST.json records sizes/SHA256, CODE_PINS.json pins code and INPUT_PINS.json pins the exact historical synthetic/code/source inputs. Seeds are888500000–3(GIBBS curve),888500100–3(PLAIN curve),888600000–3(WALK),888610000–3(wrong random parameter draws). All other source and key construction follows the unchanged step884 functions. Procedural output seals precede grading; the controller is not operator-blind.

This is a synthetic supplied-actions/bank/origin capability study, not an actual-input recovery gate or a family exclusion. Censored search failures remain UNKNOWN. Nothing grants permission for an Eye run.

Delivery rebased onto concurrent commit c4ab5928 and folded its step885 pending ledger handoff. The original handoff can be recovered exactly with `git show c4ab5928:notes/pending/step885_IDEAS_ROWS.md`; generated/folded_handoffs/step885_source.json preserves that text, its original path/size/SHA256 and the upstream commit. PENDING_FOLD_AFTER_REBASE.json records the destination and relative-link correction. This housekeeping artifact is separate from all synthetic science inputs and outcomes. The map builder and all11 tests passed again after folding.

A second delivery fold used `git show e8439c08:notes/pending/step887_IDEAS_ROWS.md`, archived in generated/folded_handoffs/step887_source.json. PENDING_FOLD_AFTER_REBASE_2.json preserves its hashes, link rewrites and ledger-only scope. All original audit qualifications remain in IDEAS.
