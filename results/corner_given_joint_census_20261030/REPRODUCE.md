# Reproduction

From repository root, with the three authenticated archived main files at the paths in AUTHENTICATION.json, use a clean owned `results/corner_given_joint_census_20261030/generated/` directory. Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1` and run `/Users/vycdev/eyeloop/venv/bin/python results/corner_given_joint_census_20261030/census617.py`. The start clock in this one-off driver binds this run; for later reproduction copy the driver inside the owned directory and replace its start with the new UTC start. The code refuses to overwrite the re-export directory. Compare parsed JSON, not clocks or timing. The 5,000 bootstrap replicates use seed 617.

For source regeneration, after the above census create `generated/reexport_jobs.json` by filtering the archived jobs to VALIDATION.json's eight trial IDs. Run from the repository root with the pinned source files present:

```
EDIT_NAMESPACE=582000000 NOITA_DATA_ROOT="$PWD" node --single-threaded --v8-pool-size=1 -e 'require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)' "$PWD/results/corner_given_joint_census_20261030/worker617.cjs" "$PWD/results/corner_given_joint_census_20261030/generated/reexport_jobs.json" "$PWD/results/corner_given_joint_census_20261030/generated/regenerated.jsonl" 9999999999
```

Compare parsed packet JSON against `generated/reexport/packets.jsonl` sorted by trial and family. The worker is a task-local copy of the pinned historical producer; it is used only for re-export, never as the independent counter. It and the detector share the historical source/discovery dependencies. Generated manifest hashes describe the current run, not timestamp-independent expectations.
