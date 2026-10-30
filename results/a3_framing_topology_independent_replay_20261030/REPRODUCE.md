# Stopped pilot reproduction

Use Python 3.12 standard library, one process, with the two specified step388 JSON inputs present in lane3 as listed in INPUTS.json. To use an exported scientific input elsewhere, set FRAMING_INPUT to its path. Run from the repository root, choosing an empty new output path:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/a3_framing_topology_independent_replay_20261030/audit438.py pilot results/a3_framing_topology_independent_replay_20261030/generated/replay
```

Compare `scientific.json` byte-for-byte to PILOT.json. This reproduces only the stopped pilot. The report script is not validated and must not be treated as a passed finalizer. Development's temporary-directory rehearsals were incomplete as explained in the note; the frozen full experiment was not authorized to proceed after that omission was discovered.
