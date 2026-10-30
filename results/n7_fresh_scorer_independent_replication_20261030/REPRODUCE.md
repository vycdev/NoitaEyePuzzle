# Step 365 reproduction and interpretation

The ignored `generated/` files are part of the receipts. Verify every size and SHA-256 against `GENERATED_MANIFEST.json`; the manifest does not reconstruct absent sealed search streams. The source and import closure, protocol, seeds, caps and success rule were frozen in `FREEZE.json` before pilot generation. The two native executables were compiled before that freeze; their hashes are in the post-run generated manifest, not in the pre-run freeze. Historical search, generator and exact enumerator are shared, and the historical source implementation was viewed before the separately written scorer. Withholding is dataflow rather than filesystem isolation.

From the repository root with Python 3.12, one worker, `PYTHONDONTWRITEBYTECODE=1`, and numerical pools set to one, build the two executables if recreating a copy (this does not reproduce a timed catalogue):

```sh
clang++ -O3 -std=c++17 results/n7_fresh_scorer_independent_replication_20261030/dependencies/search270.cpp -o results/n7_fresh_scorer_independent_replication_20261030/generated/search270
clang++ -O3 -std=c++17 results/n7_fresh_scorer_independent_replication_20261030/dependencies/oracle_197.cpp -o results/n7_fresh_scorer_independent_replication_20261030/generated/posterior_enumerator
```

The fresh run was `python -B results/n7_fresh_scorer_independent_replication_20261030/run365.py`, after `controls365.py`, `toys365.py`, `tiny365.py`, `check_sources365.py`, `check_tc365.py`, `census_fixture365.py`, the supplied-key rehearsal and `barrier365.py`. Do **not** rerun `run365.py` on the existing receipts: searches are time-bounded and nondeterministic in proposal count, and the controller forbids repeated outputs. The timed fixture `REHEARSAL` is a separate unsuccessful search capability check, not a main case.

With the original ignored streams present, the following reconstructs the full pilot and main integer/rational tables, certificates and reports in newly emptied owned directories, verifies the input/output seals and checks JSON-value seed replay, without rerunning timed searches:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B -c 'import sys; sys.path.insert(0,"results/n7_fresh_scorer_independent_replication_20261030"); from runner365 import report; print(report("PILOT",[365010000],[365010001])); print(report("MAIN",list(range(365100000,365100004)),list(range(365200000,365200004))))'
```

This replay uses the stored enumeration streams and their recorded census counts; the original run also executed the complete 197 enumerator on each fresh packet. `MAIN_REPORT.json` includes exact fractions and compact physical alignment certificates; the ignored explicit certificates contain both complete legal key/text witnesses and the common named ciphertext. The 98% ball comparison and the search/information labels are conditional on the frozen toy source and prior. No natural-language readability claim follows from the nulls.
