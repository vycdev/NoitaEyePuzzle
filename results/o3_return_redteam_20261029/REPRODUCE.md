# Reproduction and generated-artifact manifest

The original execution used Python 3.12 from `/Users/vycdev/eyeloop/venv`, Node, the pinned lane 4 historical scripts, and the nine exact lane 1 book paths in PROTOCOL.json. Every historical pin and original generated manifest entry is authenticated before the fresh pilot. Read-only inputs remain in those exact locations; no Eye data is required. The original execution commands were run from the lane 6 repository root, serially:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/step135_run.py precheck
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/step135_run.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/step135_run.py confirm
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/step135_run.py validation
node --single-threaded --v8-pool-size=1 results/o3_return_redteam_20261029/step135_late_key_audit.cjs results/o3_return_redteam_20261029/generated/confirm_packets.jsonl
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/step135_supplement.py
```

The hard-coded original start and exclusive output creation make these commands intentionally unsuitable for overwriting the original receipts. To reproduce later without overwriting them, run the following from the repository root. It makes an ignored local copy, changes only the copied controller's clock start, and uses the original frozen input/code pins; the latter remain checked at their original paths. The regenerated jobs, packets and scores use the same seeds and are replays, not new samples. Clock and I/O path metadata will differ.

```sh
mkdir -p results/o3_return_redteam_20261029/generated/reproduction/generated/tmp results/o3_return_redteam_20261029/generated/reproduction/generated/cache
cp results/o3_return_redteam_20261029/step135_*.py results/o3_return_redteam_20261029/step135_*.cjs results/o3_return_redteam_20261029/PROTOCOL.json results/o3_return_redteam_20261029/PROTOCOL.sha256 results/o3_return_redteam_20261029/generated/reproduction/
/Users/vycdev/eyeloop/venv/bin/python -c "from pathlib import Path; import datetime; p=Path('results/o3_return_redteam_20261029/generated/reproduction/step135_run.py'); s=p.read_text(); s=s.replace('2026-10-29T14:32:18+00:00',datetime.datetime.now(datetime.timezone.utc).isoformat()); p.write_text(s)"
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/generated/reproduction/step135_run.py precheck
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/generated/reproduction/step135_run.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/generated/reproduction/step135_run.py confirm
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/generated/reproduction/step135_run.py validation
node --single-threaded --v8-pool-size=1 results/o3_return_redteam_20261029/generated/reproduction/step135_late_key_audit.cjs results/o3_return_redteam_20261029/generated/reproduction/generated/confirm_packets.jsonl
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/o3_return_redteam_20261029/generated/reproduction/step135_supplement.py
```

The separately authored key audit is post-confirmation and cannot repair the binding precheck's incomplete independence. The precheck receipt means numerical replay passed, not that the requested process gate passed. `GENERATED_MANIFEST.json` records size and SHA-256 for the original ignored files; `SEAL.json` was written before aggregation and pins confirmation packets and scores. Do not treat reproduction as new evidence or run it over historic data.
