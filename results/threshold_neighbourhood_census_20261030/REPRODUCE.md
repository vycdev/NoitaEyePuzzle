# Reproduction

The pins in INPUTS.json and PRE_PILOT_SEAL.json identify the read-only lane-1 factory and nine public books. CLOSED_SEAL.json from step 305 identifies the lane-15 saved raw and closed ciphertexts; no historical answers are needed. The factory checks every listed input before import and records its actual post-check read closure. Python bytecode and task cache writes are disabled or routed into the new owned output directory. Requires the recorded Python 3.12 environment and Node, and uses one worker and numerical pools of one.

From the repository root, choose a new, nonexistent directory name in this command. The route runs the pre-pilot physical, graph, score and full-report rehearsal, then the exposed four-group pilot and the full census with its separate empty report rebuild and second physical replay:

```sh
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -c 'import sys,pathlib; sys.path.insert(0,"results/threshold_neighbourhood_census_20261030"); import census,preparation,run; census.G=census.P/"generated"/"fresh_reproduction"; census.G.mkdir(); (census.G/"tmp").mkdir(); (census.G/"cache").mkdir(); preparation.G=census.G; preparation.main(); sys.argv=["run.py","pilot"]; run.main(); sys.argv=["run.py","main"]; run.main()'
```

The main JSONL is deterministic: compare its SHA-256 with VALIDATION.json; compare tables.json and report.md with the manifest. Checkpoints, read logs and seals contain timestamps and therefore are not byte-identical. The input identities, physical comparisons and detector/graph recounts are checked in the route itself. The first exploratory `generated/witness_rehearsal.json` was produced with the factory and trial 305100000, EDIT_NAMESPACE=305000000, and the same one-thread environment; it is not an input to the frozen run. Earlier preparation directories are retained as preparation history, not scientific results. The pre-pilot seal and pilot gate are historical commitments and must not be overwritten by reproduction.
