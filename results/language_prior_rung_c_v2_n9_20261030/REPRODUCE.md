# Step448 reproduction

Python: `/Users/vycdev/eyeloop/venv/bin/python` (3.12, NumPy). macOS Apple Silicon. Use one computational worker; imported common.py limits numerical pools to one thread and redirects temp files to this task's ignored generated/tmp. All new seeds/namespaces448000000+. The two436 historical seeds are analysis-only replays, as explicitly requested.

Run from repository root with `PYTHONDONTWRITEBYTECODE=1`. Do not overwrite archived448 receipts when reproducing; make a new task-local copy and point its ROOT appropriately. Do not modify436,349or shared helper files.

1. Copy the exact kernel files listed in KERNEL_PINS.json from results/language_prior_rung_c_n9_20261030, including generated/language_model.json and generated/search349. If the binary is unavailable, compile the pinned search349.cpp with `clang++ -std=c++17 -O3 -o generated/search349` in the task directory, and record the changed binary hash. Book evaluator token files are read-only436 products. They can be regenerated from the exact nine SOURCE_DESIGN paths/hashes using436's language436.normalize and the recorded80%plant split.
2. Set START.json to the new monotonic/UTC start and14400second cap. The archived run conservatively charges from2026-10-30T02:50:10Z.
3. Run `/Users/vycdev/eyeloop/venv/bin/python -B results/language_prior_rung_c_v2_n9_20261030/diagnose448.py`.
4. Run the same command with `precheck448.py`. This freezes P0 before generating8fresh full-length plants, builds/seals all A/B2 outputs, then grades. P0 requires mean truth-posterior gain>0 and at least6/10positive, counting the two historical catalogues. Missing truth classes fail the precheck; they do not supply invented finite gains.
5. Only if P0 PASS, run `campaign448.py`. It freezes/runs the A-only finder, then rehearses and hashes the pilot protocol. All subsequent generation is conditional on the declared stop rules. Never bypass the pilot power or development gates.
6. Run `finish448.py`. It records binding P0 stops if applicable, audits likelihoods/certificates/seals, renders the report/pending rows, and hashes ignored bulk outputs.
7. Stage only this task directory and its two notes files; run `/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py`. Do not build the shared research map. Commit and push origin main; rebase on push conflict.

The original436 files remain unchanged. Kernel/class masses and source channels remain frozen; B2's exactness is conditional on its stated order5 Markov window surrogate of empirical book windows. Catalogue estimates and class ranks are finite-discovery results. No unicity, crib-bit law, Eye access, or recovery-gate transfer is part of reproduction.
