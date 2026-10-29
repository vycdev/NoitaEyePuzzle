# Reproduction

Run from this repository root, with Node and the supplied Python environment. The exact read-only source and historical files, local closure and book hashes are in INPUTS.json; validate them before import. The frozen production files and protocol are in FREEZE.json. Do not run historical drivers into their original output directories. The auditor and human-readable delivery generator were added after the pilot seal and did not alter the frozen scientific pipeline.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
R="$PWD/results/lf4_layout_sensitivity_20261029"
/Users/vycdev/eyeloop/venv/bin/python -c 'import json,hashlib,pathlib; p=pathlib.Path("results/lf4_layout_sensitivity_20261029"); rows=json.loads((p/"INPUTS.json").read_text()); assert all(pathlib.Path(x["path"]).stat().st_size==x["bytes"] and hashlib.sha256(pathlib.Path(x["path"]).read_bytes()).hexdigest()==x["sha256"] for x in rows); f=json.loads((p/"FREEZE.json").read_text()); assert all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in f["code_and_protocol_sha256"].items())'
mkdir -p "$R/generated/reproduce"
LAYOUT_GEN="$R/generated/reproduce" node "$R/worker.cjs" pilot 8 348010000
LAYOUT_GEN="$R/generated/reproduce" LAYOUT_SUMMARY="$R/generated/reproduce" /Users/vycdev/eyeloop/venv/bin/python "$R/analyze.py" pilot 8 348010000
cmp "$R/generated/pilot.jsonl" "$R/generated/reproduce/pilot.jsonl"
cmp "$R/generated/pilot_scores.json" "$R/generated/reproduce/pilot_scores.json"
cmp "$R/PILOT.json" "$R/generated/reproduce/PILOT.json"
/Users/vycdev/eyeloop/venv/bin/python "$R/deliver.py" --table > "$R/generated/reproduce/PILOT_GROUPS.csv"
/Users/vycdev/eyeloop/venv/bin/python "$R/deliver.py" > "$R/generated/reproduce/report.md"
cmp "$R/PILOT_GROUPS.csv" "$R/generated/reproduce/PILOT_GROUPS.csv"
cmp notes/LF4_LAYOUT_SENSITIVITY_20261029.md "$R/generated/reproduce/report.md"
node "$R/postseal_fault_audit.cjs"
```

The fixture stream can be regenerated with `LAYOUT_GEN="$R/generated/reproduce" node "$R/worker.cjs" fixture 9 348000000`; its scores use `analyze.py fixture 9 348000000` with both destination variables set as above. The baseline comparison used the lane-4 `worker.cjs` `source()` and `factory.cjs` with the nine fixture seeds and compared every source plan, root, key and ciphertext array, not a historical driver. `barrier.py` runs the boundary and report-branch controls, using the original fixture stream. Avoid overwriting the sealed original stream. The main namespace was never generated because the depth sensitivity gate failed. `PILOT_SEAL.json` and `GENERATED_MANIFEST.json` bind outputs; `CLOCK.jsonl` records checkpoints.
