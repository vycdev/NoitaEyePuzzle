# Step 131 precheck

Run from repository root with `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/step131_precheck_20261029.py`. The script authenticates the exact paths in the step 97 protocol and step 111 provenance, records score field names, and rewrites only this task's PRECHECK.json. It does not generate packets or inspect Eye data. Checkpoints change on rerun. The original start is recorded in the receipt and report; a rerun is not the original run.
