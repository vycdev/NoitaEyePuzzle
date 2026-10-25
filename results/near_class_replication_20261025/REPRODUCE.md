# Reproduction

This is the authorized October25 three-hour run, conservative17:42:00 to20:42:00UTC. Historical scripts and expired producers are never changed or launched. A future reproduction needs new owner direction, a new explicit UTC window and new output paths; do not remove deadline or write-once guards, overwrite receipts or restart this expired run.

Python3.12, existing local NumPy2.3.4, Node24.19.0 and the existing LLVM clang++/MSVC standard library are used. No installation. Public Gutenberg1400 and11940 are fetched once without login, with raw and normalized hashes in SOURCES. Scientific functions are imported from the unchanged pinned prior scripts. New source/key seeds, selected cells, splits and diagnostic definitions are in PROTOCOL and RECOVERY_PROTOCOL. No Eye key fitting occurs. Cached exposed Eye feature vectors are immutable inputs; the synthetic JS/C++ producers never open Eye ciphertext.

```powershell
$taskGen = Join-Path $PWD 'results/near_class_replication_20261025/generated'
$env:TEMP = Join-Path $taskGen 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $taskGen 'pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'

python -B scripts/near_class_replication_20261025.py prepare
python -B scripts/near_class_replication_20261025.py corpora
node scripts/near_class_replication_20261025.cjs controls
python -B scripts/near_class_replication_20261025.py controls
node scripts/near_class_replication_20261025.cjs nulls
python -B scripts/near_class_replication_20261025.py queue
node scripts/near_class_recovery_plan_20261025.cjs declare
node scripts/near_class_recovery_plan_20261025.cjs pilots
node scripts/near_class_recovery_plan_20261025.cjs identifiability

clang++ -O3 -std=c++17 scripts/near_class_recovery_pilot_20261025.cpp -o "$taskGen/recovery_pilot.exe"
& "$taskGen/recovery_pilot.exe" "$taskGen/pilot_en.txt" "$taskGen/PILOT_EN.json" 2026102501 en
& "$taskGen/recovery_pilot.exe" "$taskGen/pilot_fi.txt" "$taskGen/PILOT_FI.json" 2026102502 fi
python -B scripts/near_class_replication_20261025.py parameters
python -B scripts/near_class_replication_20261025.py ident_summary
python -B scripts/near_class_replication_20261025.py analyze
python -B scripts/near_class_replication_20261025.py uncertainty
node scripts/near_class_recovery_plan_20261025.cjs extraControls
node scripts/near_class_replication_20261025.cjs precision
python -B scripts/near_class_replication_20261025.py precision
```

The queue uses up to three task-owned child processes. Sources are paired across same-cell families; execution totals are not counts of independent experiments across families. Every main/fresh family stage is saved separately. Stage clocks are recorded in CLOCK.jsonl.

The original two pilot source/receipts are preserved. The original executed C++ source is pinned in PILOT_REPLAY_PROTOCOL and its ignored source snapshot; the committed source adds full-plant audit output and startup deadline/write-once guards. The search and plant functions are unchanged. The same two seeds are deterministically replayed into `generated/PILOT_REPLAY_EN.json` and `generated/PILOT_REPLAY_FI.json` with their `.audit.json` companions, then independently checked:

```powershell
clang++ -O3 -std=c++17 scripts/near_class_recovery_pilot_20261025.cpp -o "$taskGen/recovery_pilot_audit.exe"
& "$taskGen/recovery_pilot_audit.exe" "$taskGen/pilot_en.txt" "$taskGen/PILOT_REPLAY_EN.json" 2026102501 en
& "$taskGen/recovery_pilot_audit.exe" "$taskGen/pilot_fi.txt" "$taskGen/PILOT_REPLAY_FI.json" 2026102502 fi
python -B scripts/near_class_replication_20261025.py details
python -B scripts/near_class_replication_20261025.py closeout
python -B scripts/build_research_map.py
node --test tests/test_research_map.cjs
python -B scripts/near_class_replication_20261025.py checks
python -B scripts/near_class_replication_20261025.py finalaudit
```

Metadata correction: the first identifiability summary failed JSON serialization on a NumPy integer. The partial file is retained under generated, and only metadata writing is retried after integer conversion. Main simulations are not rerun. `put` now serializes before opening a write-once output.

The final report, IDEAS daily summary/rows, README and AGENTS header are intentional closeout edits. Tier1 results remain in IDEAS; there is no Tier2 map promotion. Build/check the existing map, stage only exact task paths, then run `python -B scripts/check_artifact_budget.py`. Keep generated bulk ignored; its manifest includes hashes. The original exact-original-key gate remains unchanged and earns zero credit. Commit/push are requested closeout, not external research posts.
