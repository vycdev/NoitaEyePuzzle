# Reproduction and preservation

Python 3.12 standard library and the already installed clang++ 21 are sufficient. No package installation or download was used. Use a newly authorized isolated checkout and a fresh output folder; the scripts deliberately refuse to overwrite receipts. Do not delete this run to reproduce it.

The default controller output is `results/anchor_site_literal_sweep_20261027/v2/`; the one extension writes its sibling `extension/`. Bulk files are ignored under each `generated/` folder. `GENERATED_MANIFEST.json` pins every retained bulk file, including the failed first implementation and its source snapshots. All commands run from the worktree root.

Before reproduction, select a new `BASE_OUT` in the controller, update its historical scope-start metadata, and initialize `BASE_OUT/CLOCK.jsonl` with current UTC, current Windows QueryUnbiasedInterruptTime in seconds, `initial_seconds=0`, and a 12,600-second cap. The historical first clock row is retained here and must not be reused as a fresh clock. Every later stage checks this same measured-awake budget; native workers also have a 3,300-second stage ceiling and reserve five minutes for closeout.

The corrected base sequence is:

```powershell
python -X utf8 scripts/anchor_site_literal_20261027.py prepare
python -X utf8 scripts/anchor_site_literal_20261027.py build
python -X utf8 scripts/anchor_site_literal_audit_20261027.py
python -X utf8 scripts/anchor_site_literal_20261027.py plants
python -X utf8 scripts/anchor_site_literal_20261027.py controls
python -X utf8 scripts/anchor_site_literal_20261027.py analyze-controls
python -X utf8 scripts/anchor_site_literal_20261027.py eyes
python -X utf8 scripts/anchor_site_literal_20261027.py analyze-eyes
```

The authorized single extension follows base exhaustion:

```powershell
python -X utf8 scripts/anchor_site_literal_extension_20261027.py prepare
python -X utf8 scripts/anchor_site_literal_extension_20261027.py build
python -X utf8 scripts/anchor_site_literal_extension_20261027.py audit
python -X utf8 scripts/anchor_site_literal_extension_20261027.py plants
python -X utf8 scripts/anchor_site_literal_extension_20261027.py controls
python -X utf8 scripts/anchor_site_literal_extension_20261027.py analyze-controls
python -X utf8 scripts/anchor_site_literal_extension_20261027.py eyes
python -X utf8 scripts/anchor_site_literal_extension_20261027.py analyze-eyes
python -X utf8 scripts/anchor_site_literal_closeout_20261027.py audit
```

Read both `generated/INSPECTION_TEXTS.txt` files in full, then record the actual inspection; generating a receipt alone is not inspection. Before delivery:

```powershell
python -X utf8 scripts/anchor_site_literal_closeout_20261027.py preserve
python scripts/check_artifact_budget.py
```

Stage the report, pending ledger, five new scripts and compact receipts before the artifact check. Shared files are intentionally excluded. Commit/push only `side/anchorlit`.

The two exact read-only external inputs are the main checkout's public `results/near_class_replication_20261025/generated/CORPUS_en.json` and `CORPUS_fi.json`. Their byte hashes are in each `SOURCES.json`; the alphabet/text objects originate from Gutenberg 1400 and 11940. Never traverse their parent result folders or scratch. The sole Eye input is the worktree's `data/derived/messages.json`, expected SHA-256 `b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`.

All subprocesses inherit repository-local TEMP/TMP/pip-cache directories and single-thread numerical-library settings. Four single-thread native workers run at most; their temporary execution-state wake request is reset on exit. No persistent tool, system or power settings are changed.
