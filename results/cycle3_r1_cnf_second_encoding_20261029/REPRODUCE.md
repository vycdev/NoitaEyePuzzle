Run only in a disposable copy of the owned results directory: the commands overwrite receipts and generated files. The original four packet/answer/output files and their manifest must be available read-only at the exact lane-8 paths in the script. Python 3.12 and PySAT with CaDiCaL 195 (version pinned in PROTOCOL.json) are required; no other numerical worker is used. Replace the start timestamp in memory for a new measured run, without modifying the frozen script:

```sh
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/cycle3_r1_cnf_second_encoding_20261029/generated"
export TMP="$TMPDIR" TEMP="$TMPDIR"
/Users/vycdev/eyeloop/venv/bin/python -c 'import importlib.util, datetime; p="results/cycle3_r1_cnf_second_encoding_20261029/experiment.py"; s=importlib.util.spec_from_file_location("second_encoding",p); e=importlib.util.module_from_spec(s); s.loader.exec_module(e); e.START=datetime.datetime.now(datetime.timezone.utc); e.clock("replay start"); e.barrier(); e.extra(); e.pilot(); e.mainrun(); e.generated_manifest()'
```

The seed-generated pilot packets and the four authenticated input exports are deterministic. Solver outputs, times, clock entries, and their hashes are run-specific. The original exported packet byte hashes and original planted keys can be verified against the original manifest only after sealing the new outputs. No RUP proof is claimed or generated; tiny UNSAT fibers are independently checked by exhaustive key enumeration.

After the run is sealed, execute the separate physical evaluator with `/Users/vycdev/eyeloop/venv/bin/python results/cycle3_r1_cnf_second_encoding_20261029/independent_audit.py`.
