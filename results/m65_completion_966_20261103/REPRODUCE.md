# Reproduce step966

Python3.12/numpy and Apple clang++ only; no packages installed. Run from repo root with PYTHONDONTWRITEBYTECODE=1 and owner venv Python. Import m65c966_common before any inherited m65 helper: it redirects all caches/outputs/accounting into this task; never execute historical common/runner entrypoints directly.

Original order: m65c966_stage0.py; m65c966_run.py freeze; source preflight corrections1/2 (retained JSON, before plants); m65c966_run.py setup, PILOT, GATE, eyefreeze; commit/push; eyeprepare; commit/push certified controls; eyerun. These authorizations are consumed: NEVER rerun eyerun or remove guards. The active source cohort is the final LEGALITY_RULE966.json; original/intermediate freezes are preserved. The complete sourcebook URLs and hashes are in SOURCES.json; PG119 uses the retained SOURCE_DOWNLOAD_FALLBACK.json public endpoint.

Anatomy: dt966_common.py freezes classes; dt966_anatomy.py reconstructs exact frozen nulls from272certificate records and loads historical depths. Only M62 K1/K2/R1/R2 need instrumented Eye replays, each guarded and cached. Completed cached replays are loaded without another census. Do not delete guard/output files or rerun a consumed Eye replay. Source code and raw count/domain receipts are committed.

Design: dt966_screen.py freeze then power. H14/threshold61/70,6of8packet pass,>=80%machine rejection, positive control>=6of8. Seeds966320000+100*j+i sources and966330000+100*j+i keys in committed historical inventory order;8books102,108,111,119,123,128,102,108. Positive966340000+i/966350000+i. Synthetic-only power reproduction is allowed into a fresh owned generated directory; it supplies no new Eye/gate credit. Every power packet and its source/key/hash is retained in ignored generated/plants. Canonical tokenizer/rate follows each machine's copied pinned model.

Closeout: m65c966_close.py audit and finish; required lane1 ledger/map/artifact checks. Recompute saved-output grades with audit without any census. Timings, compiler UUIDs and administrative Git checkpoints are run-specific. GENERATED_MANIFEST.json authenticates the ignored full manifests. No forbidden/private source is needed.
