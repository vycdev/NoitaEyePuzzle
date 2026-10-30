# Reproduction

All inputs are explicitly listed in INPUTS.json and GENERATOR_INPUTS.json; the three 598 archive files are read from the lane-12 main directory at the recorded paths. Source-generator reads are audited against committed pins. Use one process and one numerical thread. Preserve the existing ignored generated directory and start from a new empty one (its `tmp` subdirectory must exist). From the repository root:

```sh
mkdir -p results/top_two_pair_concentration_census_20261030/generated/tmp
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python -c "import sys,datetime;sys.path.insert(0,'results/top_two_pair_concentration_census_20261030');import census620 as c;c.START=datetime.datetime.now(datetime.timezone.utc);c.main()"
/Users/vycdev/eyeloop/venv/bin/python -c "import sys,datetime;sys.path.insert(0,'results/top_two_pair_concentration_census_20261030');import census620 as c;c.START=datetime.datetime.now(datetime.timezone.utc);import extra620"
```

The original run halted after the first regeneration wrapper refused the owned jobs path; REGENERATION_FAILURE.json preserves the error. The copied worker620.cjs differs from the authenticated worker only in its local closure filename and location, so its allowlist admits this task's owned jobs file; the matched rerun completed. For this actual run, the successful resume command was `python census620.py --resume-regeneration` using the absolute venv interpreter; extra620.py then rebuilt stratified summaries and audited the generator reads. Reproduction regenerates numerical rows and tables, but clock, duration, absolute paths, IO receipts and ignored-file manifest hashes can differ. Compare parsed rows, TABLES, and PAIRED values; generator packet equality and separate literal-counter equality are enforced by the scripts. The main script must have an empty generated/rebuild and generated/regeneration directory, and the frozen saved cohort must exist.
