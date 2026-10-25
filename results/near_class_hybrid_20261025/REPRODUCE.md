# Reproduction

These commands describe the authorized October 25 run. Absolute deadline guards remain in place and producers refuse to overwrite their receipts. A later reproduction requires new owner direction, a new explicit UTC window and a separately pinned revision with a fresh repository-local output root. Do not remove guards to restart an expired run or delete historical receipts.

Python 3.12, Node 24.19.0 and NumPy 2.3.4. Reuse the existing repository-local NumPy under `results/anomaly_scan_20261025/generated/python`; nothing is installed or downloaded in this run. Exact existing corpus assets and source functions are pinned in SCOPE. Only `data/derived/messages.json` supplies actual cipher values. All task caches and temporary paths stay inside the repository.

```powershell
$taskGen = Join-Path (Get-Location) 'results/near_class_hybrid_20261025/generated'
New-Item -ItemType Directory -Force -Path "$taskGen/tmp","$taskGen/pip-cache" | Out-Null
$env:TEMP = "$taskGen/tmp"
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = "$taskGen/pip-cache"
$env:PYTHONDONTWRITEBYTECODE = '1'

node scripts/near_class_hybrid_20261025.cjs prepare
node scripts/near_class_hybrid_20261025.cjs controls
python -B scripts/near_class_hybrid_20261025.py controls
node scripts/near_class_hybrid_20261025.cjs target
python -B scripts/near_class_hybrid_20261025.py queue
node scripts/near_class_hybrid_20261025.cjs single
node scripts/near_class_hybrid_diagnostics_20261025.cjs nulls
node scripts/near_class_hybrid_diagnostics_20261025.cjs eyeBounds
node scripts/near_class_hybrid_diagnostics_20261025.cjs identifiability
node scripts/near_class_hybrid_diagnostics_20261025.cjs supportBounds
python -B scripts/near_class_hybrid_20261025.py diagnostics
python -B scripts/near_class_hybrid_20261025.py analyze
python -B scripts/near_class_hybrid_20261025.py queue fresh
python -B scripts/near_class_hybrid_20261025.py fresh_analysis
python -B scripts/near_class_hybrid_20261025.py focused
node scripts/near_class_hybrid_network_20261025.cjs declare
node scripts/near_class_hybrid_network_20261025.cjs target
python -B scripts/near_class_hybrid_network_20261025.py queue
python -B scripts/near_class_hybrid_network_20261025.py analyze
python -B scripts/near_class_hybrid_20261025.py verify main
python -B scripts/near_class_hybrid_20261025.py verify fresh
python -B scripts/near_class_hybrid_closeout_20261025.py summary
python -B scripts/near_class_hybrid_closeout_20261025.py provenance
python -B scripts/near_class_hybrid_20261025.py manifest
```

The main queue uses three task-owned child processes and saves every completed cell. Single-edit and null diagnostics used a fourth task-owned process during part of the main queue. Completed families' declared fresh selections and deterministic network replays were pipelined while other main families continued, briefly reaching five task-owned children; the final queues reuse completed receipts once. Early selection metrics must equal the final frozen metrics exactly. Sources are paired across encoders; replication totals count executions, not independent experiments across families. Seeds, source cells, language balance and split boundaries are in PROTOCOL. Every main cell has 128 training, 128 reference and 128 calibration sets. Selected fresh laws have 2,048 calibration and 2,048 independent audit sets; the original metric remains frozen. Robustness diagnostics are separately predeclared and do not select a replacement metric. The secondary32-column network audit uses exact deterministic replays and earns zero additional independent-set credit.

The final report, IDEAS, README and AGENTS updates are closeout mutations; do not rerun them into the owner's checkout merely to reproduce numbers. After intentional ledger edits, rebuild the research map and run its tests, then stage exact task paths and run `python -B scripts/check_artifact_budget.py`. The generated manifest lists hashes and sizes of ignored bulk. Historical source/receipt pins are verified separately.
