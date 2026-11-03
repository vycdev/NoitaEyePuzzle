# Regeneration

Python3.12, numpy, standard library and the byte-pinned981 engine/null library. Read980/981inputs only; all writes stay under984paths. Use /Users/vycdev/eyeloop/venv/bin/python with PYTHONDONTWRITEBYTECODE=1.

The fresh run uses these commands in order (freeze generation records the original research-clock start and must be given a new declared start for a new experiment):

```text
python scripts/lfnm984_pilot.py
python scripts/lfnm984_freshness.py
python scripts/lfnm984_freeze.py
# stage, artifact-budget check, commit and push freeze; authenticate FREEZE_PUSHED984.json
python scripts/lfnm984_generate.py
python scripts/lfnm984_run.py
python scripts/lfnm984_recount.py
python scripts/lfnm984_freshness.py --close
# preserve the pre-Eye freshness inventory and receipt, then:
python scripts/lfnm984_accounting_checkpoint.py
# only on credited gate pass, the original once-only target command:
python scripts/lfnm984_run.py --eye
python scripts/lfnm984_freshness.py --close
python scripts/lfnm984_recount.py
python scripts/lfnm984_close.py
python scripts/lfnm984_verify_artifacts.py
```

Reuse byte-pinned results/leading_free_naming_981_20261103/generated/engine and null981.dylib by copying into984generated as engine and null984.dylib. Rebuilding on another toolchain may change binary hashes and needs a new freeze. Public books regenerate from the Gutenberg URLs in FRESHNESS984.json using the recorded exact normalization; replacements, source IDs and hashes must remain fixed for replay. All seeds and schedules are in FREEZE984.json; no hidden-entry selection depends on solver performance. Manifest TSV columns are SHA256, byte size, relative generated path.

The original target run is consumed. Audit retained target inputs and sealed outputs with the recount; do not start a second target search as a replay. Use a new owned output root and declared audit start for regenerated synthetic calls. Run the report writer without redirecting its console output into generated storage before manifest verification.
