# Final scientific reproduction

The package retains an initial schema-validation epoch and one corrected final
run. The first preparation stopped before canonical access. See SCHEMA_CORRECTION.json.
Do not execute historical snapshots or rerun either pinned output directory.
To reproduce the final science, use the held current script and fresh output:

```powershell
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage controls --root 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle' --out 'results/tier1_sampo_body_hutton83_20261012_FRESH/run'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage prepare --root 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle' --out 'results/tier1_sampo_body_hutton83_20261012_FRESH/run'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage actual --root 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle' --out 'results/tier1_sampo_body_hutton83_20261012_FRESH/run'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage verify --root 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle' --out 'results/tier1_sampo_body_hutton83_20261012_FRESH/run'
```

Python3.12.10 standard library only; deterministic controls, no random seed.
All source/registry/canonical pins are in run/INPUTS.json and run/PREPARED.json.
No raw CSV/WAK, extra source inputs, packet duplication or historical execution.
Root MANIFEST.json covers both epochs using safe package-relative paths; gzip
pins include uncompressed size/hash. Manifest excludes its own hash but counts
itself. Both root generated/ and run/generated/ are ignored bulk. Header metadata
is opaque. Zero complete crib keys yield zero body output/reading credit.
