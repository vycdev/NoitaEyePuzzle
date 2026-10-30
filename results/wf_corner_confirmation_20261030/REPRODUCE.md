# Step449 reproduction and stop

Interpreter: /Users/vycdev/eyeloop/venv/bin/python. Source data root: /Users/vycdev/code/NoitaEyePuzzle (read-only). One serial computational child, node --single-threaded --v8-pool-size=1, numerical threads1; own controller nice+10. Set PYTHONDONTWRITEBYTECODE=1. All temp/cache/bulk files stay under this task's ignored generated directory.

The original run command was:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/wf_corner_confirmation_20261030/study449.py stage0
```

It intentionally remains recorded as FAILED_CONTROL. The exporter uses exclusive output creation, so replaying that command requires a new owned destination; do not overwrite preserved packets. All eight pilot seeds are inherited from step437 PILOT_PROTOCOL.json: 437100003,437100000,437100004,437100001,437100005,437100002,437100012,437100006. The exporter and key files are byte copies of step437. Source namespace437000000 is unchanged. Exact packet and score byte comparisons passed before the failed branch assertion. The worker IO receipt lists actual read paths.

The failed SHRINK fixture has E8 median.35 outside its own empirical central95[.18,.28]. The decision order correctly reaches EYE_CONSISTENT before SHRINK on those artificial fields. The mandatory any-mismatch rule stops the experiment; no correction was used to resume it. Next-stage parameters and fresh seeds were never frozen or generated.

For closeout only, run closeout449.py. It reads only preserved replay files and published step437 summaries, and creates no new experimental data. Copied legacy modules contain dormant entry points for their original task; only study449.py stage0 and closeout449.py were invoked here. The common clock was changed locally to the new start and three-hour cap. No shared files or step437 files were modified.
