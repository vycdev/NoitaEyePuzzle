# Reproduce related-text models, October25,2026

Use a fresh repository-contained ignored output directory; producers refuse to overwrite receipts. `NOITA_RELATED_OUTPUT` changes only task output locations and is checked to stay inside the repository. Current executed sources before that I/O option are hash-preserved in generated/source_versions. Do not rerun report/ledger writing in the owner's checkout; those are one-time closeout mutations.

Python3.12, Node24.19.0, NumPy2.3.4. Current run reuses NumPy already under results/anomaly_scan_20261025/generated/python; no package was installed. If reproducing without it, install only into the replay's generated/python with TEMP/TMP/PIP_CACHE_DIR set as below, using `python -m pip install --target "$taskReplay/generated/python" numpy==2.3.4`. This optional dependency install was not executed in this run.

Exact public corpus pins and existing prepared natural trees are listed in SOURCE_VERIFICATION and SOURCES. If the prepared corpus assets are absent, regenerate only those exact normalized texts/trees with functions corpus/natural_tree in scripts/anomaly_scan_20261025.py (do not run its expired command-line research stages), or copy the two pinned CORPUS files from this run's source asset store. No historical answer/private fixture is needed.

PowerShell environment (process-local):

```powershell
$env:NOITA_RELATED_OUTPUT = 'results/related_text_models_20261025/generated/replay1'
$taskReplay = Join-Path (Get-Location) $env:NOITA_RELATED_OUTPUT
New-Item -ItemType Directory -Force -Path "$taskReplay/generated/tmp","$taskReplay/generated/pip-cache" | Out-Null
$env:TEMP = "$taskReplay/generated/tmp"
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = "$taskReplay/generated/pip-cache"
$env:PYTHONDONTWRITEBYTECODE = '1'
```

Absolute research deadlines are deliberately retained. After the original deadline these producers refuse new runs; a newly authorized reproduction needs an explicit new deadline in a separately pinned source revision. Do not remove guards to restart an expired research task.

Ordered commands (stages were sometimes run concurrently but use disjoint task-owned outputs):

```powershell
node scripts/related_text_models_20261025.cjs prepare
node scripts/related_text_models_20261025.cjs controls
python scripts/related_text_models_20261025.py controls
python scripts/related_text_models_20261025.py run_main
node scripts/related_text_models_inference_20261025.cjs freeze
node scripts/related_text_models_inference_20261025.cjs alignmentControls
python scripts/related_text_models_audit_20261025.py sources
node scripts/related_text_models_20261025.cjs target
python scripts/related_text_models_20261025.py analyze
python scripts/related_text_models_20261025.py verify_main
python scripts/related_text_models_audit_20261025.py admissibility
python scripts/related_text_models_estimator_20261025.py run_validation
python scripts/related_text_models_estimator_20261025.py fresh_fit
python scripts/related_text_models_audit_20261025.py validation
python scripts/related_text_models_estimator_20261025.py run_training
python scripts/related_text_models_estimator_20261025.py run_lawstress
python scripts/related_text_models_estimator_20261025.py assess
python scripts/related_text_models_estimator_20261025.py cross_stress
python scripts/related_text_models_estimator_20261025.py law_stress
node scripts/related_text_models_inference_20261025.cjs eyeFeatures
python scripts/related_text_models_estimator_20261025.py infer
node scripts/related_text_models_hmm_20261025.cjs declare
node scripts/related_text_models_hmm_20261025.cjs generate 2
node scripts/related_text_models_hmm_20261025.cjs generate 3
node scripts/related_text_models_hmm_20261025.cjs generate 4
python scripts/related_text_models_hmm_20261025.py unit
python scripts/related_text_models_hmm_20261025.py validate
python scripts/related_text_models_hmm_20261025.py target
node scripts/related_text_models_hmm_20261025.cjs stress 2
node scripts/related_text_models_hmm_20261025.cjs stress 3
node scripts/related_text_models_hmm_20261025.cjs stress 4
python scripts/related_text_models_hmm_20261025.py stress
node scripts/related_text_models_words_20261025.cjs declare
node scripts/related_text_models_words_20261025.cjs controls
python scripts/related_text_models_words_20261025.py controls
python scripts/related_text_models_words_20261025.py queue
python scripts/related_text_models_words_20261025.py analyze
python scripts/related_text_models_words_20261025.py fresh
python scripts/related_text_models_words_20261025.py confirm
node scripts/related_text_models_isomorph_20261025.cjs declare
node scripts/related_text_models_isomorph_20261025.cjs generate
node scripts/related_text_models_isomorph_20261025.cjs target
python scripts/related_text_models_isomorph_20261025.py summarize
python scripts/related_text_models_isomorph_20261025.py interpretations
python scripts/related_text_models_closeout_20261025.py synthesize
```

Synthesis writes compact results in the chosen task output. Original report/ledger closeout command was `python scripts/related_text_models_closeout_20261025.py report`; it prepends IDEAS/AGENTS and must not be repeated against the existing historical ledger. Final checks were the research-map build/test, syntax checks, diff whitespace check, staged metadata-only artifact budget, preservation pins and remote commit verification. No run_all.py or unrelated research was executed.
