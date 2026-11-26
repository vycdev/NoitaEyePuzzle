# Replaying step 1817

Use macOS on Apple Silicon, Python 3.12, NumPy, SciPy and PySAT. Use a
separate checkout and a new ignored task directory. On a new run, initialize
`START.json` with the current UTC timestamp and `CLOCK_UPTIME_RAW`. Retain
the original receipts separately. The Stage 0 receipt records the step 1815
revision, rule, reader source, both miss inputs and the other regression inputs.
Materialize its native and worker file pins from the archived workspace.
The new runner copies the native assets into its own ignored directory.

After setting the Python and temporary directory environment, run the
stages in sequence.

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
python -B scripts/fs1817_run.py 0
python -B scripts/fs1817_run.py 1
# Stage and commit RULE.json, the Stage 1 receipt and the fs1817 reader
# and worker sources. Run scripts/check_artifact_budget.py on that stage.
python -B scripts/fs1817_run.py 2
```

The known-key draw derives seeds from the first eight big-endian bytes of
SHA-256 of `fs1817-known-key/<generator label>`. Stage 1's finite selector check
uses seed 181701 and the archived outputs for its two path and ranking checks.
Stage 2 replaces only the rule on the five exact input packets. It commits
all five decisions before accessing synthetic evaluator keys. Verification
and retained byte counts come from `python -B scripts/fs1817_close.py`.

After a Stage 2 pass, `python -B scripts/fs1817_run.py 3` uses the audited
public source candidates and the frozen proposal order. It draws from locally
committed evaluator seeds and publishes input hashes before any search.
Use the retained masked inputs for an exact replay. A newly drawn cohort is a
new experiment. If the time check admits Stage 4, use
`python -B scripts/fs1817_run.py 4` for the declared four development packets.
CPU-limited SAT branch choices can vary with runtime conditions.
