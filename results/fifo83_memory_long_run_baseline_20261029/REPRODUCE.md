# Reproduction

Run in a separate clean copy of this task directory, with Python 3.12 and SciPy 1.18.1. The scripts set numerical pools to one; do not run stages concurrently. The commands overwrite task-local outputs and clocks, so retain the archived seals when comparing hashes:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_memory_long_run_baseline_20261029/study.py controls
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_memory_long_run_baseline_20261029/study.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_memory_long_run_baseline_20261029/study.py main
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_memory_long_run_baseline_20261029/study.py validate
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_memory_long_run_baseline_20261029/aggregate_audit.py
```

The post-seal witness audit uses the original `FREEZE.json` hashes and main closed seal, so retain those pinned files to run `python postseal_audit.py` in that directory. Runtime and clocks vary; `generated/main.jsonl` and its SHA256 are deterministic under the frozen Python RNG implementation. The ignored generated manifest records this run's bulk files. The original altered-fixture reload timing defect remains historical and cannot be repaired by rerunning this sequence.
