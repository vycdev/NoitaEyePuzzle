# Reproduce SWEEP716

Use macOS arm64, Apple Clang, Python 3.12 and NumPy. Recreate the earlier
generated build paths from [NODECOST2](../nodecost2_1393_20261117/REPRODUCE.md)
and [SUBTREE716](../subtree716_1402_20261118/REPRODUCE.md) if needed. Use the
revealed synthetic packets from steps 1389 and 1398. The round-robin and
discrepancy variants use the same scoring tables and frontier from step 1393.
Stage 0 verifies the published hashes and the first 8,192 complete English
branch records. Historical sources and old outputs should be mounted read-only
in a replay checkout.

Use fresh ignored output space for a timed replay. Remove the archived step
1407 receipt directory from that replay checkout only, and create a fresh
`START.json` with `start_utc`, `start_awake` from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`,
and `hard_awake_seconds=14400`. Keep the original tracked receipts in Git.

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
mkdir -p generated/sw1407/inputs generated/sw1407/outputs generated/sw1407/tmp generated/sw1407/cache
printf '*\n' > generated/sw1407/.gitignore
python -B scripts/sw1407_build.py
python -B scripts/sw1407_run.py 0
python -B scripts/sw1407_run.py 1
# Commit stage 1 and the two schedules before launching the pilots.
python -B scripts/sw1407_run.py 2
# Commit PICK.json and STAGE2.json. Only run stage 3 when PICK.json names a variant.
python -B scripts/sw1407_run.py 3
```

The controller runs at most two single-threaded native searches and waits for
its own children. Elapsed caps are fixed. The number of completed expansions
depends on machine load. The planted key only measures search reachability.
The original packet seed is retained. The seven-card test uses the indicated
pinned earlier toy, with both queue orders enabled from the root and no frontier
cap. Development calls save one witness per distinct text for independent
all-nine replay. The frozen 1404 guard reads the byte-identical 1398 scoring
tables at their pinned paths. Selection uses the best two distinct certificates
in each complete pool, which is sufficient for the frozen R0 rule.

In the original run, the system Python launched all native main-stage calls
successfully and failed during the final grading loop. The following
command finishes that audit under Python 3.12 using the already completed
native outputs and without launching a solver.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sw1407_grade.py
```
