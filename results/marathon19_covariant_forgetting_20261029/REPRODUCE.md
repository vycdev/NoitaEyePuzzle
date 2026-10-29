# Reproduction

One serial worker; Python3.12 standard library plus scipy for the exact beta lower
bound, Node built-ins. No installation. Use the explicit owner venv. Every
numerical pool is1; Node uses --single-threaded --v8-pool-size=1. All writes and
caches are in this owned directory or its ignored generated/ subtree.

Original chronology: separate Stage0 ledger commit350ebfef; baseline.py;
catalog.py; sealed toy.cjs; run.py (screen,32 calibration,power,32 pilot);
audit.py; replay.py clean_delivery; report.py; administrative closeout/checks.
Original drivers write frozen historical destinations and must not be rerun
against them. The safe complete replay is:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_covariant_forgetting_20261029/replay.py fresh_replay_tag
```

Choose a never-used final tag. It reconstructs all896 packets including352
block nulls, scores, decisions and compares the closed original hashes, writing
new task-owned generated files and one new compact replay receipt. It needs
the pinned public books and code closure in INPUTS.json, not ignored inputs
from another clone or a Windows machine. It stops on a pin mismatch.

TOY.json was produced by the sealed toy.cjs. Exhaustive label permutations and
integer pair-state DP verify the stated toy law, with theory.md supplying the
all-key conditional proof. audit.py independently checks49,152 toy suffix cases,
all896 production counts,36 direct detector packets and all corrected floor/pilot
decisions. This validation is disclosed as post-seal, without scientific changes.
CATALOG.json records full mechanical storage formulas, not entropy claims.
GENERATED_MANIFEST.json lists ignored jobs, packets, scores, logs and replays.
archive_baseline.py additionally reconstructs the two original Stage1 wrapper
versions in generated/archives/confound and verifies their original seal hashes.
