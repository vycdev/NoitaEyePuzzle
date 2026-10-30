# Step 622 reproduction

Run from the repository root with Python `/Users/vycdev/eyeloop/venv/bin/python` and Node. One worker and one numerical thread; every process call is sequential. No Eye input, calibration, unfinished task, other-clone write or shared ledger update is involved. The initial start was 2026-10-30 09:23:57 UTC, the research stop is 12:03:57 UTC, and the hard cap is12:23:57 UTC. The requested20 minutes are reserved for delivery. Mac awake time is wall elapsed, per the owner's no-sleep environment declaration; no power/event log was read.

For a clean reproduction, copy this task's compact code and dependency receipts into a new owned directory at the same relative depth, leaving PROTOCOL.json absent for its initial setup command. Keep the committed protocol as the reference for comparison; setup regenerates the same scientific fields, book allocation, namespaces and settings. Copy REPORT_ADDENDUM.md into that new directory for the delivery-only formatting step below. Adjust only the UTC start/deadline guards in the copied setup/runner/generator to a fresh measured window and record that administrative change before controls. Never overwrite these packets or601 outputs. Do not run setup against this already frozen directory: it deliberately refuses a second freeze.

`setup622.py` reads only the named completed601 dependency and its55 pinned factory files; the completed601 factory authenticates the inherited581 closure from lane3. It copies that exact closure into owned ignored storage, checks byte sizes/SHA-256, exports the nine public normalized books, and constructs occurrence indexes before freezing any cases. The whole-word indexes retain every start offset, including duplicate strings. No public download is required. Input pins, factory pins and source support are in DEPENDENCIES, FACTORY_PINS and DONOR_SUPPORT.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export TMPDIR="$PWD/results/kin_united_word_donor_tradeoff_20261030/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/kin_united_word_donor_tradeoff_20261030/generated/cache"
export PYTHONPYCACHEPREFIX="$XDG_CACHE_HOME/pycache"
/Users/vycdev/eyeloop/venv/bin/python results/kin_united_word_donor_tradeoff_20261030/setup622.py
clang++ -O3 -std=c++17 results/kin_united_word_donor_tradeoff_20261030/closures622.cpp -o results/kin_united_word_donor_tradeoff_20261030/generated/closures622
clang++ -O3 -std=c++17 results/kin_united_word_donor_tradeoff_20261030/oracle_graph622.cpp -o results/kin_united_word_donor_tradeoff_20261030/generated/oracle_graph622
/Users/vycdev/eyeloop/venv/bin/python results/kin_united_word_donor_tradeoff_20261030/run622.py controls
/Users/vycdev/eyeloop/venv/bin/python results/kin_united_word_donor_tradeoff_20261030/run622.py pilot
```

Only when PILOT.json has `main_authorized:true` and current code matches both the control and pilot seals:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/kin_united_word_donor_tradeoff_20261030/run622.py main
/Users/vycdev/eyeloop/venv/bin/python results/kin_united_word_donor_tradeoff_20261030/run622.py manifest
```

The source/key factory, SHA RNG, truncated assignment kernel, physical producer and union feasibility planner are reused copies of601. They are named legacy622.cjs, encoders622.cjs and united622.cjs with only local module references changed. The old `assign` function in the copied united module is unused; projection622.cjs implements the frozen first-visit/retry law and exports full offers, overwritten coordinates, repeated-component conflicts and retries. WORD changes only per-entry proposal selection. Each layout's truncated/CHAR/WORD arms share source/key and the accepted S proposal; truncated S is conditional on united feasibility. Fixed E, all515 united links, inequalities, first25 values and caps remain unchanged.

measure622.py, oracle622.py, closures622.cpp, oracle_graph622.cpp and report622.py implement task-owned measurements. No601 numerical measurements are imported. The archived control authenticates601's generated/main/raw.jsonl against its manifest, selects two EN/two FI blocks without score selection, and canonically reproduces all32 CHAR packets (four source arms/two families/four blocks). It independently source-audits, physically decodes/re-encrypts and slowly recounts them. The pinned canonical passage finder is the only reused discovery routine; no original Eye detector receipt is read.

Every complete control/pilot/main packet receives an independent literal source/provenance audit, tape-based physical replay in both directions, no-double verification, two word checkers, and two lag reducers. The eight-block pilot and main reconstructions use absent owned destinations, all arms/families and both languages, and additionally compare independent compiled literal graph traversal (explicit path stack and finite83-label loops; Python prototype separately checked on small graphs) to the compiled reducer. Every rejected layout's equality-path witness is consumed against independently assembled constraints. Rows, tables, paired intervals and Markdown are rebuilt canonically from parsed compact rows. The actual writer handles unsupported, UNKNOWN/cap, unpowered, failed-control and empty-main branches before pilot.

The pilot sensitivity instrument passes centered empirical whole-block WORD–CHAR vocabulary differences plus exactly .10 through the same aggregate/t-test path used in reporting,10,000 n32 simulations, two-sided alpha .05,31df; its Wilson95 lower bound must be≥.80 separately for E/S. The two physical families have identical sources and are not duplicate language evidence. Null simulation uncertainty is reported with Wilson95 intervals and no point-estimate cutoff. Bootstrap intervals use10,000 whole-block draws; seed derivation is in report622.py. Empty denominators are null, missing/UNKNOWN pairs and bounds are explicit, and no source/language/floor score gates eligibility.

Failed attempts and the single permitted correction per harness bug stay in place under generated/, with compact failure/FIXES receipts. No stale PASS is accepted after code changes. Large normalized books, indexes, packets, keys, offers, caches, binaries, failure diagnostics and reconstruction outputs are ignored and covered by GENERATED_MANIFEST's sizes/SHA-256; the copied factory has its separate manifest. Compact per-family/layout rows keep each result blob below1MiB and the commit below5MiB.

## Delivery-only presentation and compact JSON

After `main`, the frozen pipeline has verified the machine-generated Markdown core. The delivered note repairs a single table delimiter and appends REPORT_ADDENDUM.md; REPORT_DETAILS.json and REPORT_PRESENTATION_AUDIT.json retain the arithmetic checks and hashes. No source, metric, gate or scientific code is changed. To apply the same presentation after a clean replay, run this once from the repository root (use the copied task path when replaying elsewhere):

```sh
/Users/vycdev/eyeloop/venv/bin/python - <<'PY'
from pathlib import Path
import json
p = Path('results/kin_united_word_donor_tradeoff_20261030')
note = Path('notes/KIN_UNITED_WORD_DONOR_TRADEOFF_20261030.md')
core = note.read_text()
addon = (p / 'REPORT_ADDENDUM.md').read_text()
if not core.endswith(addon):
    (p / 'generated/REPORT_CANONICAL_CORE.md').write_text(core)
    note.write_text(core.replace('|---|---|---|---:|---:|', '|---|---|---|---|---:|---:|') + '\n' + addon)
for name in ['CONTRASTS.json', 'PILOT_CONTRASTS.json', 'CONTROL_CONTRASTS.json']:
    f = p / name
    obj = json.loads(f.read_text())
    f.write_text(json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n')
PY
```

Run `run622.py manifest` after this step so generated core/report files are authenticated. Compact receipt whitespace is not scientific content; all canonical comparisons parse JSON. The old failed and interrupted controls remain in generated storage. No new outcome is generated for delivery.
