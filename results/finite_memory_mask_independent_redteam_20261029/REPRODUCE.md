# Exact commands, dependencies and artifact boundaries

Run at repository root on the named Apple Silicon Mac. Only Python standard
library and clang++ are required. No package, corpus, network or game input is
used. Python3.12 is explicitly selected; the shell's python3 is a different
system interpreter. Every stage is serial and every numerical pool is set to1.
The attempted `nice -n 10` printed `setpriority: Operation not permitted` and
then ran the process at inherited priority; no system setting was changed.

Original exact commands:

```sh
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/study.py freeze
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/study.py controls
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/study.py pilot
nice -n 10 /Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/study.py main
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/historical_compare.py
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/study.py regenerate
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/distinct_controls.py
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/replay.py
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/delivery.py
/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/check_artifact_budget.py
```

The `freeze` stage compiles each C++ source serially with
`clang++ -std=c++17 -O3 -DNDEBUG SOURCE -o OWNED_GENERATED_EXECUTABLE`.
The compiler command and source hashes are retained. Seed namespace292000000;
the physical C++ prehistories use its declared64-bit LCG, artificial plants use
Python Random(292000000). Accepting-mask files are sorted native uint32 values
on this little-endian host, read explicitly as little-endian uint32 in Python.

Main regeneration, without changing the original freeze, start or outputs:

```sh
/Users/vycdev/eyeloop/venv/bin/python3 -B results/finite_memory_mask_independent_redteam_20261029/study.py regenerate
```

This regenerates both counters' complete tables, certificates and witnesses
in `generated/clean_main`, and the full enumeration in `generated/clean_main_masks`.
The command enforces the original run's clock cap, so it is a within-run command.
For archival replay after that deadline, use the following read-only verification
and direct regeneration entry points; they do not claim a new gated experiment:

```sh
/Users/vycdev/eyeloop/venv/bin/python3 -B - <<'PY'
import json, sys
from pathlib import Path
p=Path('results/finite_memory_mask_independent_redteam_20261029').resolve()
sys.path.insert(0,str(p))
from study import compile_all, build
from audit import compare
compile_all()
specs=json.loads((p/'SPECS.json').read_text())
print(build(specs,p/'generated'/'archive_replay',p/'generated'/'archive_replay_masks')['validation'])
print(compare(p,p/'generated'/'archive_replay'))
PY
```

For complete archival control/pilot reruns, copy only the frozen sources and
protocol/theory into a fresh owned `generated/archival_run` directory, import
its study module, set `START=datetime.now(timezone.utc)`, and invoke
`freeze(); controls(); pilot()`. This creates a new clock/freeze; never overwrite
the committed historical freeze or claim the archival controls predated main.
The target and expected numerical answers were historically exposed.

Bulk witnesses/traces, short physical histograms, every control accepted-mask
file, corrupted rehearsal bundles, executable files and clean copies stay in
ignored generated/. GENERATED_MANIFEST.json gives each file's exact relative
path, byte size and SHA-256; it covers the complete control/replay output,
not just selected examples. Main compact tables/certificates/witnesses are also
committed. No original281 implementation file is used by any command.

Read allowlist: AGENTS.md; the two user-named reports and281 PROTOCOL/THEORY;
selected shared-ledger/map precedents for those reports; artifact checker and
Git metadata. After the main seal, read281 CELLS/TABLE/DIAGNOSTIC,
GENERATED_MANIFEST/VALIDATION and the exact main DAG/certificate/witness files
named in COMPARISON.access. No historical engine source, Eye array, scratch
tree, private fixture or excluded live step output was opened or hashed.
The first ledger keyword query returned more matching historical lines than
needed; subsequent excerpts were scoped to281/213 and did not open other
result files. This supplies no blind-answer-access claim.
