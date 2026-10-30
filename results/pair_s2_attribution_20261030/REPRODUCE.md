# Reproduction

From repository root on the owner's multi-lane Mac, with the pinned read-only lane 6 and 8 producer paths and step 570 generated packets present:

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/pair_s2_attribution_20261030/attribution575.py
```

Run in a fresh owned copy or remove only this task's `generated/rebuild` before rerunning. The script reads original streams afresh, checks every saved group S2/opportunities and producer seals, writes rows and summaries, and then builds both again in an empty owned directory. Exact file sizes and hashes are in INPUTS.json. Step 570's existing four raw packet files and full saved rows are required; if missing, its committed generators `lf_generate.cjs` and `k0_generate.cjs` can be run with its `generated/pilot_jobs.json` and `generated/main_jobs.json`, writing outputs into this task's generated directory; recreate full saved scores via its committed pipeline in an owned copy before comparing. Do not replace the pre-existing jobs with new draws. No producer scoring helper is imported by this task.
