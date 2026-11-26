# Replay step 1815

Use macOS, Python 3.12, NumPy, SciPy and PySAT. Materialize the step 1813 input and
native asset pins in its retention manifest. Steps 1795 and 1805 supply the
evaluation material and stage 2's development bank lists. Use the archived
instructions to regenerate missing fixtures. The runner copies the historical
reader assets to the new ignored directory.

Start in a separate clean checkout with empty step 1815 worker outputs. Copy the
step 1815 `RULE.json` into its results directory and initialize that directory's
`START.json` with the current UTC timestamp, `time.clock_gettime(time.CLOCK_UPTIME_RAW)`
as `start_awake`, and 14,400 as `hard_awake_seconds`. Set the library environment
before starting.

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
python -B scripts/fs1815_run.py 0
python -B scripts/fs1815_run.py 1
```

The known-key control derives draws from the first eight bytes of
SHA-256 of `fs1815-known-key/<generator label>`, interpreted big-endian. Stage 1
uses the exact held-back-site reader inputs referenced by the five step 1813
decisions, replacing only the rule. Verify the rule and input commitments
before replay. SAT results near CPU limits can vary with scheduling. The
grader reads synthetic evaluator keys after every decision has a commitment.

After Stage 1's decision seal and grade, run
`python -B scripts/fs1815_checks.py` to compare 256 small release selections
to exhaustive enumeration and replay the short-path scores through physical
card moves. The archived run's Stage 1 gate kept the held-out and fresh
packets unopened.
