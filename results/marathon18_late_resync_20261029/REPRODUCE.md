# Reproduction

One serial worker; Python3.12 with numpy/scipy and Node built-ins only. No installation was needed. Set `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1`. The code sets other numerical pools to1. Temporary/cache paths stay in this task's ignored generated directory.

Frozen mechanism definitions and streams: MECHANISMS.json and IDEA_SEAL.json. Scientific runtime/code/book pins: STUDY_SEAL.json. Step234's lane8 TB3 packets and producer seal are pinned in INPUTS.json. Source code copied from234/109 is unchanged apart from local imports and the task's explicit BE3 namespace271; source plans from234 replayed with salt234 exactly. All scientific reads are exact allowlisted paths in ACCESS.json or the owned output directory; runtime IO receipts name actual reads.

Original order: `catalog.py`, `prepare.py`, `capability.py`, `rehearse_export.py`, `run.py`, `report.py`; then post-seal `audit.py`, administrative `fold.py`, `deliver.py`, map/tests/artifact check. Historical outputs and seals must not be overwritten by rerunning the original drivers. `run.py` refuses an existing STUDY_SEAL, and packet writers use exclusive creation.

Run a later clean non-destructive replay from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon18_late_resync_20261029/reproduce.py replay_screen
```

Choose a new final argument for another replay. It regenerates all80 packets, scores and complete summary, compares hashes, and writes solely to new owned ignored paths plus a compact receipt. The already completed original full regeneration is SCREEN_REGENERATION.json. If a book or frozen code pin differs, stop rather than silently substituting it. INPUTS.json authenticates the exact saved reference; it is not required for this later fresh-stream replay if the frozen job file and book closure remain available.

The late-shift capability uses2048 balanced resamples of whole TB3 groups, seed271900000. It moves stochastically rounded .10*S2 early equality counts into available lag9..32 opportunities, preserving S2, clipping when early mass is insufficient. This is an explicit measurement control, not a realizable new cipher family or a guarantee of mechanism effect variance. Actual tied arm/reference floors use fixed32 saved groups. Physical array calibration is recorded separately.

Generated files are listed with SHA256 and sizes in GENERATED_MANIFEST.json. Independent scatter replay: physical.py; independent direct detector supplement: audit.py. The supplement and administrative/delivery helpers were added after the scientific seal; no frozen scientific code, parameters, selection or verdict changed.
