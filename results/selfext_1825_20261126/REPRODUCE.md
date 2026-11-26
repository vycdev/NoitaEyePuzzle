# Reproduce the self-extension pilot

Use an isolated checkout with the named opened practice inputs and reader assets from `PINS.json`. Supply the public Finnish VRT archive from the 1821 model receipt. The 1821 loader fetches its pinned English books if they are absent. The four-gram counts and lookup tables must regenerate byte for byte before the pilot begins.

Keep the published receipts in a separate directory under the checkout's ignored `generated/` storage during a new run. Set up the repository's Python 3.12 environment with NumPy, SciPy and python-sat, plus the existing Mac native reader assets and clang++.

```sh
mkdir -p generated/selfext_1825
printf '*\n' > generated/selfext_1825/.gitignore
python -B -c 'import datetime, json, time; from pathlib import Path; Path("generated/selfext_1825/start.json").write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.UTC).isoformat(), monotonic=time.clock_gettime(time.CLOCK_UPTIME_RAW))))'
python -B scripts/sx1825_run.py stage0 stage1 stage2
```

The toy draws use seed 18250071. The development packets and source models are fixed in `PINS.json` and `MODELS.json`. There are no new development draws. `RULE.json` fixes thresholds and budgets before the reader runs. Check `CASE_*.json` for the per-message offers, retained letters, conflicts, caps and physical certificates. Time-capped reader candidates can vary with scheduling. The recorded CPU times charge the shared initial call to each arm for comparison and count it once in the total measured work. Oracle letters come from opened synthetic answers only.

The published controller uses the documented memory-cap continuation from the start. The original first pass stopped on those caps even when a partial proposal was available. `CAP_CONTINUATION.json` records the correction and `initial_cap_handling/` preserves the affected receipts. The continuation reuses each completed reader call, including its measured CPU, and runs only the missing extensions.

Run `python -B scripts/sx1825_audit.py` before discarding the generated outputs to check the recorded offers against the compiled 1821 decoder, recompute their grades and verify every full legal replay.
