# Step 297 receipts and regeneration

Run from the repository root with `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12), single-worker numerical pools set to one by the code. The 19 historical dependencies are enumerated and authenticated in `AUTHENTICATION.json`. The copied step 270 search/solver and enumerator preserve the pinned scientific code; `common.py` supplies the owned-directory path adapter. Historical step 290 files were not modified.

The ignored generated files are individually inventoried in `GENERATED_MANIFEST.json` (SHA-256 and bytes). Build binaries in an otherwise empty owned copy with:

```sh
clang++ -O3 -std=c++17 results/ciphertext_only_n7_redteam_completion_20261029/search270.cpp -o results/ciphertext_only_n7_redteam_completion_20261029/generated/search270
clang++ -O3 -std=c++17 results/ciphertext_only_n7_redteam_completion_20261029/oracle_197.cpp -o results/ciphertext_only_n7_redteam_completion_20261029/generated/posterior_enumerator
```

The exact historical execution was `/Users/vycdev/eyeloop/venv/bin/python -B` on `auth290.py`, `check290.py`, `preflight290.py`, `rehearsal290.py`, `full_rehearsal290.py`, `barrier297.py`, followed by the rehearsal `report`/`clean` calls and `run297.py` in this directory. The runner freezes before drawing seeds and deliberately refuses to repeat a selection. **Do not rerun timed searches for reproduction.** With the original sealed generated streams present, run `/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n7_redteam_completion_20261029/diagnose297.py` to independently check JSON-value seed replay and physical/posterior streams; it preserves the frozen report failure. The pre-freeze clean fixture rebuild used `run297.report('REHEARSE', list(range(290090000,290090004)), list(range(290091000,290091004)), replay=False)` and `run297.clean` with the same arguments. A full report with replay enabled fails on the frozen tuple/list comparison. The fixture intentionally bypassed replay and reused two packets; it was not a seed-replay control or solver-recovery benchmark.
