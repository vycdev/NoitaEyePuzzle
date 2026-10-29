# Reproduce step119

Work in a clean copy of this task's output directory, from the repository root. Verify `PROTOCOL.sha256`, the 23 prior pins in `AUTHENTICATION.json`, and the 27 prior-pinned shared code files in `SHARED_COMPONENTS.json`. The source factory imports the exact read-only lane2 dependencies, whose source catalog imports the nine lane1 books; those paths and hashes are disclosed in the historical allowlist and step105 provenance. Do not invoke historical `run.py`. No Eye read is needed. Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1`, use `python -B`, and place TMPDIR and XDG_CACHE_HOME under this task's generated directory. The generated packet writers use exclusive creation: retain the sealed originals and use a clean task directory for a replay.

Revalidate historical inputs with `auth_step119.py`, `dependencies_step119.py`, `replay_step119.py`, `mask_audit_step119.py`, `scatter_replay_step119.py`, and Node `--single-threaded --v8-pool-size=1 detector_step119.cjs`, followed by `score_replay_step119.py`. The replay factory consumes the 24 specified trials via `factory_step119.cjs`; compare its source, complete key and book with the authenticated saved packets as in FACTORY_REPLAY.json.

The frozen `pilot_trials` and `confirm_trials` arrays in PROTOCOL.json are written as JSON lists to `generated/pilot_trials.json` and `generated/confirm_trials.json`. Sequential commands, using `/Users/vycdev/eyeloop/venv/bin/python -B` and `node --single-threaded --v8-pool-size=1`:

```sh
TASK=results/static_bias_redteam_completion_20261029
node --single-threaded --v8-pool-size=1 "$TASK/factory_step119.cjs" "$TASK/generated/pilot_trials.json" "$TASK/generated/pilot_factory.jsonl"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/study_step119.py" packets pilot
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/study_step119.py" pilot
# Continue only if both tests and the frozen time forecast pass.
node --single-threaded --v8-pool-size=1 "$TASK/factory_step119.cjs" "$TASK/generated/confirm_trials.json" "$TASK/generated/confirm_factory.jsonl"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/study_step119.py" packets confirm
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/study_step119.py" validate confirm
node --single-threaded --v8-pool-size=1 "$TASK/detect_step119.cjs" "$TASK/generated/confirm_packets.jsonl" "$TASK/generated/confirm_detected.jsonl"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/aggregate_step119.py"
```

`study_step119.py` operates from the repository root. Validation seals the confirmation packet file before comparing the first 32 outputs in frozen order. `CONFIRM.json` contains the scalar/card summaries and descriptive language and leave-one-book-out results; GENERATED_MANIFEST.json authenticates all ignored packet files. Times and clock receipts are machine-specific.
