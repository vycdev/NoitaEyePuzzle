# Reproduction

Use the named authenticated synthetic files and `/Users/vycdev/eyeloop/venv/bin/python`. One process, numerical thread pools set to one. The frozen runnable file includes the precheck fixture correction and count-availability amendment made before masked scoring. The original precheck failure and subsequent successful precheck are documented in the report.

Executed commands:

```
/Users/vycdev/eyeloop/venv/bin/python results/return_anatomy_effective_controls_20261029/run.py precheck
/Users/vycdev/eyeloop/venv/bin/python results/return_anatomy_effective_controls_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/return_anatomy_effective_controls_20261029/fixture_audit.py
```

The first precheck attempt, before the fixture correction, also ran and failed with IndexError. The main command was not run: only 64 unused UR packets remain. Reproducing overwrites task-local receipts and ignored bulk; preserve these originals. Source authentication is against original manifests. No Eye stage exists.
