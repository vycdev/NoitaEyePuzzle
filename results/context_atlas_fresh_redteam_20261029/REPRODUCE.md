# Reproduction and boundaries

The read-only source root is `/Users/vycdev/code/NoitaEyePuzzle`; the two saved step 121 files are the exact paths in `saved.py`. Verify their hashes and the source closure in `SEAL.json` and `generated/fresh_source.jsonl.closure.json`. Use Python 3.12, Node, `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle`, `PYTHONDONTWRITEBYTECODE=1`, `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=VECLIB_MAXIMUM_THREADS=NUMEXPR_NUM_THREADS=UV_THREADPOOL_SIZE=1`; put TMPDIR and XDG_CACHE_HOME under the new task's ignored generated directory. Run one process at a time, Node with `--single-threaded --v8-pool-size=1`. Never overwrite existing receipts. The initial sealed verifier had a syntax typo; `OUTPUT_SEAL.json` records the sole post-seal edit. The distinct injection audit was post-census and cannot restore the original chronological gate.

From the repository root with a fresh empty copy of this task's `generated/` and the pinned source closure:

```
P=/Users/vycdev/eyeloop/venv/bin/python
D=results/context_atlas_fresh_redteam_20261029
PYTHONDONTWRITEBYTECODE=1 $P $D/precheck.py
PYTHONDONTWRITEBYTECODE=1 $P $D/saved.py
PYTHONDONTWRITEBYTECODE=1 $P $D/pilot.py
PYTHONDONTWRITEBYTECODE=1 $P $D/structure_precheck.py
PYTHONDONTWRITEBYTECODE=1 $P $D/pilot_structure.py
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle node --single-threaded --v8-pool-size=1 $D/detector_check.cjs $D/generated/pilot_packets.jsonl $D/generated/pilot_scores.jsonl
PYTHONDONTWRITEBYTECODE=1 $P $D/counter_check.py $D/generated/pilot_packets.jsonl $D/generated/pilot_scores.jsonl
PYTHONDONTWRITEBYTECODE=1 $P $D/selector.py
$P -c 'import json,sys; p=sys.argv[1]; json.dump(json.load(open(p+"/SELECTOR.json"))["jobs"],open(p+"/generated/fresh_jobs.json","x"))' "$D"
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle node --single-threaded --v8-pool-size=1 $D/source.cjs $D/generated/fresh_jobs.json $D/generated/fresh_source.jsonl
PYTHONDONTWRITEBYTECODE=1 $P $D/census.py
PYTHONDONTWRITEBYTECODE=1 $P $D/verify.py
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle node --single-threaded --v8-pool-size=1 $D/detector_check.cjs $D/generated/verification_packets.jsonl $D/generated/verification_scores.jsonl
PYTHONDONTWRITEBYTECODE=1 $P $D/counter_check.py $D/generated/verification_packets.jsonl $D/generated/verification_scores.jsonl
PYTHONDONTWRITEBYTECODE=1 $P $D/aggregate_check.py
PYTHONDONTWRITEBYTECODE=1 $P $D/injection_audit.py
```

For the explicit two-packet old-ID source replay, `generated/replay_jobs.json` is made by extracting `id,trial,m,level,c,stage` from the first two `saved8.jsonl` records and passed to `source.cjs` with an unused replay output name; compare entire generated packets to those saved records. `OUTPUT_SEAL.json` records exact bytes and hashes for all generated files after the original writers exited; clocks, elapsed times, closure timing and delivery metadata need not reproduce byte for byte. All supplied natural-language text is synthetic source material, not an Eye decryption.
