# Reproduction and limits

From the lane-9 repository root, with the exact pinned lane-2 factory and lane-1 public books available, run the following once into a new destination. `prepare.py` verifies the 48 listed pins and copies historical factory files into this task's ignored directory; it does not execute historical writers. The bootstrap and workers use one numerical thread.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_complete_prose_onset_20261030/prepare.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_complete_prose_onset_20261030/rehearsal.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_complete_prose_onset_20261030/run.py pilot pilot_rebuild_new
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_complete_prose_onset_20261030/postpilot_audit.py
```

Compare `packets.jsonl`, `measured.json` and `report.md` with `generated/pilot_a/`; timing is excluded. The generation pass seals source, key, paired plaintext and exact relative-state forecast before physical measurement. `run.py` is preserved for reproduction but was created after the pre-pilot freeze, a separate documentation deviation. The post-pilot action-order mutation audit verifies rejection but cannot repair the missed pre-pilot gate. No command here authorizes or runs the main cohort. Large synthetic packets and factory copies are ignored and pinned in GENERATED_MANIFEST.json; the main scientific output is absent by rule.
